"""Tests for the ownership recording wiring in the bridge (backend.py).

These import WavesBridge, so they collect only in the full runtime venv (PySide6
present), like tests/test_audit_backend.py. Two layers are covered:

  * the GUI-thread record sink (_track_lifecycle -> _record_ownership -> store)
    plus the ownershipOf query, exercised through a Qt-free _Stub that binds the
    real bridge methods onto a real OwnershipStore, and
  * the _TrackedDownload capture/pop logic (delivered quality stashed in
    _get_track_stream_info, popped onto the completion event by item()),
    exercised on a real _TrackedDownload built with __new__ so the heavy
    Download.__init__ (network/session) is bypassed and super() is stubbed.
"""

from __future__ import annotations

import os
import time
from threading import Event, Lock, local
from types import SimpleNamespace
from unittest.mock import patch

import waves.waves_ui.backend as backend
from waves.ownership import OwnershipStore
from waves.waves_ui.backend import WavesBridge, _stream_quality


class _Signal:
    """Records emit() calls so a test can assert what QML or the store would see."""

    def __init__(self):
        self.emits: list = []

    def emit(self, *args):
        self.emits.append(args if len(args) != 1 else args[0])


class _Relay:
    def __init__(self):
        self.track_event = _Signal()


class _SyncPool:
    """Runs 'pooled' work inline so cache-refresh tests are deterministic: the
    ownershipOf call that schedules a refresh still returns its pre-refresh
    answer (matching production), and the NEXT call reads the refreshed cache."""

    def start(self, worker):
        worker.run()


class _Timer:
    """A single-shot QTimer stand-in: start() arms it, the test fires it."""

    def __init__(self):
        self.active = False

    def isActive(self):
        return self.active

    def start(self):
        self.active = True


class _BridgeStub:
    """Bare stand-in for WavesBridge carrying only what the ownership sink and
    query touch, with the real bridge methods bound on and a real store."""

    def __init__(self, tmp_path, quality_audio="LOSSLESS", atmos=False):
        self._job_tracks: dict = {1: {}}
        self._job_signals: dict = {}
        self.queueTrackState = _Signal()
        self.ownershipChanged = _Signal()
        self.ownershipChangedBatch = _Signal()
        self._ownAnnounceArm = _Signal()
        self.collectionMembershipChanged = _Signal()
        self._members_learned: dict = {}
        self._members_timer = _Timer()
        self._ownership = OwnershipStore(str(tmp_path / "ownership.sqlite3"))
        self._own_cache: dict = {}
        self._own_pending: set = set()
        self._own_lock = Lock()
        self._own_announce: list = []
        self._own_announce_armed = False
        self._OWN_CACHE_MAX = WavesBridge._OWN_CACHE_MAX
        self._own_pool = _SyncPool()
        self._OWN_TTL = WavesBridge._OWN_TTL
        self._OWN_TTL_BUSY = WavesBridge._OWN_TTL_BUSY
        self._downloads_running = lambda: False
        self._base_ok = ("", 0.0)
        # The page's object cache: ownershipOf reads the track out of it (when
        # a page holds one) to cap the target at the release's ceiling exactly
        # as the download gate does (issue #40). Empty unless a test fills it.
        self._objs: dict = {"track": {}}
        # _track_lifecycle also rolls the per-track registry up onto the job's
        # queue row (so a collapsed row can state its delivered tier). These
        # tests drive it with no queue at all, which is a real shape: an event
        # can arrive for a row already cleared. An empty index makes _queue_item
        # answer None, the rollup no-ops, and the ownership behavior under test
        # is unaffected either way. The registry is seeded the way a started
        # job seeds it, which is what marks these events as a running job's
        # own (an event that would CREATE state for a row that has gone
        # records nothing, see test_queue_row_state_is_not_resurrected).
        self._queue_index: dict = {}
        self._emit_queue = lambda: None
        self.settings = SimpleNamespace(
            data=SimpleNamespace(
                quality_audio=quality_audio,
                download_base_path="",
                symlink_to_track=False,
                download_dolby_atmos=atmos,
            )
        )
        for name in (
            "_track_lifecycle",
            "_queue_item",
            "_record_ownership",
            "_evict_own_cache_locked",
            "_note_download_base_ok",
            "ownershipOf",
            "_would_refetch_atmos",
            "_own_refresh",
            "_learn_ceiling",
            "_announce_ownership",
            "_own_announce_flush",
            "_target_quality_rank",
            # The per-item quality choice's rank (issue #36): none on this
            # carcass, so up_to_date is judged against the setting.
            "_override_target_rank",
            "_quality_override_key",
            "_ask_atmos_for",
            "collectionMemberIds",
            "_learn_member",
            "_flush_learned_members",
            "_record_learned_members",
            # The quality menu's IN LIBRARY mark (issue #36).
            "ownedTierOf",
        ):
            setattr(self, name, getattr(WavesBridge, name).__get__(self, _BridgeStub))

    def own(self, tid):
        """ownershipOf with the async refresh settled: first call schedules the
        inline refresh, second call serves the refreshed cache."""
        self.ownershipOf(tid)
        return self.ownershipOf(tid)

    def flush_members(self):
        """Fire the learned-members timer (its pool runs inline here)."""
        self._members_timer.active = False
        self._flush_learned_members()

    def expire(self, tid):
        """Age the cache entry past the TTL so the next query re-checks disk."""
        hit = self._own_cache.get(str(tid))
        if hit:
            self._own_cache[str(tid)] = (-1e9, hit[1])


def _new_tracked():
    """A real _TrackedDownload without running Download.__init__ (which needs a
    live tidal session). super().item()/_get_track_stream_info are monkeypatched
    per test; self stays a genuine _TrackedDownload so zero-arg super() resolves."""
    td = backend._TrackedDownload.__new__(backend._TrackedDownload)
    td._track_signals = None
    td._outcome_lock = Lock()
    td.ok_count = 0
    td.write_count = 0
    td.skip_count = 0
    td.fail_count = 0
    td._delivered = {}
    td._delivered_lock = Lock()
    td.event_abort = Event()
    td._ownership_of = None
    td._target_rank = 2  # LOSSLESS
    td._tls = local()
    td._skip_existing_base = True  # the setting's default: the gate is armed
    # The gate asks whether THIS job would fetch Dolby Atmos for the track, so
    # it can rank the owned copy on the scale that copy was delivered on.
    td.settings = SimpleNamespace(data=SimpleNamespace(download_dolby_atmos=False))
    # Library bulk claim: not injected, like any single-item job, so these
    # ownership tests exercise the ownership gate alone.
    td._library_claim = None
    td._force_redownload = False
    return td


