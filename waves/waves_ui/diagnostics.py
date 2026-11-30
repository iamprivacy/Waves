"""Privacy-guarded diagnostic logging for Waves.

This module turns "a user says the app is slow/frozen/crashed" into a log the
maintainer can act on, without the log ever being unsafe to attach to a public
GitHub issue. It builds on the pieces the app already has (``faulthandler``,
the excepthooks in :mod:`.app`, the timing helpers in :mod:`.devlog`) and adds
the four missing layers:

* **Redaction at the handler layer.** Every handler that can persist or show a
  log line carries :class:`_RedactingFilter`, so no call site anywhere in the
  app (present or future) can write identity PII to disk. Identity PII is
  always scrubbed: usernames, home paths (all OS forms), hostnames, IP/MAC
  addresses, emails, tokens/keys, and any value registered via
  :func:`register_secret` (e.g. the TIDAL account id after login).
* **Breadcrumbs, always on.** A bounded in-memory ring of recent INFO events
  (a ``deque``, deliberately not ``MemoryHandler``, which flushes-and-clears
  rather than dropping oldest). When an ERROR is logged, the trail is dumped
  into the on-disk log so even a first-ever failure arrives with leading
  context. Costs memory only; nothing extra is written during normal runs.
* **Verbose mode, off by default.** The user-facing "Verbose diagnostics"
  toggle raises the on-disk level from WARNING to DEBUG and starts the freeze
  watchdog and the perf sampler. The ``WAVES_DEBUG`` env var still force
  enables it for developers.
* **A shareable export.** :func:`export_bundle` concatenates crash.log and the
  rotating app log, prepends a redacted system header and the current
  breadcrumb trail, re-scrubs every line (idempotent), optionally hashes
  content spans, and writes a single file safe for a public issue tracker.

Growing the app does not require growing this module. New subsystems get
breadcrumbs by logging INFO on any ``waves.*`` logger (or via
:func:`.devlog.event`); new secrets call :func:`register_secret` once at
acquisition; new thread pools call :func:`register_pool`. Content that a user
may prefer to hide (search text, titles) is wrapped in :func:`content` at the
call site, which the optional export checkbox reduces to an opaque hash.
"""

from __future__ import annotations

import atexit
import contextlib
import faulthandler
import functools
import getpass
import hashlib
import logging
import os
import platform
import queue as _queue
import re
import socket
import sys
import threading
import time
import uuid
from collections import deque
from datetime import datetime
from logging.handlers import QueueHandler, QueueListener, RotatingFileHandler
from pathlib import Path

logger = logging.getLogger("waves.diag")

#: One id per launch, stamped on the session divider and the export header so
#: interleaved sessions in a rotated log can be told apart.
SESSION_ID = uuid.uuid4().hex[:8]

LOG_FILENAME = "waves_dev.log"
_LOG_MAX_BYTES = 2_000_000
_LOG_BACKUPS = 3

# Content markers («…», produced by content()). Identity placeholders use ‹…›
# so the two never collide: the export content pass hashes «…» spans only.
_C_OPEN, _C_CLOSE = "«", "»"
_CONTENT_RE = re.compile(f"{_C_OPEN}([^{_C_OPEN}{_C_CLOSE}]*){_C_CLOSE}")

# How often the breadcrumb trail may be re-dumped into the file log. An error
# storm (one ERROR per failed track, say) should not write the same trail
# dozens of times.
_CRUMB_DUMP_INTERVAL_SEC = 30.0

# Freeze watchdog: re-arm every _WATCHDOG_TICK_MS from the GUI thread; if the
# event loop stalls past _WATCHDOG_DUMP_SEC the pending faulthandler dump
# fires (all-thread tracebacks into crash.log). Stalls that recover before the
# dump are still recorded, as a WARNING with the observed gap. The dump used
# to wait 6s: a 3.9s freeze in a livetest (2026-08-17, a playlist download
# beside a library scan) left only the WARNING and no stack to name the
# caller, so it now aims at the same 2.5s gap the WARNING reports from.
#
# The dump wait is that target PLUS one tick, and it has to be. Each tick
# re-arms the countdown, so what the dump actually measures is the gap between
# two ticks: at a 2.5s wait on a 2s tick only 0.5s of it was headroom, and a
# block starting just before a tick was due fired a full dump after half a
# second. The threshold was 0.5s or 2.5s depending on nothing but phase.
_WATCHDOG_TICK_MS = 2_000
_WATCHDOG_STALL_TARGET_SEC = 2.5
_WATCHDOG_DUMP_SEC = _WATCHDOG_STALL_TARGET_SEC + _WATCHDOG_TICK_MS / 1000.0
_WATCHDOG_WARN_GAP_SEC = 2.5

_SAMPLER_INTERVAL_MS = 5_000

# Event-loop occupancy probe: a fast GUI-thread timer whose own lateness reveals
# how saturated the main loop is (a coarse 2s watchdog tick cannot). Verbose
# only; reported as a bucket in the perf line, never a raw number tied to an
# action. See _PerfSampler._probe_tick.
_PROBE_INTERVAL_MS = 250


def content(text: object) -> str:
    """Mark ``text`` as user content (search text, a title) in a log message.

    The markers survive into the on-disk log (harmless, greppable) and let the
    export's optional "also redact content" pass replace exactly these spans
    with opaque hashes, nothing else.
    """
    # A marker inside the text would end the span early and leave the rest
    # readable under the content switch (a title like "Nothing » Everything"),
    # so the text gives up the two marker characters before it is wrapped.
    body = str(text).replace(_C_OPEN, "<<").replace(_C_CLOSE, ">>")
    return f"{_C_OPEN}{body}{_C_CLOSE}"


