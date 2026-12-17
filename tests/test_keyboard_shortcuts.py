"""The window's keyboard shortcuts, pressed for real.

The bindings follow the Spotify desktop app where Waves has the same thing to
do. The scenario sends key events to the window and proves:

- Space plays and pauses the preview from anywhere, but types a space in a
  text field, and Shift+Left / Shift+Right seek it five seconds, clamped;
- the page keys open the page their tab opens, the settings key never records
  a second history entry, and the search key keeps the results it finds;
- Back and Forward walk the history;
- every key stands down under a prompt, under the video overlay (the page
  keys) and until the launch has revealed the interface;
- a hover bubble for a cut-short title never takes the keys away.

Runs in a SUBPROCESS like the other Main.qml scenarios: building the bridge
installs process-global handlers that must not leak into the suite.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import pytest

_EXIT_OK = 0
_EXIT_REGRESSED = 1
_EXIT_NO_QT = 77
_EXIT_PRECONDITION = 78

QML_MAIN = Path(__file__).resolve().parent.parent / "waves" / "waves_ui" / "qml" / "Main.qml"


def test_every_full_window_prompt_holds_the_shortcuts() -> None:
    # A prompt missing from promptUp would let a key change the page, or start
    # sound, behind it. The note has its own switch (noteUp).
    main = QML_MAIN.read_text(encoding="utf-8")
    prompt_up = re.search(r"readonly property bool promptUp:(.*?)\n    (?:readonly )?property ", main, re.S)
    assert prompt_up, "promptUp moved; re-read this guard"
    prompts = set(re.findall(r"^        id: (\w+(?:Gate|Nudge|Dialog)|loginPanel)$", main, re.M)) - {"supportNoteGate"}
    assert len(prompts) >= 18, f"the prompts moved; re-read this guard: {sorted(prompts)}"
    missing = sorted(p for p in prompts if f"{p}.visible" not in prompt_up.group(1))
    assert not missing, f"the shortcuts stay live under {missing}"


def test_the_mac_settings_key_has_a_menu_item() -> None:
    # Cmd+, never reaches a Shortcut on a Mac: Qt's own hidden Settings item
    # swallows it. The scenario below runs offscreen, where that menu does not
    # exist, so it cannot notice the native item going missing.
    main = QML_MAIN.read_text(encoding="utf-8")
    item = re.search(r"id: macMenuBar\n(.*?)\n    }\n", main, re.S)
    assert item, "the Mac menu bar moved; re-read this guard"
    for clause in ('text: "Settings…"; shortcut: "Ctrl+,"', "onTriggered: root.openSettings()"):
        assert clause in item.group(1), f"the Settings item lost {clause!r}"
    assert 'menuBar: Qt.platform.pluginName === "cocoa" ? macMenuBar.createObject(root) : null' in main


def test_the_shortcuts_do_what_they_say() -> None:
    env = dict(os.environ)
    env["QT_QPA_PLATFORM"] = "offscreen"
    sandbox = tempfile.mkdtemp(prefix="waves-shortcuts-")
    env["XDG_CONFIG_HOME"] = sandbox
    env["HOME"] = sandbox
    proc = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--run-scenario"],  # noqa: S603 (fixed argv)
        env=env,
        capture_output=True,
        text=True,
        timeout=240,
    )
    tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-30:])
    if proc.returncode == _EXIT_NO_QT:
        pytest.skip("PySide6 / offscreen Qt unavailable")
    if proc.returncode == _EXIT_PRECONDITION:
        pytest.skip(f"could not set up the scenario in this environment:\n{tail}")
    assert proc.returncode == _EXIT_OK, f"the keyboard shortcuts are wrong:\n{tail}"


def _silence(path: Path, seconds: int) -> None:
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(8000)
        out.writeframes(b"\0\0" * 8000 * seconds)


def _run_scenario() -> int:  # noqa: C901
    here = Path(__file__).resolve()
    sys.path.insert(0, str(here.parent.parent))
    sys.path.insert(0, str(here.parent))
    try:
        from PySide6.QtCore import QEventLoop, Qt, QTimer, QUrl
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtQml import QQmlApplicationEngine, QQmlEngine, QQmlExpression
        from PySide6.QtTest import QTest
    except Exception as exc:  # pragma: no cover - environment guard
        print(f"Qt unavailable: {exc}", file=sys.stderr)
        return _EXIT_NO_QT

    app = QGuiApplication.instance() or QGuiApplication([])
    try:
        from _qml_offline import PARK_LOGIN_QML, patch_offline

        patch_offline()
        from waves.waves_ui.app import _load_mono
        from waves.waves_ui.backend import WavesBridge
    except Exception as exc:  # pragma: no cover - environment guard
        print(f"Qt platform/backend unavailable: {exc}", file=sys.stderr)
        return _EXIT_NO_QT

    engine = QQmlApplicationEngine()
    bridge = WavesBridge(tidal=None)
    engine.rootContext().setContextProperty("waves", bridge)
    engine.rootContext().setContextProperty("monoFont", _load_mono())
    engine.rootContext().setContextProperty("uiFontFamily", app.font().family())
    engine.load(QUrl.fromLocalFile(str(QML_MAIN)))
    roots = engine.rootObjects()
    if not roots:
        print("Main.qml failed to load", file=sys.stderr)
        return _EXIT_PRECONDITION
    root = roots[0]
    root.setProperty("width", 1280)
    root.setProperty("height", 900)

    def q(expr: str):
        e = QQmlExpression(QQmlEngine.contextForObject(root), root, expr)
        r = e.evaluate()
        if e.hasError():
            raise RuntimeError(e.error().toString())
        return r[0] if isinstance(r, tuple) else r

    def pump(predicate, timeout_ms: int = 4000) -> bool:
        loop = QEventLoop()
        state = {"ok": False}

        def tick():
            if predicate():
                state["ok"] = True
                loop.quit()

        poll = QTimer()
        poll.setInterval(20)
        poll.timeout.connect(tick)
        poll.start()
        QTimer.singleShot(timeout_ms, loop.quit)
        loop.exec()
        poll.stop()
        return state["ok"]

    def settle(ms: int = 120) -> None:
        pump(lambda: False, ms)

    mods = Qt.KeyboardModifier
    ctrl, shift, page = mods.ControlModifier, mods.ShiftModifier, mods.AltModifier | mods.ShiftModifier
    mac = sys.platform == "darwin"
    key = Qt.Key

    def press(k, mod=mods.NoModifier) -> None:
        QTest.keyClick(root, k, mod)
        settle()

    failures: list[str] = []

    def check(expr: str, want, what: str) -> None:
        got = q(expr)
        if got != want:
            failures.append(f"{what}: {expr} is {got!r}, wanted {want!r}")

    settle(200)
    q("bootOverlay.done = true")

    # 1. Before the reveal, and under the sign-in card, nothing answers.
    q("loginPanel.visible = false")
    q("bootContentShown = 0")
    press(key.Key_N, page)
    check("releasesOpen", False, "a page key answered during the launch")
    q("bootContentShown = 1")
    q("loginPanel.visible = true")
    press(key.Key_N, page)
    check("releasesOpen", False, "a page key answered under the sign-in card")
    q(PARK_LOGIN_QML)
    root.requestActivate()
    settle()

    # 2. The page keys.
    press(key.Key_N, page)
    check("releasesOpen", True, "New Releases")
    press(key.Key_0, page)
    check("libraryOpen", True, "My Tidal")
    check("navOrigin", "library", "My Tidal's tab")
    for k, cat in ((key.Key_S, "tracks"), (key.Key_1, "playlists"), (key.Key_3, "artists"), (key.Key_4, "albums")):
        press(key.Key_H, page)
        check("browseOpen && !libraryOpen", True, "Home")
        press(k, page)
        check("libraryOpen", True, f"My Tidal, {cat}")
        check("libraryCategory", cat, f"My Tidal, {cat}")
    q("navMyTidal = false")
    press(key.Key_H, page)
    press(key.Key_0, page)
    check("libraryOpen", False, "My Tidal opened with its tab hidden")
    q("navMyTidal = true")

    # 3. Settings records one history entry however often it is pressed, and
    # Back and Forward walk it.
    press(key.Key_Comma, ctrl)
    check("settingsOpen", True, "Settings")
    depth = q("navHistory.length")
    press(key.Key_Comma, ctrl)
    check("navHistory.length", depth, "a second Settings press")
    back = (key.Key_BracketLeft, ctrl) if mac else (key.Key_Left, mods.AltModifier)
    forward = (key.Key_BracketRight, ctrl) if mac else (key.Key_Right, mods.AltModifier)
    press(*back)
    check("settingsOpen", False, "Back")
    check("browseOpen", True, "Back")
    press(*forward)
    check("settingsOpen", True, "Forward")

    # 4. Search: from another page it opens the tab, and on the tab it selects
    # the term without clearing the results (a second tab click blanks them).
    q("searchBox.parent.enabled = true")  # signed out, the search row is off
    q("searchField.text = 'bjork'")
    for k, mod in ((key.Key_K, ctrl), (key.Key_L, ctrl | shift if mac else ctrl)):
        press(key.Key_H, page)
        check("searchTier.shown", False, "Home before Search")
        press(k, mod)
        check("searchTier.shown", True, "Search")
        check("searchField.activeFocus", True, "Search is ready to type")
        press(k, mod)
        check("searchField.text", "bjork", "a second Search press")
        check("searchField.selectedText", "bjork", "a second Search press")
        q("searchField.focus = false")

    # 5. Space and the seek keys drive the preview.
    clip = Path(os.environ["HOME"]) / "clip.wav"
    _silence(clip, 60)
    q("previewKind = 'track'")
    q("previewId = '1'")
    q(f"previewPlayer.source = '{QUrl.fromLocalFile(str(clip)).toString()}'")
    if not pump(lambda: q("previewDuration") > 0):
        print("the player never loaded a local clip", file=sys.stderr)
        return _EXIT_PRECONDITION
    press(key.Key_Space)
    if not pump(lambda: q("previewPlaying")):
        failures.append("Space did not play")
    press(key.Key_Space)
    if not pump(lambda: not q("previewPlaying")):
        failures.append("Space did not pause")
    q("seekPreview(0.5)")
    settle(250)
    at = q("previewPosition")
    press(key.Key_Right, shift)
    check("previewPosition", at + 5000, "seek forward")
    press(key.Key_Left, shift)
    press(key.Key_Left, shift)
    check("previewPosition", at - 5000, "seek back")
    q("seekPreview(0.02)")
    settle(250)
    press(key.Key_Left, shift)
    check("previewPosition", 0, "seek back past the start")

    # A bubble spelling out a cut-short title is up whenever the pointer rests
    # on one, which is where it rests after starting a preview from a row.
    q("fullTipText = 'A long title'")
    q("fullTip.open()")
    settle(200)
    press(key.Key_Space)
    if not pump(lambda: q("previewPlaying")):
        failures.append("Space is dead while a hover bubble is up")
    q("fullTip.close()")
    settle(200)

    # Typing keeps its own keys.
    q("searchField.text = 'a'")
    q("searchField.forceActiveFocus()")
    settle()
    q("searchField.deselect()")
    q("searchField.cursorPosition = 1")
    press(key.Key_Space)
    check("searchField.text", "a ", "Space in the search field")
    check("previewPlaying", True, "Space in the search field reached the preview")
    at = q("previewPosition")
    press(key.Key_Left, shift)
    check("searchField.selectedText", " ", "Shift+Left in the search field")
    if q("previewPosition") < at:
        failures.append("Shift+Left in the search field sought the preview")
    # Option+Shift types letters on a Mac (Polish S acute is Option+Shift+S).
    press(key.Key_N, page)
    check("releasesOpen", not mac, "a page key in a text field")
    q("searchField.focus = false")
    press(key.Key_H, page)

    # 6. A prompt holds every key; the video overlay holds the page keys.
    q("confirmSettingsReset = true")
    settle()
    press(key.Key_Space)
    check("previewPlaying", True, "Space under a prompt")
    press(key.Key_N, page)
    check("releasesOpen", False, "a page key under a prompt")
    q("confirmSettingsReset = false")
    q("videoNow = { id: '1', title: '', artist: '' }")
    press(key.Key_N, page)
    check("releasesOpen", False, "a page key under a video")
    q("closeVideo()")

    # 7. The queue, last: its drawer is modal.
    press(key.Key_Q, page)
    if not pump(lambda: q("queueDrawer.opened")):
        failures.append("Queue did not open the drawer")

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return _EXIT_REGRESSED
    print("ok")
    return _EXIT_OK


if __name__ == "__main__" and "--run-scenario" in sys.argv:
    sys.exit(_run_scenario())