def _make_file(tmp_path, name="song.flac"):
    p = tmp_path / name
    p.write_text("audio")
    return p


# --------------------------------------------------------------------------- #
# _stream_quality: normalize a stream's delivered fields.
# --------------------------------------------------------------------------- #
def test_stream_quality_extracts_and_normalizes():
    # A real Atmos delivery: the tier is the one the Atmos session asks for
    # (constants.ATMOS_REQUEST_QUALITY), never the user's setting. Pairing
    # DOLBY_ATMOS with LOSSLESS here would be a combination TIDAL cannot serve.
    tier = SimpleNamespace(value="HIGH")  # a Quality enum member stand-in
    mode = SimpleNamespace(value="DOLBY_ATMOS")  # an AudioMode enum member stand-in
    stream = SimpleNamespace(audio_quality=tier, audio_mode=mode, bit_depth=16, sample_rate=44100)
    info = SimpleNamespace(media_stream=stream, stream_manifest=SimpleNamespace(codecs="EAC3"))
    q = _stream_quality(info)
    assert q == {
        "tier": "HIGH",
        "audio_mode": "DOLBY_ATMOS",
        "bit_depth": 16,
        "sample_rate": 44100,
        "codecs": "EAC3",
    }


def test_stream_quality_accepts_plain_strings():
    stream = SimpleNamespace(audio_quality="HIGH", audio_mode="STEREO", bit_depth=16, sample_rate=44100)
    info = SimpleNamespace(media_stream=stream, stream_manifest=SimpleNamespace(codecs="MP4A"))
    assert _stream_quality(info)["tier"] == "HIGH"


# --------------------------------------------------------------------------- #
# _TrackedDownload: capture delivered quality, pop it onto the completion event.
# --------------------------------------------------------------------------- #
def test_get_track_stream_info_captures_quality(monkeypatch):
    stream = SimpleNamespace(audio_quality="HI_RES_LOSSLESS", audio_mode="STEREO", bit_depth=24, sample_rate=96000)
    info = SimpleNamespace(media_stream=stream, stream_manifest=SimpleNamespace(codecs="FLAC"))
    monkeypatch.setattr(backend.Download, "_get_track_stream_info", lambda self, media: info)
    td = _new_tracked()
    media = SimpleNamespace(id=99)
    out = td._get_track_stream_info(media)
    assert out is info
    assert td._delivered[td._delivered_key(media)]["tier"] == "HI_RES_LOSSLESS"
    assert td._delivered[td._delivered_key(media)]["bit_depth"] == 24


def test_get_track_stream_info_no_stream_captures_nothing(monkeypatch):
    # A skip_existing short-circuit hands back a TrackStreamInfo with no stream.
    info = SimpleNamespace(media_stream=None, stream_manifest=None)
    monkeypatch.setattr(backend.Download, "_get_track_stream_info", lambda self, media: info)
    td = _new_tracked()
    td._get_track_stream_info(SimpleNamespace(id=99))
    assert td._delivered == {}


def _patch_item_helpers(monkeypatch, return_value):
    monkeypatch.setattr(backend, "name_builder_title", lambda m: "Song Title")
    monkeypatch.setattr(backend, "_fmt_duration", lambda d: "3:00")
    monkeypatch.setattr(backend.Download, "item", lambda self, *a, media=None, event_stop=None, **k: return_value)


def test_item_attaches_path_and_quality_on_real_download(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)
    _patch_item_helpers(monkeypatch, (True, fpath))
    td = _new_tracked()
    td._track_signals = _Relay()
    media = SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180)
    td._delivered[td._delivered_key(media)] = {
        "tier": "LOSSLESS",
        "audio_mode": "STEREO",
        "bit_depth": 16,
        "sample_rate": 44100,
        "codecs": "FLAC",
    }
    ok, _path = td.item(media=media)
    assert ok is True
    done = [e for e in td._track_signals.track_event.emits if e["status"] == "done"]
    assert len(done) == 1
    assert done[0]["path"] == str(fpath)
    assert done[0]["quality"]["tier"] == "LOSSLESS"
    assert td._delivered == {}, "the captured quality must be popped after use"


def test_a_running_event_predicts_atmos_for_a_track_fetched_in_atmos(monkeypatch, tmp_path):
    """Issue #45: the ledger's prediction for a running track comes from this
    event. TIDAL now ships stereo and Atmos under one track id, advertised as
    HI-RES, and with Dolby Atmos on the engine fetches it in Atmos: the honest
    prediction is ATMOS, not the stereo tier the job asked for."""
    _patch_item_helpers(monkeypatch, (True, _make_file(tmp_path)))
    td = _new_tracked()
    track = backend.Track.__new__(backend.Track)
    track.id, track.track_num, track.volume_num, track.duration = 7, 1, 1, 162
    track.audio_modes = ["STEREO", "DOLBY_ATMOS"]
    track.media_metadata_tags = ["LOSSLESS", "HIRES_LOSSLESS", "DOLBY_ATMOS"]
    track.audio_quality = "LOSSLESS"

    def running_expected(atmos_on):
        td._track_signals = _Relay()
        td.settings.data.download_dolby_atmos = atmos_on
        td.item(media=track)
        return [e["expected"] for e in td._track_signals.track_event.emits if e["status"] == "running"]

    assert running_expected(True) == ["ATMOS"]
    assert running_expected(False) == ["HI-RES"], "with Atmos off the stereo copy is fetched"


def test_item_skip_carries_no_quality(monkeypatch, tmp_path):
    # ok=True but nothing was captured (a skip): the event must NOT carry a quality,
    # so the sink does not record an invented quality for a file it did not write.
    fpath = _make_file(tmp_path)
    _patch_item_helpers(monkeypatch, (True, fpath))
    td = _new_tracked()
    td._track_signals = _Relay()
    td.item(media=SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180))
    done = next(e for e in td._track_signals.track_event.emits if e["status"] == "done")
    assert "path" not in done
    assert "quality" not in done


def test_item_failure_pops_capture(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)
    _patch_item_helpers(monkeypatch, (False, fpath))
    td = _new_tracked()
    td._track_signals = _Relay()
    media = SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180)
    td._delivered[td._delivered_key(media)] = {"tier": "LOSSLESS"}
    td.item(media=media)
    failed = next(e for e in td._track_signals.track_event.emits if e["status"] == "failed")
    assert "quality" not in failed
    assert td._delivered == {}, "a non-done outcome still clears the stash (no leak)"