# --------------------------------------------------------------------------
# Redaction
# --------------------------------------------------------------------------


class _Redactor:
    """Recall-first identity scrubber applied to every persisted log line.

    Denylist shapes (paths/IPs/emails/tokens) plus literal values learned at
    runtime (this machine's username/hostname/home, registered secrets). Both
    passes are idempotent so the export can safely re-scrub already-scrubbed
    lines. Over-redaction is accepted by design: a version string that looks
    like an IP is a smaller loss than one leaked address.
    """

    _EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
    _IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
    _MAC = re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")
    # Colon-hex runs, including the compressed "::" form; the callback keeps
    # timestamps (12:34:56) by requiring a hex letter, a "::", or 4+ groups
    # before treating a match as an address.
    _IPV6 = re.compile(r"(?<![\w.:-])[0-9A-Fa-f]{0,4}(?::[0-9A-Fa-f]{0,4}){2,7}(?:%\w+)?(?![\w.:-])")
    # "Bearer <token>" first, so the token itself (not the word Bearer) is the
    # value the key/value pattern below would otherwise consume.
    _BEARER = re.compile(r"(?i)\bbearer\s+[^\s'\"&;,]+")
    # "key: value" secrets, whatever the surrounding syntax (JSON, URLs, repr).
    #
    # Two arms, because the two separators carry very different evidence. A
    # colon or an equals sign SAYS the next run is a value, so anything after
    # it goes. A plain space says nothing of the sort: a word after a word is
    # far more often a title than a credential, and treating it as one turned
    # a track called "Secret Song" into "Secret ‹redacted›" and a playlist
    # called "Token Ring" into "Token ‹redacted›", destroying exactly the
    # diagnostic value the content marker exists to preserve. So the spaced
    # arm asks the VALUE to look like a credential: six or more characters
    # carrying a digit or token punctuation, or a sixteen-character run of
    # anything. Over-redaction is still the design; this only stops it eating
    # ordinary prose. ("Bearer <token>" has its own pattern above, and every
    # value learned at runtime is replaced literally by register_secret.)
    _KV_SECRET = re.compile(
        r"(?i)\b(bearer|authorization|auth|token|api[_-]?key|apikey|secret|password|passwd|"
        r"cookie|set-cookie|session[_-]?id|access[_-]?token|refresh[_-]?token|client[_-]?secret|"
        r"user[_-]?id|account[_-]?id|customer[_-]?id)\b"
        r"(?:"
        r"(['\"]?\s*[:=]\s*)(['\"]?)([^\s'\"&;,]+)"
        r"|"
        r"(\s+)(['\"]?)((?=[^\s'\"&;,]*[\d\-_./+=])[^\s'\"&;,]{6,}|[^\s'\"&;,]{16,})"
        r")"
    )
    # Bare high-entropy blobs: long hex (ids, digests) and long base64ish runs.
    _LONG_HEX = re.compile(r"\b[0-9a-fA-F]{32,}\b")
    _B64ISH = re.compile(
        r"\b(?=[A-Za-z0-9+/_-]*[A-Z])(?=[A-Za-z0-9+/_-]*[a-z])(?=[A-Za-z0-9+/_-]*\d)[A-Za-z0-9+/_-]{24,}={0,2}\b"
    )
    _UUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
    # Any OS's user-directory form, including ones from *other* machines that
    # arrive in server messages: /Users/<x>, /home/<x>, C:\Users\<x>,
    # \\host\Users\<x>, and the %USERPROFILE% expansion style.
    # Linux mounts a removable drive under the login too: /media/<x>/<label>
    # and /run/media/<x>/<label>. Only at the start of a path, so a share or
    # URL segment that happens to be called "media" (/Volumes/Media/...) stays.
    # A Windows profile name can hold spaces ("Eve Adams"): inside a path (a
    # separator follows) the name runs to that separator, or the surname after
    # the space survived the scrub.
    _USER_PATH = re.compile(
        r"(?i)((?:(?:[A-Z]:)?[\\/](?:Users|home)|(?<![^\s\"'(=:/])/(?:run/)?media)[\\/]+)([^\\/\s\"';]+(?: [^\\/\s\"';]+)*(?=[\\/])|[^\\/\s\"';]+)"
    )
    # A network share named by its host: the Windows UNC form \\host\share
    # (also doubled in a repr, \\\\host\\share) and the forward-slash form
    # //host/share a folder dialog or a cifs mount line uses. On macOS the
    # bridge registers the /Volumes mount point as a secret, but a UNC or gvfs
    # folder never goes through that, so the shape itself is scrubbed. The
    # lookbehind keeps a URL's scheme separator ("https://host") and a doubled
    # slash inside a path ("/a//b") out of it.
    _UNC_SHARE = re.compile(r"(?<![\w:/\\])(?:\\{2,}|//)[^\\/\s\"';,]+[\\/]+[^\\/\s\"';,]+")
    # A GNOME gvfs mount spells the share as key=value pairs inside the path
    # (/run/user/1000/gvfs/smb-share:server=nas,share=music, or
    # sftp:host=nas,user=carol). The keys stay, the values go.
    _MOUNT_KV = re.compile(r"(?i)\b(server|host|domain|share|user)=([^,/\\\s\"']+)")
    # A URL query string carries whatever the caller put in it: a search term,
    # an email, an account id. Our own code marks user content with content()
    # so the export can hash it, but a THIRD-PARTY line never does: urllib3's
    # "Retrying ... after connection broken by ...: /v1/search?query=..."
    # reaches the breadcrumb ring and the disk log with the raw needle in it,
    # past the "also hide titles and searches" export switch (which only
    # touches marked spans). No query string is worth keeping, so the whole
    # thing goes; the path in front of it stays, which is what makes the line
    # useful. Requires a "=" so ordinary prose ("why? x") is left alone.
    _URL_QUERY = re.compile(r"(?<![\s'\"])\?[^\s'\"<>|]*=[^\s'\"<>|]*")
    # The TIDAL account id as an API path segment: /v1/users/<id>/subscription,
    # tidalapi's bare "users/<id>/favorites", or its public playlists read
    # "user-playlists/<id>/public". The query rule above keeps
    # paths on purpose, and tidalapi's own "Request resulted in exception"
    # line (plus urllib3's retries) logs them before the bridge has registered
    # the id as a secret, or in a sign-in that fails before it ever does.
    # Digits only: an account id is a number, a word such as "users/manual"
    # is not one.
    _ACCOUNT_PATH = re.compile(r"(?i)\b(users/|user-playlists/)(\d{3,})\b")

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._secrets: list[tuple[str, str]] = []  # (value, placeholder), longest first
        home = os.path.expanduser("~")
        self._homes = [h for h in {home, os.path.realpath(home)} if h and h != "/"]
        try:
            user = getpass.getuser()
        except Exception:
            user = ""
        self._user_re = re.compile(rf"(?i)\b{re.escape(user)}\b") if len(user) >= 3 else None
        try:
            host = socket.gethostname()
        except Exception:
            host = ""
        names = {host, host.split(".", 1)[0]}
        self._host_res = [re.compile(rf"(?i)\b{re.escape(n)}\b") for n in names if len(n) >= 3]

    def register_secret(self, value: str, placeholder: str = "‹secret›") -> None:
        value = str(value or "")
        if len(value) < 4:  # too short to redact without shredding the text
            return
        with self._lock:
            if all(value != v for v, _ in self._secrets):
                self._secrets.append((value, placeholder))
                self._secrets.sort(key=lambda p: len(p[0]), reverse=True)

    @staticmethod
    def _kv_sub(m: re.Match) -> str:
        """Keep the key and the separator, replace the value. Whichever of
        _KV_SECRET's two arms matched, its three groups are the ones that are
        not None."""
        separator = m.group(2) if m.group(2) is not None else m.group(5)
        quote = m.group(3) if m.group(2) is not None else m.group(6)
        return f"{m.group(1)}{separator}{quote or ''}‹redacted›"

    @staticmethod
    def _ipv6_sub(m: re.Match) -> str:
        s = m.group(0)
        hexish = any(c in "abcdefABCDEF" for c in s)
        if hexish or "::" in s or s.count(":") >= 4:
            return "‹ip›"
        return s  # a clock time such as 12:34:56

    @staticmethod
    def _mount_kv_sub(m: re.Match) -> str:
        key = m.group(1)
        placeholder = {"share": "‹share›", "user": "‹user›"}.get(key.lower(), "‹host›")
        return f"{key}={placeholder}"

    def scrub(self, text: str) -> str:
        with self._lock:
            secrets = list(self._secrets)
        for value, placeholder in secrets:
            text = text.replace(value, placeholder)
        text = self._URL_QUERY.sub("?‹query›", text)
        text = self._ACCOUNT_PATH.sub(r"\1‹account›", text)
        text = self._BEARER.sub("Bearer ‹redacted›", text)
        text = self._KV_SECRET.sub(self._kv_sub, text)
        text = self._MAC.sub("‹mac›", text)
        text = self._IPV6.sub(self._ipv6_sub, text)
        text = self._IPV4.sub("‹ip›", text)
        text = self._EMAIL.sub("‹email›", text)
        text = self._UUID.sub("‹uuid›", text)
        text = self._LONG_HEX.sub("‹hex›", text)
        text = self._B64ISH.sub("‹b64›", text)
        for h in self._homes:
            text = text.replace(h, "~")
        text = self._USER_PATH.sub(r"\1‹user›", text)
        # After the user-path rule: \\host\Users\x must lose the name first,
        # then the host and share in front of it.
        text = self._UNC_SHARE.sub("‹share›", text)
        text = self._MOUNT_KV.sub(self._mount_kv_sub, text)
        if self._user_re is not None:
            text = self._user_re.sub("‹user›", text)
        for host_re in self._host_res:
            text = host_re.sub("‹host›", text)
        return text

    @staticmethod
    def scrub_content(text: str) -> str:
        """The optional second tier: content spans become short stable hashes,
        so distinct values stay distinguishable without being readable."""

        def _hash(m: re.Match) -> str:
            digest = hashlib.sha1(m.group(1).encode("utf-8", "replace"), usedforsecurity=False).hexdigest()[:8]
            return f"{_C_OPEN}#{digest}{_C_CLOSE}"

        return _CONTENT_RE.sub(_hash, text)