# --------------------------------------------------------------------------- #
# The GUI-thread record sink + the ownershipOf query.
# --------------------------------------------------------------------------- #
def test_done_event_records_and_is_queryable(tmp_path):
    stub = _BridgeStub(tmp_path)
    f = _make_file(tmp_path)
    ev = {"id": "42", "status": "done", "path": str(f), "quality": {"tier": "LOSSLESS", "bit_depth": 16}}
    stub._track_lifecycle(1, ev)
    info = stub.ownershipOf("42")
    assert info["owned"] is True
    assert info["quality_tier"] == "LOSSLESS"
    assert stub.ownershipChanged.emits == ["42"]


def test_done_without_quality_is_not_recorded(tmp_path):
    stub = _BridgeStub(tmp_path)
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "done", "path": str(f)})  # a skip: no quality
    assert stub.ownershipChanged.emits == []  # nothing recorded, nothing announced
    assert stub.own("42") == {"owned": False}


def test_failed_event_is_not_recorded(tmp_path):
    stub = _BridgeStub(tmp_path)
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "failed", "path": str(f), "quality": {"tier": "LOSSLESS"}})
    assert stub.own("42") == {"owned": False}


def test_symlink_records_resolved_target(tmp_path):
    stub = _BridgeStub(tmp_path)
    # realpath resolution is gated on symlink-to-track mode now (it is the
    # only mode that ever hands a link to the sink, and realpath costs a
    # network stat per path component on an SMB library).
    stub.settings.data.symlink_to_track = True
    real = _make_file(tmp_path, "real.flac")
    link = tmp_path / "link.flac"
    link.symlink_to(real)
    stub._track_lifecycle(1, {"id": "7", "status": "done", "path": str(link), "quality": {"tier": "HIGH"}})
    info = stub.ownershipOf("7")
    assert info["owned"] is True
    assert info["path"] == os.path.realpath(str(real)), "symlink mode must record the real file, not the link"


def test_ownership_of_unrecorded_is_not_owned(tmp_path):
    stub = _BridgeStub(tmp_path)
    # The FIRST cold call carries the pending marker (the truth is being
    # fetched; buttons hold their roll animation on it); once the refresh has
    # answered, an unrecorded id is a firm, unmarked "not owned".
    assert stub.ownershipOf("nope") == {"owned": False, "pending": True}
    assert stub.ownershipOf("nope") == {"owned": False}


# --------------------------------------------------------------------------- #
# Videos: a real fetch is captured in _get_media_urls (no track stream info).
# --------------------------------------------------------------------------- #
def _new_video(vid=7):
    v = backend.Video.__new__(backend.Video)
    v.id = vid
    return v


def test_video_url_fetch_captures_marker(monkeypatch):
    monkeypatch.setattr(backend.Download, "_get_media_urls", lambda self, media, stream_manifest=None: ["u1", "u2"])
    td = _new_tracked()
    video = _new_video()
    td._get_media_urls(video)
    assert td._delivered[td._delivered_key(video)] == {"tier": None}


def test_video_no_urls_captures_nothing(monkeypatch):
    monkeypatch.setattr(backend.Download, "_get_media_urls", lambda self, media, stream_manifest=None: [])
    td = _new_tracked()
    td._get_media_urls(_new_video())
    assert td._delivered == {}


def test_track_url_fetch_does_not_overwrite_capture(monkeypatch):
    # Tracks stash real delivered values in _get_track_stream_info; the URL hook
    # must not clobber them with a tier-less video marker.
    monkeypatch.setattr(backend.Download, "_get_media_urls", lambda self, media, stream_manifest=None: ["u1"])
    td = _new_tracked()
    media = SimpleNamespace(id=42)
    td._delivered[td._delivered_key(media)] = {"tier": "LOSSLESS"}
    td._get_media_urls(media)
    assert td._delivered[td._delivered_key(media)] == {"tier": "LOSSLESS"}


def test_video_done_event_records_ownership(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path, "clip.mp4")
    _patch_item_helpers(monkeypatch, (True, fpath))
    td = _new_tracked()
    td._track_signals = _Relay()
    media = SimpleNamespace(id=7, track_num=0, volume_num=1, duration=240)
    td._delivered[td._delivered_key(media)] = {"tier": None}  # as stashed by the URL hook
    td.item(media=media)
    done = next(e for e in td._track_signals.track_event.emits if e["status"] == "done")
    assert done["path"] == str(fpath)
    stub_quality = done["quality"]
    stub = _BridgeStub(tmp_path)
    stub._track_lifecycle(1, {"id": "7", "status": "done", "path": str(fpath), "quality": stub_quality})
    info = stub.ownershipOf("7")
    assert info["owned"] is True
    assert info["quality_tier"] is None


# --------------------------------------------------------------------------- #
# The ownership gate: collection downloads skip tracks already on disk.
# --------------------------------------------------------------------------- #
def test_item_skips_owned_track_without_fetching(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)

    def _boom(self, *a, **k):
        raise AssertionError("super().item must not run for an owned track")

    monkeypatch.setattr(backend, "name_builder_title", lambda m: "Song Title")
    monkeypatch.setattr(backend, "_fmt_duration", lambda d: "3:00")
    monkeypatch.setattr(backend.Download, "item", _boom)
    td = _new_tracked()
    td._track_signals = _Relay()
    td._ownership_of = lambda tid: {"path": str(fpath), "quality_tier": "LOSSLESS"}
    ok, path = td.item(media=SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180))
    assert ok is True
    assert path == "", "a skip must not leak the owned path: items() would m3u its foreign folder"
    assert td.ok_count == 1, "an all-owned collection must still count as a success"
    ev = next(e for e in td._track_signals.track_event.emits if e["status"] == "skipped")
    assert ev["id"] == "42"
    assert "path" not in ev, "a skip must record nothing new"
    # It DOES say what the copy you hold is (the ledger's IN LIBRARY row keeps
    # its tier): the delivered word plus how it was found. Nothing is recorded
    # from it: _track_lifecycle records ownership on "done" events only.
    assert (ev["quality"], ev["owned"]) == ("LOSSLESS", "own")


def test_item_downloads_when_not_owned(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)
    _patch_item_helpers(monkeypatch, (True, fpath))
    td = _new_tracked()
    td._track_signals = _Relay()
    td._ownership_of = lambda tid: None  # store: no live record (never had it, or deleted)
    td.item(media=SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180))
    assert any(e["status"] == "done" for e in td._track_signals.track_event.emits)


def test_item_downloads_when_ownership_lookup_fails(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)
    _patch_item_helpers(monkeypatch, (True, fpath))
    td = _new_tracked()
    td._track_signals = _Relay()

    def _broken(tid):
        raise RuntimeError("store unavailable")

    td._ownership_of = _broken
    td.item(media=SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180))
    assert any(e["status"] == "done" for e in td._track_signals.track_event.emits)


def test_item_skips_equal_or_better_quality(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)

    def _boom(self, *a, **k):
        raise AssertionError("equal-or-better owned quality must not re-fetch")

    monkeypatch.setattr(backend, "name_builder_title", lambda m: "Song Title")
    monkeypatch.setattr(backend, "_fmt_duration", lambda d: "3:00")
    monkeypatch.setattr(backend.Download, "item", _boom)
    td = _new_tracked()  # targets LOSSLESS (rank 2)
    td._track_signals = _Relay()
    td._ownership_of = lambda tid: {"path": str(fpath), "quality_rank": 3}  # HI_RES on disk
    ok, _ = td.item(media=SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180))
    assert ok is True
    assert any(e["status"] == "skipped" for e in td._track_signals.track_event.emits)


def test_item_upgrades_owned_lower_quality_in_place(monkeypatch, tmp_path):
    fpath = _make_file(tmp_path)
    seen = {}

    def _capture(self, *a, media=None, event_stop=None, **k):
        seen["skip_existing"] = self.skip_existing
        return True, fpath

    monkeypatch.setattr(backend, "name_builder_title", lambda m: "Song Title")
    monkeypatch.setattr(backend, "_fmt_duration", lambda d: "3:00")
    monkeypatch.setattr(backend.Download, "item", _capture)
    td = _new_tracked()  # targets LOSSLESS (rank 2)
    td._track_signals = _Relay()
    td._skip_existing_base = True
    td._ownership_of = lambda tid: {"path": str(fpath), "quality_rank": 1}  # HIGH on disk
    ok, _ = td.item(media=SimpleNamespace(id=42, track_num=1, volume_num=1, duration=180))
    assert ok is True
    assert seen["skip_existing"] is False, "an upgrade must overwrite in place, not skip or uniquify"
    assert td.skip_existing is True, "the base path-collision safety is restored after the call"
    assert any(e["status"] == "done" for e in td._track_signals.track_event.emits)


def test_skipped_event_fills_bar_and_records_nothing(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "skipped", "title": "Song", "desc": "d"})
    row = stub.queueTrackState.emits[-1][1]
    assert row["pct"] == 100.0
    assert stub.ownershipChanged.emits == []  # the skip recorded nothing
    assert stub.own("42") == {"owned": False}


def test_deleted_file_reads_as_not_owned(tmp_path):
    stub = _BridgeStub(tmp_path)
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "done", "path": str(f), "quality": {"tier": "LOSSLESS"}})
    assert stub.ownershipOf("42")["owned"] is True
    f.unlink()
    stub.expire("42")  # a fresh cache entry serves until the TTL passes
    assert stub.own("42") == {"owned": False}


def test_owned_copy_below_target_quality_is_not_up_to_date(tmp_path):
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS")
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "done", "path": str(f), "quality": {"tier": "LOSSLESS"}})
    info = stub.ownershipOf("42")
    assert info["owned"] is True
    assert info["up_to_date"] is False, "a LOSSLESS copy under a HI_RES target must offer an upgrade"


def test_owned_copy_at_target_quality_is_up_to_date(tmp_path):
    stub = _BridgeStub(tmp_path, quality_audio="LOSSLESS")
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "done", "path": str(f), "quality": {"tier": "HI_RES_LOSSLESS"}})
    assert stub.ownershipOf("42")["up_to_date"] is True, "equal-or-better must read as current"


def _catalog_track(tags, modes=("STEREO",)):
    """What a page holds for a row on screen: the catalog's advertised tags and
    audio modes are all ownershipOf reads off it."""
    return SimpleNamespace(media_metadata_tags=list(tags) if tags is not None else None, audio_modes=list(modes))


def test_the_button_settles_at_the_release_ceiling_like_the_gate(tmp_path):
    """Issue #40: a mixed playlist under a Max setting. The 16-bit tracks were
    on disk from an earlier run, recorded before their run stamped a ceiling.
    The download gate holds the track and skipped each one as the best that
    exists, so a playlist run fetched nothing for them and a click on the row
    finished in a millisecond, while this ceiling-blind answer kept offering an
    upgrade: DOWNLOAD TRACK on every one of them, forever."""
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS")
    f = _make_file(tmp_path)
    stub._ownership.record("42", str(f), "LOSSLESS")  # no requested or ceiling rank stamped
    stub._objs["track"]["42"] = _catalog_track(["LOSSLESS"])
    info = stub.own("42")
    assert info["owned"] is True
    assert info["up_to_date"] is True, "the gate skips this copy as current, so the button must read DOWNLOADED"


def test_the_button_still_offers_a_real_upgrade_when_the_page_holds_the_track(tmp_path):
    """The control: a release that advertises a hi-res master keeps its
    LOSSLESS copy an upgrade candidate, with or without the track in hand."""
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS")
    f = _make_file(tmp_path)
    stub._ownership.record("42", str(f), "LOSSLESS")
    stub._objs["track"]["42"] = _catalog_track(["HIRES_LOSSLESS", "LOSSLESS"])
    assert stub.own("42")["up_to_date"] is False
    stub._objs["track"].clear()
    stub.expire("42")
    assert stub.own("42")["up_to_date"] is False


def test_a_ceiling_the_button_learns_is_kept_on_the_record(tmp_path):
    """The answer must not swing with the page cache: a long playlist evicts
    its first rows and a search clears every object. Once the button has seen
    the track, the record carries the ceiling and answers alike without it."""
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS")
    f = _make_file(tmp_path)
    stub._ownership.record("42", str(f), "LOSSLESS")
    stub._objs["track"]["42"] = _catalog_track(["LOSSLESS"])
    assert stub.own("42")["up_to_date"] is True
    stub._objs["track"].clear()
    stub.expire("42")  # the next answer re-reads the store, with no track in hand
    assert stub.own("42")["up_to_date"] is True
    assert stub._ownership.ownership_of("42")["ceiling_rank"] == 2


def test_unknown_tags_on_the_held_track_change_nothing(tmp_path):
    """tidalapi leaves media_metadata_tags None on an unavailable track: no
    ceiling is no cap, so the stored ranks decide exactly as before."""
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS")
    f = _make_file(tmp_path)
    stub._ownership.record("42", str(f), "LOSSLESS")
    stub._objs["track"]["42"] = _catalog_track(None)
    assert stub.own("42")["up_to_date"] is False


def test_tierless_video_record_is_always_up_to_date(tmp_path):
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS")
    f = _make_file(tmp_path, "clip.mp4")
    stub._track_lifecycle(1, {"id": "7", "status": "done", "path": str(f), "quality": {"tier": None}})
    info = stub.ownershipOf("7")
    assert info["owned"] is True
    assert info["up_to_date"] is True, "videos have no quality tiers, owned means done"