_redactor = _Redactor()


def register_secret(value: str, placeholder: str = "‹secret›") -> None:
    """Register a runtime secret (token, account id) for literal redaction.

    Call once whenever a new sensitive value is acquired; every handler scrubs
    it from that moment on. Values shorter than 4 characters are ignored.
    """
    _redactor.register_secret(value, placeholder)


def scrub(text: str, redact_content: bool = False) -> str:
    """Scrub identity PII from ``text`` (and content spans when asked)."""
    text = _redactor.scrub(text)
    if redact_content:
        text = _redactor.scrub_content(text)
    return text


class _RedactingFilter(logging.Filter):
    """Collapses each record to a pre-scrubbed message before any handler
    formats it. Attached to every handler; running twice is harmless because
    the scrub is idempotent."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:
            message = str(record.msg)
        scrubbed = _redactor.scrub(message)
        if scrubbed != message or record.args:
            record.msg = scrubbed
            record.args = None
        if record.exc_info and not record.exc_text:
            # Pre-format the traceback so its file paths pass through the
            # scrubber; the formatter then reuses exc_text as-is.
            import traceback as _tb

            record.exc_text = _redactor.scrub("".join(_tb.format_exception(*record.exc_info)))
            record.exc_info = None
        elif record.exc_text:
            record.exc_text = _redactor.scrub(record.exc_text)
        return True


# --------------------------------------------------------------------------
# Breadcrumbs
# --------------------------------------------------------------------------


class _BreadcrumbHandler(logging.Handler):
    """Bounded drop-oldest ring of recent formatted records. Memory only."""

    def __init__(self, capacity: int = 250) -> None:
        super().__init__(level=logging.INFO)
        self.ring: deque[str] = deque(maxlen=capacity)

    def emit(self, record: logging.LogRecord) -> None:
        # A breadcrumb must never take the app down.
        with contextlib.suppress(Exception):
            self.ring.append(self.format(record))


class _CrumbDumpHandler(logging.Handler):
    """On any ERROR+, writes the breadcrumb trail into the file log (rate
    limited), so the error arrives with the events that led up to it."""

    def __init__(self, crumbs: _BreadcrumbHandler, target: logging.Handler) -> None:
        super().__init__(level=logging.ERROR)
        self._crumbs = crumbs
        self._target = target
        self._last_dump = 0.0

    def emit(self, record: logging.LogRecord) -> None:
        if getattr(record, "_crumb_dump", False):
            return
        now = time.monotonic()
        if now - self._last_dump < _CRUMB_DUMP_INTERVAL_SEC:
            return
        self._last_dump = now
        with contextlib.suppress(Exception):  # a failed dump must not cascade
            trail = list(self._crumbs.ring)
            lines = [f"---- breadcrumb trail (last {len(trail)} events) ----", *trail, "---- end trail ----"]
            for line in lines:
                rec = logging.LogRecord("waves.crumbs", logging.WARNING, "", 0, line, None, None)
                rec._crumb_dump = True  # type: ignore[attr-defined]
                self._target.handle(rec)


# --------------------------------------------------------------------------
# Qt plumbing (message handler, freeze watchdog, perf sampler)
# --------------------------------------------------------------------------

_qt_log = logging.getLogger("waves.qt")


def _install_qt_handler() -> None:
    """Route QML/Qt warnings through the (redacted) app log. One handler per
    process; QML errors are the messages users can never relay verbally."""
    try:
        from PySide6.QtCore import QtMsgType, qInstallMessageHandler
    except Exception:
        return

    level_map = {
        QtMsgType.QtDebugMsg: logging.DEBUG,
        QtMsgType.QtInfoMsg: logging.INFO,
        QtMsgType.QtWarningMsg: logging.WARNING,
        QtMsgType.QtCriticalMsg: logging.ERROR,
        QtMsgType.QtFatalMsg: logging.CRITICAL,
    }

    def _handler(mode, _context, message):
        # Release builds carry no file/line context (QT_MESSAGELOGCONTEXT is
        # not defined), so only the message text is usable. Never raise out of
        # a Qt callback.
        with contextlib.suppress(Exception):
            _qt_log.log(level_map.get(mode, logging.WARNING), "%s", message)

    qInstallMessageHandler(_handler)


class _Watchdog:
    """GUI-thread freeze detector, active only in verbose mode.

    A QTimer on the GUI thread re-arms ``faulthandler.dump_traceback_later``
    on every tick; each re-arm resets the countdown, so the dump (all-thread
    tracebacks into crash.log) fires only when the event loop is genuinely
    stuck past the timeout. Stalls that recover before the dump still show as
    a WARNING with the observed gap.
    """

    def __init__(self) -> None:
        self._timer = None
        self._last_tick = 0.0

    def start(self, crash_file) -> None:
        if self._timer is not None:
            return
        try:
            from PySide6.QtCore import QTimer
        except Exception:
            return
        self._crash_file = crash_file
        self._timer = QTimer()
        self._timer.setInterval(_WATCHDOG_TICK_MS)
        self._timer.timeout.connect(self._tick)
        self._last_tick = time.monotonic()
        self._timer.start()
        self._tick()

    def stop(self) -> None:
        if self._timer is None:
            return
        self._timer.stop()
        self._timer = None
        with contextlib.suppress(Exception):
            faulthandler.cancel_dump_traceback_later()

    def _tick(self) -> None:
        now = time.monotonic()
        gap = now - self._last_tick
        self._last_tick = now
        if gap > _WATCHDOG_WARN_GAP_SEC:
            logger.warning("[freeze] event loop blocked ~%.1fs (recovered)", gap)
        with contextlib.suppress(Exception):  # a failed re-arm only skips one tick
            kwargs = {"file": self._crash_file} if self._crash_file else {}
            faulthandler.dump_traceback_later(_WATCHDOG_DUMP_SEC, repeat=False, **kwargs)


def _occ_bucket(ratio: float) -> str:
    """Coarsen an event-loop occupancy ratio into a low-cardinality bucket."""
    for hi, label in ((0.1, "<10%"), (0.3, "10-30%"), (0.6, "30-60%"), (0.9, "60-90%")):
        if ratio < hi:
            return label
    return ">90%"


def _stall_bucket(sec: float) -> str:
    """Coarsen the worst single event-loop stall in a window into a bucket."""
    for hi, label in ((0.1, "<0.1s"), (0.25, "0.1-0.25s"), (0.5, "0.25-0.5s"), (1.0, "0.5-1s")):
        if sec < hi:
            return label
    return ">1s"


class _PerfSampler:
    """Low-rate resource snapshot (verbose only): RSS plus per-pool activity.

    One DEBUG line per interval; the numbers that make a saturation or leak
    visible in a user's log without a reproduction on the maintainer's side.
    """

    def __init__(self) -> None:
        self._timer = None
        self._pools: list[tuple[str, object]] = []
        # Event-loop occupancy accumulators, drained each _sample (see
        # _probe_tick). Busy = time the fast probe fired later than scheduled;
        # wall = total elapsed; max_stall = worst single overrun in the window.
        self._probe_timer = None
        self._probe_last = 0.0
        self._probe_busy = 0.0
        self._probe_wall = 0.0
        self._probe_max_stall = 0.0
        # Presented-frame accounting (note_frame) and process CPU between samples.
        self._running = False
        self._last_frame = 0.0
        self._frames = 0
        self._slow_frames = 0
        self._cpu_last = (0.0, 0.0)

    def note_frame(self) -> None:
        """One frame was presented. A gap over 0.5s is the window sitting idle,
        not a dropped frame, so only gaps inside continuous drawing count. Over
        50ms is late: the 30fps background video alone leaves 33-45ms gaps."""
        if not self._running:
            return
        now = time.monotonic()
        gap = now - self._last_frame
        self._last_frame = now
        if gap < 0.5:
            self._frames += 1
            if gap > 0.05:
                self._slow_frames += 1

    def register_pool(self, name: str, pool) -> None:
        self._pools.append((name, pool))

    def start(self) -> None:
        if self._timer is not None:
            return
        try:
            from PySide6.QtCore import QTimer
        except Exception:
            return
        self._running = True
        self._cpu_last = (time.process_time(), time.monotonic())
        self._timer = QTimer()
        self._timer.setInterval(_SAMPLER_INTERVAL_MS)
        self._timer.timeout.connect(self._sample)
        self._timer.start()
        self._probe_last = time.monotonic()
        self._probe_timer = QTimer()
        self._probe_timer.setInterval(_PROBE_INTERVAL_MS)
        self._probe_timer.timeout.connect(self._probe_tick)
        self._probe_timer.start()

    def stop(self) -> None:
        self._running = False
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        if self._probe_timer is not None:
            self._probe_timer.stop()
            self._probe_timer = None

    @staticmethod
    def _rss_mb() -> float | None:
        try:
            import resource

            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            # ru_maxrss is bytes on macOS/BSD, kilobytes on Linux.
            return peak / (1024 * 1024) if sys.platform == "darwin" else peak / 1024
        except Exception:
            return None  # Windows: no resource module; skip rather than dep on psutil

    @staticmethod
    def _open_fds() -> int | None:
        """How many file descriptors the process holds (Linux and macOS), so
        a descriptor leak shows as a climbing figure in an export. A count
        only, never a name or a path. None where there is no such listing,
        and on Windows at once: there the paths would resolve against the
        current drive, which may be a network share that has gone away."""
        if os.name == "nt":
            return None
        for folder in ("/proc/self/fd", "/dev/fd"):
            with contextlib.suppress(OSError):
                return len(os.listdir(folder))
        return None

    def _probe_tick(self) -> None:
        """Measure GUI-thread event-loop occupancy. This fixed-interval timer
        lives on the GUI thread, so however much later than _PROBE_INTERVAL_MS it
        actually fires is time the loop spent busy (or CPU-starved) instead of
        servicing it. sum(overrun)/sum(elapsed) approximates occupancy. Records
        only aggregate durations, never an identity, path, or content."""
        now = time.monotonic()
        elapsed = now - self._probe_last
        self._probe_last = now
        overrun = elapsed - (_PROBE_INTERVAL_MS / 1000.0)
        if overrun > 0.0:
            self._probe_busy += overrun
            if overrun > self._probe_max_stall:
                self._probe_max_stall = overrun
        self._probe_wall += elapsed

    def _sample(self) -> None:
        # Sampling is best-effort; a probe failure must never surface.
        with contextlib.suppress(Exception):
            parts = []
            rss = self._rss_mb()
            if rss is not None:
                parts.append(f"peak_rss={rss:.0f}MB")
            cpu_now, wall_now = time.process_time(), time.monotonic()
            cpu_prev, wall_prev = self._cpu_last
            self._cpu_last = (cpu_now, wall_now)
            if wall_now > wall_prev:
                # This process only (all threads, not ffmpeg children): 100% is one full core.
                parts.append(f"waves_cpu={100 * (cpu_now - cpu_prev) / (wall_now - wall_prev):.0f}%")
            if self._frames:
                parts.append(f"frames_slow={self._slow_frames}/{self._frames}")
                self._frames = self._slow_frames = 0
            fds = self._open_fds()
            if fds is not None:
                parts.append(f"fds={fds}")
            for name, pool in self._pools:
                with contextlib.suppress(Exception):
                    part = f"{name}={pool.activeThreadCount()}/{pool.maxThreadCount()}"
                    # Plus the high-water mark for the pools that keep one
                    # (PoolGauge, written as ^N). This samples on a timer, and
                    # a per-job fan-out can saturate and drain entirely between
                    # two ticks: reading the instantaneous count alone, a pool
                    # that spent three seconds pinned at its ceiling reports
                    # 0/10 in every line of the export, which is the exact
                    # blindness the mark exists to cure.
                    peak = getattr(pool, "peak", 0)
                    if peak:
                        part += f"^{peak}"
                    parts.append(part)
            if self._probe_wall > 0.0:
                occ = max(0.0, min(1.0, self._probe_busy / self._probe_wall))
                parts.append(f"uiloop_busy={_occ_bucket(occ)} uiloop_maxstall={_stall_bucket(self._probe_max_stall)}")
                self._probe_busy = 0.0
                self._probe_wall = 0.0
                self._probe_max_stall = 0.0
            if parts:
                logger.debug("[sys] %s threads=%d", " ".join(parts), threading.active_count())


# --------------------------------------------------------------------------
# Installation and the verbose switch
# --------------------------------------------------------------------------

_installed = False
_log_dir: Path | None = None
_file_handler: RotatingFileHandler | None = None
# What the loggers actually hold for disk output: a QueueHandler that filters
# (level + redaction) on the logging thread and hands the record to a writer
# thread, which owns _file_handler. Disk writes never run on the caller's
# thread: the file handler used to sit on the loggers directly, and a WARNING
# logged from the GUI thread while the disk was busy (the library scan and the
# ownership stats hammering it at launch) blocked the event loop for the
# write, 50-130ms sampled live, seen as the launch animation stalling.
_disk_handler: QueueHandler | None = None
_disk_listener: QueueListener | None = None
_stream_handler: logging.StreamHandler | None = None
_crumbs = _BreadcrumbHandler()
_watchdog = _Watchdog()
_sampler = _PerfSampler()
# A countdown still armed when the interpreter exits fires from inside
# Py_FinalizeEx, where faulthandler walks frames that are already being torn
# down and can spin forever (the process then sits at 100% CPU and never
# exits). shutdown() stops the watchdog on the normal quit path; this is the
# net for every other way out, including a test process that built a bridge
# with verbose diagnostics on. atexit runs before faulthandler's own teardown.
atexit.register(_watchdog.stop)
_crash_file = None
_verbose = False

#: Developer override: WAVES_DEBUG=1 forces verbose regardless of the setting.
FORCED_VERBOSE = os.environ.get("WAVES_DEBUG", "0") != "0"


def set_crash_file(handle) -> None:
    """Give the watchdog the open crash.log handle faulthandler already uses,
    so freeze tracebacks land next to crash tracebacks."""
    global _crash_file
    _crash_file = handle


def note_frame() -> None:
    """The window presented a frame (a cheap no-op unless verbose is on)."""
    _sampler.note_frame()


def register_pool(name: str, pool) -> None:
    """Register a QThreadPool for the perf sampler. One line per new pool."""
    _sampler.register_pool(name, pool)


def log_path() -> Path | None:
    return (_log_dir / LOG_FILENAME) if _log_dir else None


def install(log_dir: str) -> Path | None:
    """Wire redaction, breadcrumbs and the on-disk log. Idempotent.

    Called once at startup (before verbose state is known); the default disk
    level is WARNING plus breadcrumb dumps, per the privacy model. Returns the
    log-file path, or None if the directory is unwritable.
    """
    global _installed, _log_dir, _file_handler, _stream_handler, _disk_handler, _disk_listener
    if _installed:
        return log_path()
    _installed = True

    fmt = logging.Formatter("%(asctime)s.%(msecs)03d  %(levelname)-5s %(name)s %(message)s", datefmt="%H:%M:%S")
    logging.addLevelName(logging.WARNING, "WARN")
    redact = _RedactingFilter()

    waves = logging.getLogger("waves")
    waves.propagate = False
    waves.setLevel(logging.DEBUG)
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    # stderr: genuine problems always surface on a from-source run.
    _stream_handler = logging.StreamHandler(sys.stderr)
    _stream_handler.setFormatter(fmt)
    _stream_handler.setLevel(logging.DEBUG if FORCED_VERBOSE else logging.WARNING)
    _stream_handler.addFilter(redact)

    # Disk: bounded rotating file next to settings.json and crash.log.
    try:
        path = Path(log_dir)
        path.mkdir(parents=True, exist_ok=True)
        _log_dir = path
        _file_handler = RotatingFileHandler(
            path / LOG_FILENAME, maxBytes=_LOG_MAX_BYTES, backupCount=_LOG_BACKUPS, encoding="utf-8"
        )
        _file_handler.setFormatter(fmt)
        # Level and redaction are decided by the QueueHandler in front (on the
        # logging thread, before anything is queued); the file handler behind
        # it writes whatever arrives. The QueueHandler merges each record's
        # message and (already scrubbed) traceback text before queueing, so
        # what crosses to the writer thread is plain text plus metadata.
        _disk_handler = QueueHandler(_queue.Queue())
        _disk_handler.setLevel(logging.WARNING)
        _disk_handler.addFilter(redact)
        _disk_listener = QueueListener(_disk_handler.queue, _file_handler)
        _disk_listener.start()
        atexit.register(_stop_disk_listener)
    except OSError:
        _log_dir = None
        _file_handler = None
        _disk_handler = None
        _disk_listener = None

    _crumbs.setFormatter(fmt)
    _crumbs.addFilter(redact)

    # ONE dump handler on both trees, not one each: the limiter is per handler,
    # and the waves tree does not propagate to the root, so two instances each
    # kept their own clock. An error from a waves.* logger and one from a
    # third-party root-tree logger seconds later then wrote the whole trail
    # twice inside the window the limiter exists to hold, padding the rotating
    # log with a duplicate and evicting that much real history.
    _crumb_dump = None if _disk_handler is None else _CrumbDumpHandler(_crumbs, _disk_handler)

    for target in (waves, root):
        target.addHandler(_stream_handler)
        target.addHandler(_crumbs)
        if _disk_handler is not None:
            target.addHandler(_disk_handler)
            target.addHandler(_crumb_dump)

    _install_qt_handler()
    logger.info("[init] session=%s waves diagnostics installed", SESSION_ID)
    return log_path()


def set_verbose(on: bool) -> None:
    """Flip verbose diagnostics at runtime (the Settings > Diagnostics toggle).

    Verbose raises the disk level to DEBUG and runs the freeze watchdog and
    perf sampler; off returns to WARNING-plus-breadcrumb-dumps. Must be called
    from the GUI thread (it owns QTimers).
    """
    global _verbose
    on = bool(on) or FORCED_VERBOSE
    if on == _verbose:
        return
    _verbose = on
    if _disk_handler is not None:
        _disk_handler.setLevel(logging.DEBUG if on else logging.WARNING)
    # Verbose also has Qt name the graphics adapter it draws on (it lists every
    # adapter and the one it picks when the window first draws): the hardware
    # line cannot say which one is used when a virtual display driver is listed
    # before the real card (issue #69). Qt prints that list only on the first
    # draw, so verbose must be on at launch for it to appear. Debug level only:
    # the bare category rule would also mute its warnings once verbose is off.
    with contextlib.suppress(Exception):
        from PySide6.QtCore import QLoggingCategory

        QLoggingCategory.setFilterRules(f"qt.rhi.general.debug={'true' if on else 'false'}")
    if on:
        logger.warning("[init] verbose diagnostics ON (session=%s, v%s)", SESSION_ID, _app_version())
        _watchdog.start(_crash_file)
        _sampler.start()
    else:
        _watchdog.stop()
        _sampler.stop()
        logger.warning("[init] verbose diagnostics OFF")


def is_verbose() -> bool:
    return _verbose


def stop_freeze_watchdog() -> None:
    """Stop the freeze watchdog and cancel any pending dump (teardown).

    Quitting is the one time the GUI thread blocks on purpose: shutdown()
    drains four worker pools after the event loop has already exited, up to
    eight seconds of it, and the watchdog cannot tick through that. The
    countdown armed by the last tick then expired and faulthandler appended a
    full all-thread traceback to crash.log, so a quit during a download wrote
    a freeze record for a freeze that never happened. Worse, that dump goes
    straight to the file descriptor without passing the scrubber, and
    crash.log is rotated only at process start, so the fabricated stacks piled
    up and crowded the window export_bundle ships.

    Idempotent, and safe to call when the watchdog was never started."""
    _watchdog.stop()


def detach_disk_log() -> None:
    """Close and detach the on-disk log handlers (factory reset).

    The open RotatingFileHandler would otherwise re-create waves_dev.log on
    the first warning after the config wipe, and holds the file open on
    Windows where an open file cannot be deleted. Breadcrumbs and the stderr
    handler keep running; only disk output stops. One-way: the app quits
    right after a factory reset, so nothing re-attaches."""
    global _file_handler, _disk_handler
    if _file_handler is None:
        return
    _watchdog.stop()
    _sampler.stop()
    for target in (logging.getLogger("waves"), logging.getLogger()):
        for handler in list(target.handlers):
            if handler is _disk_handler or isinstance(handler, _CrumbDumpHandler):
                target.removeHandler(handler)
    _stop_disk_listener()
    with contextlib.suppress(Exception):
        _file_handler.close()
    _file_handler = None
    _disk_handler = None


def _stop_disk_listener() -> None:
    """Drain the disk-log queue and stop its writer thread (exit / detach).
    Idempotent: the writer joins once, and a second call finds it gone."""
    global _disk_listener
    listener, _disk_listener = _disk_listener, None
    if listener is not None:
        with contextlib.suppress(Exception):
            listener.stop()


def flush_disk_log(timeout: float = 2.0) -> None:
    """Best-effort wait for queued disk records to reach the file (before an
    export reads it back). Bounded: a busy disk is precisely what the queue
    exists to keep off this thread, so it never waits longer than ``timeout``."""
    handler = _disk_handler
    if handler is None:
        return
    deadline = time.monotonic() + timeout
    while not handler.queue.empty() and time.monotonic() < deadline:
        time.sleep(0.01)
    if _file_handler is not None:
        with contextlib.suppress(Exception):
            _file_handler.flush()


# --------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------


def _app_version() -> str:
    try:
        from waves.waves_ui import __version__
    except Exception:
        return "?"
    else:
        return __version__


def _qt_version() -> str:
    try:
        from PySide6.QtCore import qVersion

        return qVersion()
    except Exception:
        return "?"


# --------------------------------------------------------------------------
# Hardware description (export header). One switch hides all of it.
# --------------------------------------------------------------------------

_graphics_note = ""


def note_graphics(win) -> None:
    """Remember the window's graphics backend and display (size, refresh rate,
    scale) once the window is up; read later by the export on any thread. Best
    effort: the packaged app trims QtQuick, so the backend may be unavailable
    and is then left out. Never a screen name, only numbers."""
    global _graphics_note
    parts: list[str] = []
    with contextlib.suppress(Exception):
        parts.append(f"backend={win.rendererInterface().graphicsApi().name}")
    with contextlib.suppress(Exception):
        scr = win.screen()
        size = scr.size()
        parts.append(
            f"display={size.width()}x{size.height()}@{scr.refreshRate():.0f}Hz scale={scr.devicePixelRatio():g}"
        )
    _graphics_note = " ".join(parts)


def _run_text(cmd: list[str]) -> str:
    """Stdout of a short read-only system query, "" on any failure."""
    import subprocess

    with contextlib.suppress(Exception):
        # fixed argv, no shell
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=False).stdout  # noqa: S603
    return ""


def _cpu_model() -> str:
    with contextlib.suppress(Exception):
        if sys.platform == "darwin":
            name = _run_text(["sysctl", "-n", "machdep.cpu.brand_string"]).strip()
        elif os.name == "nt":
            import winreg

            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                name = str(winreg.QueryValueEx(key, "ProcessorNameString")[0]).strip()
        else:
            with open("/proc/cpuinfo", encoding="utf-8", errors="replace") as fh:
                name = next((ln.split(":", 1)[1].strip() for ln in fh if ln.startswith("model name")), "")
        if name:
            return f"{name} ({os.cpu_count()} threads)"
    return f"{platform.machine()} ({os.cpu_count()} threads)"


def _ram_gb() -> str:
    with contextlib.suppress(Exception):
        if sys.platform == "darwin":
            total = int(_run_text(["sysctl", "-n", "hw.memsize"]).strip())
        elif os.name == "nt":
            import ctypes

            class _Mem(ctypes.Structure):
                _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                    (n, ctypes.c_ulonglong) for n in ("total", "avail", "ptot", "pavail", "vtot", "vavail", "ext")
                ]

            mem = _Mem()
            mem.len = ctypes.sizeof(_Mem)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
            total = int(mem.total)
        else:
            total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        return f"{total / 2**30:.0f}GB"
    return "?"


def _gpu_names() -> str:
    names: list[str] = []
    with contextlib.suppress(Exception):
        if sys.platform == "darwin":
            import json

            data = json.loads(_run_text(["system_profiler", "SPDisplaysDataType", "-json"]) or "{}")
            names = [str(d.get("sppci_model", "")) for d in data.get("SPDisplaysDataType", [])]
        elif os.name == "nt":
            import winreg

            base = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
            for i in range(8):
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, f"{base}\\{i:04d}") as key:
                        names.append(str(winreg.QueryValueEx(key, "DriverDesc")[0]))
                except OSError:
                    continue
        else:
            names = [
                ln.split(": ", 1)[-1]
                for ln in _run_text(["lspci"]).splitlines()
                if any(t in ln for t in ("VGA compatible", "3D controller", "Display controller"))
            ]
    return "; ".join(n.strip() for n in names if n.strip()) or "?"


@functools.cache
def _machine_parts() -> str:
    """CPU, graphics card and RAM: fixed for the session, so read once."""
    return f"cpu={_cpu_model()} gpu={_gpu_names()} ram={_ram_gb()}"


def hardware_line() -> str:
    """CPU, graphics card, RAM and display, one line, for the export header.
    Component names and numbers only; no serials, no identifiers."""
    return f"hardware: {_machine_parts()} {_graphics_note}".rstrip()


def _read_tail(path: Path, max_bytes: int) -> str:
    try:
        size = path.stat().st_size
        with open(path, encoding="utf-8", errors="replace") as fh:
            if size > max_bytes:
                fh.seek(size - max_bytes)
                fh.readline()  # drop the partial first line
            return fh.read()
    except OSError:
        return ""


# The lines in which Qt names a graphics adapter (verbose turns them on, see
# set_verbose): Direct3D, Vulkan, OpenGL and Metal spellings. Hidden with the
# rest of the hardware when the user asks.
_ADAPTER_LINE = re.compile(r"Adapter \d+: '|Physical device \d+: '|OpenGL VENDOR: |Metal device: ")


def export_bundle(redact_content: bool = False, hide_hardware: bool = False) -> str:
    """Build one redacted, shareable diagnostic file; returns its path ("" on
    failure). Every line is re-scrubbed on the way out (the final pass), and
    content spans are hashed when the user asked for that too."""
    if _log_dir is None:
        return ""
    # The disk log is written by its own thread; let what is queued land
    # first so the bundle carries the newest lines.
    flush_disk_log()
    # Sub-second suffix: two exports in the same second (double-click, or one
    # with and one without content redaction) must not overwrite each other.
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
    out_path = _log_dir / f"waves-diagnostics-{stamp}.txt"

    sections: list[tuple[str, str]] = []
    header = "\n".join(
        [
            f"Waves diagnostic bundle  ·  {datetime.now().isoformat(timespec='seconds')}",
            f"app={_app_version()} qt={_qt_version()} python={platform.python_version()}",
            f"os={platform.system()} {platform.release()} ({platform.machine()})",
            "hardware: hidden by the user" if hide_hardware else hardware_line(),
            f"session={SESSION_ID} verbose={_verbose} content_redacted={bool(redact_content)}",
            "identity PII (usernames, paths, addresses, tokens, account ids) is always scrubbed",
        ]
    )
    sections.append(("SYSTEM", header))
    sections.append(("RECENT ACTIVITY (this session, newest last)", "\n".join(_crumbs.ring) or "(none)"))

    crash = _log_dir / "crash.log"
    for path, cap, title in [
        (crash.with_suffix(".log.1"), 256_000, "CRASH LOG (previous)"),
        (crash, 512_000, "CRASH LOG"),
        *[
            (_log_dir / f"{LOG_FILENAME}.{i}", _LOG_MAX_BYTES, f"APP LOG (older .{i})")
            for i in range(_LOG_BACKUPS, 0, -1)
        ],
        (_log_dir / LOG_FILENAME, _LOG_MAX_BYTES, "APP LOG (current)"),
    ]:
        if path.is_file():
            body = _read_tail(path, cap)
            if body.strip():
                sections.append((title, body))

    try:
        with open(out_path, "w", encoding="utf-8") as out:
            for title, body in sections:
                out.write(f"\n======== {title} ========\n")
                for line in body.splitlines():
                    if hide_hardware and _ADAPTER_LINE.search(line):
                        continue
                    out.write(scrub(line, redact_content=redact_content) + "\n")
    except OSError:
        logger.exception("diagnostic export failed")
        return ""
    else:
        logger.info("[export] diagnostic bundle written (%d sections)", len(sections))
        return str(out_path)