def test_ownership_of_never_stats_on_the_calling_thread(tmp_path, monkeypatch):
    # The GUI-thread contract: a cache miss answers immediately from what is
    # known and defers the store lookup (which stats the disk) to the pool.
    stub = _BridgeStub(tmp_path)

    class _CapturePool:
        def __init__(self):
            self.started = 0

        def start(self, worker):
            self.started += 1  # deliberately NOT run: simulates a slow stat

    stub._own_pool = _CapturePool()

    def _boom(tid, **kw):
        raise AssertionError("the store must not be queried on the calling thread")

    monkeypatch.setattr(stub._ownership, "ownership_of", _boom)
    assert stub.ownershipOf("42") == {"owned": False, "pending": True}
    assert stub._own_pool.started == 1
    assert stub.ownershipOf("42") == {"owned": False, "pending": True}
    assert stub._own_pool.started == 1, "a pending refresh must not be scheduled twice"


# --------------------------------------------------------------------------- #
# Collection membership learned for free from the per-track download event
# stream: a collection job's tracks are remembered as belonging to its
# media_id as they are first seen, with zero extra network cost.
# --------------------------------------------------------------------------- #
def test_collection_job_learns_membership_from_track_events(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._job_signals[1] = SimpleNamespace(_media_id="album1", _collection=True)
    stub._track_lifecycle(1, {"id": "10", "status": "pending"})
    stub._track_lifecycle(1, {"id": "11", "status": "pending"})
    stub.flush_members()
    assert sorted(stub.collectionMemberIds("album1")) == ["10", "11"]
    assert stub.collectionMembershipChanged.emits == ["album1"]


def test_a_big_job_start_learns_its_members_in_one_write_and_one_signal(tmp_path):
    # Issue #69: a 3700-track playlist with 3580 tracks already on disk
    # reported those skips within seconds of starting. Per track, the GUI
    # thread used to commit a write and every card of that playlist rolled up
    # all its members again; the window stopped answering for the rest of the
    # download.
    stub = _BridgeStub(tmp_path)
    stub._job_signals[1] = SimpleNamespace(_media_id="pl", _collection=True)
    for i in range(3580):
        stub._track_lifecycle(1, {"id": str(i), "status": "skipped"})
    assert stub.collectionMembershipChanged.emits == []
    assert stub.collectionMemberIds("pl") is None, "written on the GUI thread before the flush"
    stub.flush_members()
    assert stub.collectionMembershipChanged.emits == ["pl"]
    assert len(stub.collectionMemberIds("pl")) == 3580


def test_membership_is_learned_regardless_of_track_outcome(tmp_path):
    # Membership is "this track belongs to the collection", independent of
    # whether the download itself succeeded (a failed or skipped track is
    # still a real member, e.g. for an "all owned" rollup elsewhere).
    stub = _BridgeStub(tmp_path)
    stub._job_signals[1] = SimpleNamespace(_media_id="album1", _collection=True)
    stub._track_lifecycle(1, {"id": "10", "status": "failed"})
    stub.flush_members()
    assert stub.collectionMemberIds("album1") == ["10"]


def test_non_collection_job_does_not_record_membership(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._job_signals[1] = SimpleNamespace(_media_id="track10", _collection=False)
    stub._track_lifecycle(1, {"id": "10", "status": "pending"})
    stub.flush_members()
    assert stub.collectionMemberIds("track10") is None


def test_membership_recorded_once_per_track_not_per_event(tmp_path):
    # A track can report more than one lifecycle event (e.g. pending then
    # done); membership is only written on first sight to avoid redundant
    # writes, and repeats are harmless either way (INSERT OR IGNORE).
    stub = _BridgeStub(tmp_path)
    stub._job_signals[1] = SimpleNamespace(_media_id="album1", _collection=True)
    stub._track_lifecycle(1, {"id": "10", "status": "pending"})
    stub._track_lifecycle(1, {"id": "10", "status": "done"})
    stub.flush_members()
    assert stub._ownership.members_of("album1") == ["10"]
    assert stub.collectionMembershipChanged.emits == ["album1"]


def test_collection_member_ids_unknown_collection_is_none(tmp_path):
    stub = _BridgeStub(tmp_path)
    assert stub.collectionMemberIds("never-seen") is None


# ---- first answers are announced in batches ------------------------------------
# A cold query's first answer used to emit ownershipChanged(tid) per id from the
# pool; at launch that was ~1500 signals in two seconds, each running every
# listening card's handler (see ownershipChangedBatch in backend.py). Now the
# pool queues the id and arms ONE GUI-thread flush, which emits every queued id
# as a single ",id1,id2,...," batch.


def test_first_answers_queue_for_one_batch_and_arm_the_flush_once(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub.own("1")
    stub.own("2")
    stub.own("3")
    assert stub.ownershipChanged.emits == []  # no per-id signal from the refresh path
    assert stub._own_announce == ["1", "2", "3"]
    assert stub._ownAnnounceArm.emits == [()]  # armed once, not per answer
    stub._own_announce_flush()
    assert stub.ownershipChangedBatch.emits == [",1,2,3,"]
    assert stub._own_announce == [] and stub._own_announce_armed is False


def test_an_answer_landing_after_a_flush_re_arms(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub.own("1")
    stub._own_announce_flush()
    stub.own("2")
    assert stub._ownAnnounceArm.emits == [(), ()]
    stub._own_announce_flush()
    assert stub.ownershipChangedBatch.emits == [",1,", ",2,"]


def test_a_flush_with_nothing_queued_emits_nothing(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._own_announce_flush()
    assert stub.ownershipChangedBatch.emits == []


def _rollup_cards(stub, cards, rounds=12):
    """Drive collection cards the way QML does: each card rolls up its members,
    the announce batch flushes, and every card with a member in the batch asks
    again. Returns how many rounds still announced something."""
    for name in ("_rollup_scan", "_own_claim_cold", "_own_refresh_many"):
        setattr(stub, name, getattr(WavesBridge, name).__get__(stub, _BridgeStub))
    dirty = list(cards)
    busy = 0
    for _ in range(rounds):
        for ids in dirty:
            stub._rollup_scan(ids)
        before = len(stub.ownershipChangedBatch.emits)
        stub._own_announce_flush()
        if len(stub.ownershipChangedBatch.emits) == before:
            return busy
        busy += 1
        batch = stub.ownershipChangedBatch.emits[-1]
        dirty = [ids for ids in cards if any(f",{t}," in batch for t in ids)]
    return busy


def test_cards_showing_more_tracks_than_the_cache_cap_settle(tmp_path):
    # Issue #69: a big library (a 3700-track playlist, a long Releases page)
    # put more member ids on screen than the cache holds. Every refresh evicted
    # answers another card had just been given, the evicted ids read as cold
    # again, their refresh announced again, and the cards re-asked forever:
    # two ownership threads busy for as long as the page stayed open.
    stub = _BridgeStub(tmp_path)
    stub._OWN_CACHE_MAX = 100
    cards = [[f"c{c}t{i}" for i in range(50)] for c in range(3)]
    assert _rollup_cards(stub, cards) <= 2


def test_answers_nobody_has_asked_for_in_a_while_are_still_evicted(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._OWN_CACHE_MAX = 10
    for i in range(30):
        stub.own(f"t{i}")
    for tid in list(stub._own_cache):
        stub._own_cache[tid] = (-1e9, stub._own_cache[tid][1])  # long unasked
    stub.own("fresh")
    assert len(stub._own_cache) <= 10 and "fresh" in stub._own_cache


def test_a_recorded_download_still_announces_its_id_directly(tmp_path):
    # The download-done path is a single answer about one track: it keeps the
    # per-id signal (the batch is for the cold-cache flood only).
    stub = _BridgeStub(tmp_path)
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "42", "status": "done", "path": str(f), "quality": {"tier": "LOSSLESS"}})
    assert stub.ownershipChanged.emits == ["42"]
    assert stub._own_announce == []


# --------------------------------------------------------------------------- #
# ownedTierOf: the tier the quality menu marks as already in the library.
# --------------------------------------------------------------------------- #
def test_owned_tier_of_answers_a_tracks_own_copy(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.flac")), "HI_RES_LOSSLESS")
    stub.own("t1")
    assert stub.ownedTierOf("t1") == "HI-RES"
    # A tier the store spells TIDAL's way still reaches the menu as one word.
    stub._ownership.record("t2", str(_make_file(tmp_path, "t2.m4a")), "HIGH")
    stub.own("t2")
    assert stub.ownedTierOf("t2") == "HIGH"


def test_owned_tier_of_says_nothing_about_what_is_not_owned(tmp_path):
    stub = _BridgeStub(tmp_path)
    assert stub.ownedTierOf("t1") == "", "a cold answer claimed a copy"
    assert stub.ownedTierOf("") == ""
    # A recorded copy whose file is gone is not owned, so nothing is marked.
    f = _make_file(tmp_path, "gone.flac")
    stub._ownership.record("t1", str(f), "LOSSLESS")
    stub.expire("t1")  # the cold "not owned" above is cached for the TTL
    stub.own("t1")
    assert stub.ownedTierOf("t1") == "LOSSLESS"
    os.remove(f)
    stub.expire("t1")
    stub.own("t1")
    assert stub.ownedTierOf("t1") == ""


def test_an_album_is_marked_only_when_every_track_of_it_is_owned(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._ownership.record_members_replace("a1", ["t1", "t2"])
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.flac")), "LOSSLESS")
    stub.own("t1")
    assert stub.ownedTierOf("a1") == "", "half an album was claimed as in the library"
    stub._ownership.record("t2", str(_make_file(tmp_path, "t2.flac")), "HI_RES_LOSSLESS")
    stub.expire("t2")  # the roll-up above cached t2 as not owned
    stub.own("t2")
    # Owned end to end: the mark states the WEAKEST copy, so it can never
    # promise a quality some of the files are not.
    assert stub.ownedTierOf("a1") == "LOSSLESS"


def test_an_album_with_a_tierless_copy_is_not_marked(tmp_path):
    stub = _BridgeStub(tmp_path)
    stub._ownership.record_members_replace("a1", ["t1"])
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.mp4")), None)
    stub.own("t1")
    assert stub.ownedTierOf("a1") == ""


def test_an_atmos_copy_is_never_marked_as_the_low_tier(tmp_path):
    """Issue #45: TIDAL files every Dolby Atmos stream under LOW (measured live
    2026-10-01: audioMode DOLBY_ATMOS, audioQuality LOW, at every requested
    tier), so ranked as a tier an Atmos copy read as LOW and the quality menu
    marked LOW, AAC 96 as the quality the user holds."""
    stub = _BridgeStub(tmp_path, atmos=True)
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.m4a")), "LOW", audio_mode="DOLBY_ATMOS")
    stub.own("t1")
    assert stub.ownedTierOf("t1") == "ATMOS"
    # A real LOW copy is still LOW: only the mode turns the word.
    stub._ownership.record("t2", str(_make_file(tmp_path, "t2.m4a")), "LOW", audio_mode="STEREO")
    stub.own("t2")
    assert stub.ownedTierOf("t2") == "LOW"


def test_an_album_held_in_atmos_says_atmos_and_a_mixed_one_says_nothing(tmp_path):
    stub = _BridgeStub(tmp_path, atmos=True)
    stub._ownership.record_members_replace("a1", ["t1", "t2"])
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.m4a")), "LOW", audio_mode="DOLBY_ATMOS")
    stub._ownership.record("t2", str(_make_file(tmp_path, "t2.m4a")), "LOW", audio_mode="DOLBY_ATMOS")
    stub.own("t1")
    stub.own("t2")
    assert stub.ownedTierOf("a1") == "ATMOS", "an album held in Atmos was marked as a stereo tier"
    # One track held in stereo beside the Atmos ones: no single quality is
    # true of the album, so no row may be marked (the weakest-tier rule would
    # have named LOW, the Atmos copies' filing tier).
    stub._ownership.record_members_replace("a2", ["t1", "t3"])
    stub._ownership.record("t3", str(_make_file(tmp_path, "t3.flac")), "LOSSLESS", audio_mode="STEREO")
    stub.own("t3")
    assert stub.ownedTierOf("a2") == ""


def test_owned_tier_of_never_stats_on_the_calling_thread(tmp_path, monkeypatch):
    """Same rule as ownershipOf: the menu opens on the GUI thread, and a stat
    on a dropped network mount hangs for seconds."""
    stub = _BridgeStub(tmp_path)
    stub._ownership.record_members_replace("a1", ["t1", "t2"])
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.flac")), "LOSSLESS")
    stub._ownership.record("t2", str(_make_file(tmp_path, "t2.flac")), "LOSSLESS")
    stub.own("t1")
    stub.own("t2")
    stub._own_pool = SimpleNamespace(start=lambda worker: None)  # nothing runs off-thread either

    def _no_stat(path):
        raise AssertionError("statted the disk from the calling thread")

    monkeypatch.setattr(os.path, "isfile", _no_stat)
    assert stub.ownedTierOf("a1") == "LOSSLESS"


def test_owned_answer_names_its_folder_and_library_placement(tmp_path):
    """Issue #38: the done face words itself by where THIS copy lives, and the
    redownload gate names the folder. Without the library mixin (this stub)
    the answer still lands, just never inside a library."""
    stub = _BridgeStub(tmp_path)
    f = tmp_path / "old" / "A" / "01.flac"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"audio")
    stub._ownership.record("901", str(f), "LOSSLESS")
    o = stub.own("901")
    assert o["owned"] is True
    assert o["folder"] == str(f.parent)
    assert o["in_library"] is False

    stub._path_inside_library = lambda p: p.startswith(str(tmp_path / "old"))
    stub._own_cache.clear()
    assert stub.own("901")["in_library"] is True


def _scoped_stub(tmp_path, library_root=""):
    stub = _BridgeStub(tmp_path)
    stub.settings.data.download_base_path = str(tmp_path / "downloads")
    stub._library_root = lambda: library_root
    for name in ("_ownership_roots", "_resolved_root", "_forget_ownership_answers", "_age_ownership_answers"):
        setattr(stub, name, getattr(WavesBridge, name).__get__(stub, _BridgeStub))
    stub._ROOT_RESOLVE_TTL = WavesBridge._ROOT_RESOLVE_TTL
    stub._ownership.set_roots(stub._ownership_roots)
    return stub


def test_a_copy_recorded_through_a_link_stays_owned_after_symlink_mode_is_turned_off(tmp_path):
    """Symlink-to-track mode records each copy by its resolved path. Those
    records are still true after the mode is turned off (the file is still
    there), but the roots were only given their resolved spellings while the
    mode was on, so every copy behind a linked library folder read as not
    owned the moment the switch was flipped, and DOWNLOAD came back over
    albums on disk."""
    real_lib = tmp_path / "real_lib"
    (real_lib / "A").mkdir(parents=True)
    link = tmp_path / "library"
    link.symlink_to(real_lib, target_is_directory=True)
    stub = _scoped_stub(tmp_path, library_root=str(link))
    stub.settings.data.symlink_to_track = True
    f = link / "A" / "01.flac"
    f.write_bytes(b"audio")
    stub._ownership.record("9", os.path.realpath(str(f)), "LOSSLESS")
    assert stub.own("9")["owned"] is True
    stub.settings.data.symlink_to_track = False
    stub._own_cache.clear()
    assert stub.own("9")["owned"] is True, "the record outlived the mode; the root's resolved spelling must too"
    assert os.path.realpath(str(link)) in stub._ownership_roots()


def test_a_folder_is_resolved_once_per_window_not_per_question(tmp_path):
    stub = _scoped_stub(tmp_path, library_root=str(tmp_path / "library"))
    calls = []
    with patch("waves.waves_ui.backend.os.path.realpath", side_effect=lambda p: (calls.append(p), p)[1]):
        stub._ownership_roots()
        stub._ownership_roots()
        stub._ownership_roots()
    assert len(calls) == 2, "two folders, one resolve each, however many questions are asked"


def test_the_bridge_looks_only_in_the_download_and_library_folders(tmp_path):
    """Issue #38: a copy left in an earlier download folder is not owned."""
    stub = _scoped_stub(tmp_path, library_root=str(tmp_path / "library"))
    assert stub._ownership_roots() == [str(tmp_path / "downloads"), str(tmp_path / "library")]
    for tid, folder in (("1", "old"), ("2", "downloads"), ("3", "library")):
        f = tmp_path / folder / "A" / "01.flac"
        f.parent.mkdir(parents=True)
        f.write_bytes(b"audio")
        stub._ownership.record(tid, str(f), "LOSSLESS")
    assert stub.own("1") == {"owned": False}
    assert stub.own("2")["owned"] is True
    assert stub.own("3")["owned"] is True


def test_the_library_folder_is_one_root_when_it_is_the_download_folder(tmp_path):
    stub = _scoped_stub(tmp_path, library_root=str(tmp_path / "downloads"))
    assert stub._ownership_roots() == [str(tmp_path / "downloads")]


def test_a_moved_folder_re_asks_every_cached_answer(tmp_path):
    stub = _scoped_stub(tmp_path)
    f = tmp_path / "music" / "01.flac"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"audio")
    stub._ownership.record("7", str(f), "LOSSLESS")
    assert stub.own("7") == {"owned": False}

    stub.settings.data.download_base_path = str(tmp_path / "music")
    stub._forget_ownership_answers()
    assert "7" in stub._own_announce
    assert stub.own("7")["owned"] is True


def test_a_parked_page_learns_of_a_deleted_file_on_the_max_age_tick(tmp_path):
    """The TTL is checked only when something asks. A page the user parked
    on never asked again, so a file deleted in Finder read as DOWNLOADED
    until the next navigation. The max-age tick ages every answer and
    announces it, so the on-screen buttons re-ask."""
    stub = _scoped_stub(tmp_path)
    stub.settings.data.download_base_path = str(tmp_path / "music")
    f = tmp_path / "music" / "01.flac"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"audio")
    stub._ownership.record("7", str(f), "LOSSLESS")
    assert stub.own("7")["owned"] is True

    f.unlink()
    assert stub.ownershipOf("7")["owned"] is True, "inside the TTL the cache still says owned"

    stub._own_announce.clear()
    stub._downloads_running = lambda: True
    stub._age_ownership_answers()
    assert stub._own_announce == [], "a running download is not made to share the volume with a re-stat storm"

    stub._downloads_running = lambda: False
    stub._age_ownership_answers()
    assert "7" in stub._own_announce
    assert stub.own("7") == {"owned": False}


def test_a_stereo_choice_on_an_atmos_copy_offers_the_stereo_download(tmp_path):
    """A release carrying Atmos beside stereo, held in Atmos, with the setting
    on: the copy is current. Choosing a stereo tier on it in the quality menu
    asks for a stereo file, which the Atmos copy is not, so the button offers
    the download instead of reading DOWNLOADED over a file that is not what
    was asked for."""
    stub = _BridgeStub(tmp_path, quality_audio="HI_RES_LOSSLESS", atmos=True)
    stub._ownership.record("t1", str(_make_file(tmp_path, "t1.m4a")), "LOW", audio_mode="DOLBY_ATMOS")
    stub._objs["track"]["t1"] = _catalog_track(["HIRES_LOSSLESS", "LOSSLESS"], modes=("STEREO", "DOLBY_ATMOS"))
    assert stub.own("t1")["up_to_date"] is True
    stub._quality_overrides = {"t1": "LOSSLESS"}
    stub.expire("t1")
    assert stub.own("t1")["up_to_date"] is False, "a stereo choice still read the Atmos copy as current"
    # DEFAULT is no choice: it follows the setting, Atmos.
    stub._quality_overrides = {"t1": "DEFAULT"}
    stub.expire("t1")
    assert stub.own("t1")["up_to_date"] is True


# ----- download history (a settled queue row is logged) ----------------------


def _history_stub(tmp_path, kind="album"):
    """The ownership stub plus one queue row and the history wiring. The
    queued _historySettle is recorded, and the test delivers it by hand."""
    stub = _BridgeStub(tmp_path)
    stub._queue_index = {
        1: {
            "qid": 1,
            "status": "running",
            "reason": "",
            "type": kind,
            "media_id": "77",
            "name": "N",
            "artist": "A",
            "art": "",
            "landed": "",
            "mixJson": "[]",
            "tracks": 3,
        }
    }
    stub._queue_mark_changed = lambda qid: None
    stub._historySettle = _Signal()
    stub.historyChanged = _Signal()
    stub.historyLoaded = _Signal()
    stub._history_pool = _SyncPool()
    stub._history_launch = "L"
    stub._history_settled = set()
    for name in ("_set_queue_status", "_history_settle", "loadHistory", "clearHistory"):
        setattr(stub, name, getattr(WavesBridge, name).__get__(stub, _BridgeStub))
    return stub


def _settle(stub, status):
    stub._set_queue_status(1, status)
    for qid in stub._historySettle.emits:
        stub._history_settle(qid)
    stub._historySettle.emits.clear()


def _history(stub):
    rows, _more = stub._ownership.history_page(0, 50)
    return rows


def test_a_done_row_logs_its_tracks(tmp_path):
    stub = _history_stub(tmp_path)
    stub._job_tracks[1] = {
        "a": {"id": "a", "num": 2, "title": "two", "status": "done", "quality": "LOSSLESS"},
        "b": {"id": "b", "num": 1, "title": "one", "status": "skipped", "quality": ""},
    }
    _settle(stub, "done")
    (row,) = _history(stub)
    assert (row["name"], row["kind"], row["saved"], row["total"]) == ("N", "album", 1, 2)
    assert [t["title"] for t in row["tracks"]] == ["one", "two"]  # album order
    assert stub.historyChanged.emits


def test_a_row_that_saved_nothing_is_not_logged(tmp_path):
    stub = _history_stub(tmp_path)
    stub._job_tracks[1] = {"a": {"id": "a", "num": 1, "title": "x", "status": "failed"}}
    _settle(stub, "failed")
    stub._job_tracks[1] = {"a": {"id": "a", "num": 1, "title": "x", "status": "skipped"}}
    _settle(stub, "done")
    assert _history(stub) == []


def test_a_stopped_row_with_saved_tracks_is_logged_and_a_late_track_updates_it(tmp_path):
    stub = _history_stub(tmp_path)
    stub._job_tracks[1] = {
        "a": {"id": "a", "num": 1, "title": "x", "status": "done", "quality": "LOSSLESS"},
        "b": {"id": "b", "num": 2, "title": "y", "status": "running"},
    }
    _settle(stub, "cancelled")
    assert [(r["status"], r["saved"]) for r in _history(stub)] == [("cancelled", 1)]
    # The second track finishes writing after STOP: the same entry is rewritten.
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "b", "status": "done", "path": str(f), "quality": {"tier": "LOSSLESS"}})
    assert [(r["status"], r["saved"]) for r in _history(stub)] == [("cancelled", 2)]
    # The late track carries the moment its file landed.
    late = next(t for t in _history(stub)[0]["tracks"] if t["id"] == "b")
    assert late["saved_at"] > 0


def test_load_history_reads_locally_and_clear_empties_it(tmp_path):
    stub = _history_stub(tmp_path)
    stub._logged_in = False  # signed out: still answers, never asks TIDAL
    stub._job_tracks[1] = {"a": {"id": "a", "num": 1, "title": "x", "status": "done"}}
    _settle(stub, "done")
    stub.loadHistory(0)
    rows, more, offset = stub.historyLoaded.emits[-1]
    assert (len(rows), more, offset) == (1, False, 0)
    assert rows[0]["id"] == "L:1" and '"x"' in rows[0]["tracksJson"] and "tracks" not in rows[0]
    assert len(rows[0]["date"]) == 10 and rows[0]["time"][-2:] in ("AM", "PM")
    stub.clearHistory()
    assert _history(stub) == []


def test_a_refresh_rereads_every_row_already_shown(tmp_path):
    stub = _history_stub(tmp_path)
    for qid in range(1, 63):
        stub._ownership.record_history("L", qid, {"kind": "track", "saved": 1, "total": 1, "tracks": []})
    stub.loadHistory(0)
    rows, more, _ = stub.historyLoaded.emits[-1]
    assert (len(rows), more) == (50, True)
    stub.loadHistory(0, "", False, 62)
    rows, more, _ = stub.historyLoaded.emits[-1]
    assert (len(rows), more) == (62, False)


def test_a_late_track_after_clear_does_not_bring_the_entry_back(tmp_path):
    stub = _history_stub(tmp_path)
    stub._job_tracks[1] = {
        "a": {"id": "a", "num": 1, "title": "x", "status": "done"},
        "b": {"id": "b", "num": 2, "title": "y", "status": "running"},
    }
    _settle(stub, "cancelled")
    stub.clearHistory()
    assert stub.historyChanged.emits[-1] == ""
    f = _make_file(tmp_path)
    stub._track_lifecycle(1, {"id": "b", "status": "done", "path": str(f), "quality": {"tier": "LOSSLESS"}})
    assert _history(stub) == []


def test_one_entry_is_read_as_the_filters_see_it(tmp_path):
    stub = _history_stub(tmp_path)
    stub.historyEntry = _Signal()
    stub.loadHistoryEntry = WavesBridge.loadHistoryEntry.__get__(stub, _BridgeStub)
    stub._job_tracks[1] = {"a": {"id": "a", "num": 1, "title": "Blue Song", "status": "done"}}
    _settle(stub, "done")
    assert stub.historyChanged.emits[-1] == "L:1"
    stub.loadHistoryEntry("L:1", "album", "blue")
    entry_id, rows = stub.historyEntry.emits[-1]
    assert entry_id == "L:1" and [r["id"] for r in rows] == ["L:1"] and "tracksJson" in rows[0]
    stub.loadHistoryEntry("L:1", "track", "")  # not that kind: nothing to show
    assert stub.historyEntry.emits[-1] == ("L:1", [])
    stub.loadHistoryEntry("L:1", "", "red")  # not in the search: nothing to show
    assert stub.historyEntry.emits[-1] == ("L:1", [])


def test_history_stamp_is_a_day_and_a_12_hour_time():
    ts = time.mktime((2026, 11, 24, 0, 5, 0, 0, 0, -1))
    assert backend._history_stamp(ts) == ("2026-11-24", "12:05 AM")
    assert backend._history_stamp(ts + 15 * 3600) == ("2026-11-24", "3:05 PM")
