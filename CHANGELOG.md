# Changelog

All notable user-facing changes to Waves are documented here, newest first.
Each release section becomes the GitHub Release notes for that version, so keep
bullets short, objective, and written for end users.

Format per release: `## vX.Y.Z (YYYY-MM-DD)` followed by any of the subheadings
**Added**, **Changed**, **Fixed**, **Removed**, each a bullet list, always in
that order (a test enforces it). Section headings and their bullets carry a
leading emoji accent (for example ✨ Added, 🔧 Changed, 🐛 Fixed). Changes land
under **Unreleased** as they are made; cutting a release renames that section
to the new version.

A bullet is written on one line, however long it runs. GitHub renders a Release
body with every newline turned into a line break, so a bullet wrapped across
source lines arrives on the Releases page broken mid-sentence, one ragged
fragment per source line. A test enforces it.

A bullet that closes a reported issue names it in full and links to it:
`([issue #11](https://github.com/iamprivacy/Waves/issues/11))`, never a bare
`(#11)`. These notes are read outside the repo (release emails, the website,
package managers), where a bare number is neither a link nor obviously an
issue. A test enforces it.

## Unreleased

### ✨ Added

- ⌨️ Keyboard shortcuts for playback, search and every page, with the same keys as the Spotify desktop app: Space plays and pauses, Shift+Left and Shift+Right seek, Cmd+K (Ctrl+K on Windows and Linux) searches. The README lists them all.

## 🗂️ v0.2.13 (2026-11-30)

### 🔧 Changed

- 📦 Waves now uses a newer version of certifi (2026.11.20), which updates the certificates it trusts for secure connections.

### 🐛 Fixed

- 🪻 Canceling a Lavender download now brings the Download button back right away.

## 🗂️ v0.2.12 (2026-11-29)

### 🐛 Fixed

- 🧊 Waves no longer stops responding when you start downloading a very large playlist ([issue #69](https://github.com/iamprivacy/Waves/issues/69)).
- 🌀 Waves should no longer keep your processor busy while a page shows a big library or a long playlist ([issue #69](https://github.com/iamprivacy/Waves/issues/69)).
- 👥 Releases by a different artist with the same name are caught more reliably.
- 🏷️ Real releases are no longer set apart for an artist who changed labels when your library holds only a few of their albums.
- 🎤 An artist's guest appearances on other artists' releases are no longer set apart.
- 🆕 New releases an artist puts out on their own are no longer set apart.

## 🗂️ v0.2.11 (2026-11-27)

### ✨ Added

- 🪻 **Ask Lavender first** (in the **Prefer LRCLIB lyrics** tile) lets the [Lavender](https://getlavender.dev) app find your lyrics with its own settings, and can download Lavender for you. Off by default, needs Lavender v0.1.5 or newer, and not yet tested on Windows and Linux.

### 🔧 Changed

- 🧭 With Also check MusicBrainz on (Settings, Releases), a release from an artist you follow shows the day it first came out when TIDAL only has a later one.
- 📶 The progress bar for app updates, FFmpeg and Lavender downloads is prettier and smoother.

### 🐛 Fixed

- 🔔 A new version of an older album that TIDAL dates as the original now shows the day it really came out, in Releases and everywhere else.
- 🏷️ An album no longer says it is partly in your library when you only have a single, an EP or another edition of it.
- 📥 An album you download shows its IN LIBRARY badge as soon as it finishes, even when your library is on a network share.
- 💿 An album saved with "best of both" no longer shows as done when a song was lost to a dropped connection, and its rescued songs are no longer called "no longer on TIDAL".
- 🖱️ Clicking download again on an album that is already downloading no longer shows it as queued.
- 🧹 Reset application now clears everything, even when a settings change was still being saved.
- 💾 A settings change made right before quitting is no longer lost.
- 🗄️ A library on a network share that stopped answering is no longer reconnected over and over, and a canceled library scan is no longer reported as a crash.
- 🔗 A library on a network share is recognized when its folder is a link or its path is spelled with different capitals.
- ⏹️ Quitting during an app update download now stops the download.

## 🗂️ v0.2.10 (2026-11-25)

### ✨ Added

- 📜 A **Download history** page, opened with **HISTORY** at the bottom of the queue, lists what Waves saved and when, and each album or playlist opens to show every track and when its file was saved. Search it by album, artist or song, filter it by kind, sort it newest or oldest first, and empty it with **CLEAR HISTORY**, which never deletes your files.
- 🌊 The logo in the top bar now moves with the music while a preview plays. **Logo equalizer** (Settings → Appearance) picks the look (rolling water, dot bars or scrolling dots) or turns it off.
- 🏷️ A new **Primary artist only in file names** setting keeps just a song's first artist in its file name, for shorter names.
- ❤️ **My Tidal button** (Settings → Appearance) hides the My Tidal tab in the top bar if you don't use it.
- 🩺 Diagnostic reports now list your processor, graphics card, memory and display so slowdowns can be matched to a machine, and with verbose diagnostics on they also record dropped frames and CPU use. **Also hide my hardware** (Settings → Diagnostics) leaves the hardware out.

### 🔧 Changed

- 🎨 Buttons across the app look more alike.
- 📊 The **QUEUE** button shows the last 12 seconds of download speed as bars, with the percent and speed easy to read over them.
- ⚡ Performance improvements make browsing and scrolling smoother overall.

### 🐛 Fixed

- 🏷️ With "Primary album artist for folders" turned on, file names now list every artist of the song instead of only the album's first artist, and songs on a compilation are no longer named "Various Artists"; files already downloaded keep their names and are not downloaded again ([issue #68](https://github.com/iamprivacy/Waves/issues/68)).
- ⬇️ A downloading album or playlist row's progress bar now fills smoothly, instead of freezing and then jumping ahead.
- ❤️ The filter chips on My Tidal stay on one line at every window width.

## 🗂️ v0.2.9 (2026-11-23)

### ✨ Added

- 👥 When you follow the wrong one of several TIDAL artists with the same name, Waves switches the follow to the one your library's albums belong to and says so on that artist's page, naming those albums, with UNDO; when it is less sure, the page asks first with SWITCH and KEEP. Both are marked in your Following list. Your TIDAL favorites are not changed.
- 🏷️ The in-library mark on an artist shows only for the one your library holds, not for other artists with the same name, and their artist page says the one in your library is a different artist, with a button to open it.
- 🗂️ When one TIDAL profile holds several artists with the same name, the releases that do not belong to the one in your library stay out of Releases, notifications and automatic downloads, and sit in a folded **Other artists named …** section at the bottom of the artist page.

### 🐛 Fixed

- 🏷️ Explicit songs downloaded with "Mark explicit in title" turned on now show as in your library, instead of offering a download while the album said it was in your library.
- 🔄 An update that cannot clear a folder left by an earlier update now stops with a message, instead of leaving an app that will not open.
- 🔔 New releases are no longer missed when a releases check fails partway through.
- ⬇️ Releases set to download automatically are still downloaded when Waves is quit during a releases check.
- ⚙️ Waves settings are no longer reset to defaults when the settings file cannot be read for a moment.
- 🎬 A video whose last part failed to download is no longer marked as finished.
- 💿 Two editions with the same name downloading at the same time no longer overwrite each other or fail at random.
- 🔗 With **Symlink into track folder** and **Track-number padding** on, tracks are no longer downloaded a second time.
- 📃 A playlist with a very long name now keeps its .m3u8 extension.
- 🪟 On Windows, a playlist track copied instead of linked is no longer left cut off when the disk fills up.
- 🩺 Diagnostics reports now hide your user name in Linux removable-drive paths (/media and /run/media).

## 🗂️ v0.2.8 (2026-11-21)

### ✨ Added

- 🖼️ **Baseline JPEG covers** (Settings → Tags & Artwork, off by default): saves the embedded art and the cover file as baseline JPEG for players that cannot show progressive covers, such as Rockbox, as **Smaller files** or **Closest to original**. Thanks to EndoVendor for the idea and the first version ([pull request 64](https://github.com/iamprivacy/Waves/pull/64)).
- 🏷️ **Cover file name** (Settings → Tags & Artwork): the saved cover can be named something other than cover.jpg, such as folder.jpg for Windows Explorer and players that look for it; a cover already saved under another name is kept ([issue #66](https://github.com/iamprivacy/Waves/issues/66)).
- 💿 **Skip ones an album holds** (Settings → Discography & Editions, under EPs & singles, off by default): Download discography leaves out an EP or single whose every track is already on a bigger release in the same download, so pre-release singles stop doubling up ([issue #67](https://github.com/iamprivacy/Waves/issues/67)).
- 📄 **Import list** and **Export list** (Settings → Releases): export the artists you follow to a .csv or .txt file, or follow everyone named in one (one name per line, or an Artist column) after reviewing the matches, with or without a library ([issue #65](https://github.com/iamprivacy/Waves/issues/65)).
- ☕ A note from the developer opens at each launch, with a way to support Waves and a link for job offers.

### 🐛 Fixed

- ⚡ A song you just downloaded shows its in-library mark within a few seconds, instead of only after a rescan of your whole library.

## 🗂️ v0.2.7 (2026-11-18)

### 🐛 Fixed

- 🔑 A sign-in that fails says why on the sign-in panel instead of seeming to do nothing, including when the wrong link is pasted ([issue #63](https://github.com/iamprivacy/Waves/issues/63)).
- 🔒 Diagnostic logs no longer keep your TIDAL account number.

## 🗂️ v0.2.6 (2026-11-17)

### 🐛 Fixed

- ✅ An album by two or more artists is recognized as in your library however its files name the artists (even the first artist only): its cover and its songs show the in-library mark, and automatic downloads skip it.
- 🍎 On macOS an update keeps Waves in its Dock spot instead of adding a second icon.

## 🗂️ v0.2.5 (2026-11-14)

### ✨ Added

- 📖 **Fill missing artist bios** (Settings → Appearance, off by default): artists with no TIDAL bio get one from Wikipedia or Discogs, with the source credited.

### 🔧 Changed

- 📈 The QUEUE button shows just the download speed, without the time left.
- 🔔 New releases from followed artists show up within about a minute of opening Waves or pressing CHECK NOW.
- 👾 A new app icon.

### 🐛 Fixed

- 🔔 Unfollowing an artist removes their releases from the Releases page right away.
- 📈 The QUEUE button's speed chart spans the whole button and no longer stops partway on quick albums.
- ⏳ A download in its final steps says FINALIZING on its button without a hover.

## 🗂️ v0.2.4 (2026-11-14)

### ✨ Added

- 🎚️ Search results can be sorted by **Quality**, from hi-res down ([issue #52](https://github.com/iamprivacy/Waves/issues/52)).
- 🪪 Hovering an artist's name opens a card with their picture, bio, top tracks, latest releases and a FOLLOW button. **Artist cards on hover** (Settings → Appearance) turns it off.
- 🪟 Closing the window can keep Waves running in the background, so downloads and release checks carry on. Choose with **When the window is closed** (Settings → Appearance).

### 🔧 Changed

- 📈 The QUEUE button shows the whole batch at once: speed, overall progress and time left.
- 🔢 The QUEUE count goes past 99, up to 9k+.
- ✨ Fewer sparks on the QUEUE count during big batches, and a failed track no longer flashes red and shakes.

### 🐛 Fixed

- ▶️ Previewing a track from an older page plays it instead of doing nothing.
- 🧵 Long queues no longer run out of open files, which on Linux caused failed saves and a crash ([issue #61](https://github.com/iamprivacy/Waves/issues/61)).
- 🔗 Tracks waiting in a long queue no longer fail with an HTTP 403 ([issue #61](https://github.com/iamprivacy/Waves/issues/61)).
- 🔊 Fixed an audio crash on Linux with PipeWire ([issue #61](https://github.com/iamprivacy/Waves/issues/61)).
- 🟩 The macOS Dock icon no longer switches to a cut-off version after launch.

## 🗂️ v0.2.3 (2026-11-09)

### 🔧 Changed

- 📥 When your download folder is separate from your library folder, Waves counts both as your library: a finished download shows as in your library right away, before you move it, and bulk downloads skip what you already have in either folder.

### 🐛 Fixed

- 📂 The Playlists page finishes loading when a folder holds 50 or more playlists, and lists every playlist and folder past the first 50 instead of stopping short ([issue #59](https://github.com/iamprivacy/Waves/issues/59)).
- 📈 The QUEUE button's speed chart keeps the speed of each stretch it has passed, so it draws the download's ups and downs instead of a flat line with only its tip moving.
- 🅴 Explicit versions picks one edition when the clean title is spelled differently, without an apostrophe ("Tryin" for "Tryin'") or with a starred word ("B\*tch"), so a discography no longer downloads both ([issue #60](https://github.com/iamprivacy/Waves/issues/60)).

## 🗂️ v0.2.2 (2026-11-04)

### 🔧 Changed

- 🔲 Cover corners are smoother: each curve eases into the straight edges with no point where they meet, and covers keep their square shape.

### 🐛 Fixed

- 🃏 A cover's PREVIEW and DOWNLOAD controls go back down once its download finishes instead of staying up for the rest of the session, and DOWNLOADED reads IN LIBRARY right away when downloads land in your library.
- 🎚️ The player bar's waveform draws green over gray for a track with no cover; it was all green.
- 🎯 A track already in your library lines up with its neighbors in an artist's Top Tracks; its button was narrower, so its quality, date and length sat out of line.
- ⏱️ The player bar's time left fits a track longer than ten minutes.
- 🆕 A Just in release's cover arrives with its rounded corners and green frame instead of switching from a square one.

## 🗂️ v0.2.1 (2026-11-03)

### ✨ Added

- ⚡ Tracks are tagged and moved to the library in the background while the next ones download, so downloads keep their speed; the button reads FINALIZING meanwhile. Speed & Pacing sets how many finish at once (3 by default, 0 turns it off).
- 🔊 Pick the audio output in Settings or from the player bar, including Bluetooth, AirPlay and Miracast speakers; the bar's output chip turns green while sound plays, and if the output disconnects, Waves goes back to the system default ([issue #57](https://github.com/iamprivacy/Waves/issues/57)).
- 🆕 New releases gather in a Just in section at the top of the Releases feed and stay until you open them or press MARK AS SEEN; Settings > Releases sets how long.
- 👥 The player bar shows as many of a track's artists as fit; the rest are a click away on a +N chip.

### 🔧 Changed

- 🎚️ The player bar's seek is the track's waveform, drawn from its loudness in the playing cover's colors, with the time played and left at its ends: click or drag it to seek.
- 🧩 Settings > Appearance has a Player bar choice: Full (the default) or Mini, which gives the track's name and artists more of the bar.
- 🖼️ Covers have rounded corners, and the playing track's cover glows in its own colors.
- 📝 Titles and credits on the Releases tab and Browse wrap instead of being cut off (titles up to three lines, credits up to two).
- 📅 Each Releases section lists its newest releases first.

### 🐛 Fixed

- 🗂️ A network share that dropped off is remounted right away instead of showing "Download folder isn't reachable".
- 👆 Links lower on a scrolled page show the pointing hand again.
- 🖥️ The Dock icon on macOS shows its whole green outline; it was cut off at the sides.

## 🗂️ v0.2.0 (2026-10-28)

Waves v0.2 is here, and with it come a lot of changes I have been quietly working on since v0.1 launched a few months ago. This is by far the largest update to Waves, which is why I am bumping the version number. As always, I did my best to test everything before release, but I still expect there to be bugs. The best way you can help me is by reporting them in the [issues](https://github.com/iamprivacy/Waves/issues) with as much detail as possible.

Financially, I'm struggling right now, and Waves has taken up all of my free time outside of working hours. If you enjoy using Waves, please make a donation (recurring donations help the most) using the Buy Me a Coffee button on the project page or the one at the foot of the app's Settings sidebar.

Thank you for all the love and support! I hope you enjoy using Waves v0.2 as much as I enjoyed developing it!

### ✨ Added

- 🔔 A new Releases tab lists new albums, EPs and singles from the artists you follow, grouped by date (Today, This week, This month, then each earlier month), with upcoming releases under their own filter. Releases another artist leads can be hidden (Featured releases, Settings, Releases), and then never download automatically.
- 🎨 Artists, on the Releases tab, shows the artists you follow three ways: Roster (cards), Shelves (each artist's releases in a row) or Ledger (a timeline of each one's releases), and Excluded lists the library artists left out so you can follow them.
- ➕ Follow an artist from their page or from the Releases tab. Your TIDAL favorites are followed automatically, and Waves changes your TIDAL favorites only if you ask it to.
- 📚 Import library follows the artists in your music library in one go, after you review the list; artists who share a name are matched by the albums and songs you have.
- 🔢 Follow artists with at least (Settings, Library, 5 tracks by default) keeps the import from following artists you only have a song or two by.
- 🔁 Follow your artists (Settings, Library, on by default) follows your library's artists as the scan finds them, when the match is exact.
- ⬇️ New releases from the artists you follow can download automatically on release day (off by default), and you pick which kinds: albums, EPs, singles or guest tracks (the songs they appear on in other artists' releases).
- 🔔 A desktop notification announces new releases from the artists you follow as Waves finds them (Notify me about new releases, Settings, Notifications).
- 📣 A new Notifications section in Settings, off until you flip its master switch: turning it on sends a test notification (so your system can ask for permission right away), and you pick what Waves announces: finished downloads (one notification when the queue finishes by default, or one per download, or never), failed downloads, new releases, and new Waves versions found by the update check.
- ⚡ New releases show up sooner: Waves checks first the artists named in TIDAL's new-releases feed and ListenBrainz's public list (Spot new releases faster, Settings, Releases).
- 🧭 Also check MusicBrainz (Settings, Releases, off by default) marks releases TIDAL does not carry on the Artists timeline.
- 🏷️ Genre from MusicBrainz (Settings, Tags & Artwork, off by default) writes every genre MusicBrainz lists for the release into the files a download creates, joined by the Genre separator setting ("; " by default); for a release with none or not listed yet, Artist genres for unlisted releases (on by default) uses the artist's, taken from Look up your artists on MusicBrainz when it already knows the artist. Files already in your library are never retagged.
- 🧭 Look up your artists on MusicBrainz (Settings, Library, off by default) keeps your library artists' genres and albums and helps tell same-name artists apart.
- 🔎 Every Releases page has a search box (Cmd+F, or Ctrl+F on Windows and Linux).
- 🎬 Music videos from the artists you follow show on the Releases tab (Music videos setting to hide them), and CHECK NOW checks every artist again at once.
- 🏷️ Covers on the Releases tab, on Browse and at the top of an album carry two small corner dots: one says the album is in your library, the other its quality (the best it offers up to your audio quality setting, or ATMOS); pointing at the cover opens them into words.
- 📄 The download queue can export the tracks that did not download as a CSV (REPORT on a row, MISSING REPORT for everything), and an open row can list only its missing tracks ([issue #54](https://github.com/iamprivacy/Waves/issues/54)).
- 📏 How many tracks an open queue row shows before it scrolls is a setting (Appearance, 12 by default).
- ☕ A Buy Me a Coffee button sits at the foot of the Settings sidebar, above the credit.
- ⬇️ The QUEUE button in the header now shows how your downloads are going: it becomes a little speed chart with the percent done and the download speed, the count rolls as items arrive and finish, and the count flashes red and shakes when one fails.
- ✨ When a download lands, the QUEUE button's count bumps and throws off a ring of sparks; when the last one lands, the count shatters into pieces that fall back together as a check.
- 💧 While a download finishes its last steps, the chart in the QUEUE button settles into one level and fills to the brim as each step lands, then shows DONE.

### 🔧 Changed

- 📅 Release dates show month, day and year in full (09-04-2026) everywhere.
- 📚 A first library scan reads one album from every artist before the rest, so Import library finds your artists much sooner.
- 🏷️ The library index now keeps each file's tags, so the first scan after updating reads every file once more in the background.
- 🧭 Settings is a sidebar of sections in three groups (Music, Files, App) with one section shown at a time, and it reopens on the section you last used; Up and Down step through the sections once the sidebar is clicked.
- 🧩 The Advanced section is gone and its settings moved: motion and hover effects to Appearance, download speed and pauses to Speed & Pacing (joined by Concurrent track downloads and the download delay from Downloads), tag options to Tags & Artwork, downsampling and the FLAC signatures check to FFmpeg & FLAC, and the two resets to the end of Diagnostics.
- 🎛️ Every choice shows its options side by side instead of in a drop-down, the download delay and the pause between batches each sit on one row, and switches sit in even rows with shorter names (Clean Album Artist is now "Primary album artist in tags", under Tags & Artwork).
- 🏷️ Three sections have new names: File organization is now Files & Naming, Metadata & artwork is now Tags & Artwork, and Processing (FFmpeg) is now FFmpeg & FLAC. "Show every edition on artist pages" is now "All editions on artist pages", beside "Most-complete edition only" in Discography & Editions, and in Library "Bulk downloads skip what you have" is now "Skip what you already have" and "Confirm uncertain matches with MusicBrainz" is now "Ask MusicBrainz when unsure".
- 📜 Every page has a new scrollbar, and dragging it on the Releases feed shows the month you are at.
- 🖼️ A cover that is still loading shows a grid of dots, and one that could not load shows a red x.
- 📦 Waves now uses newer versions of requests (2.34.2), urllib3 (2.8.0), mutagen (1.48.1) and certifi (2026.7.22).
- 🔔 The new releases count on the Releases tab now glows in and counts up as releases arrive, then counts back down and shrinks away when you open Releases, instead of popping in and out.

### 🐛 Fixed

- 📶 A track whose connection dropped partway through is fetched again before it counts as failed, and a track that does fail no longer shows FINISHING first.
- 🐧 On Linux, the controls on a Browse card fit again: DOWNLOADED no longer touches the edge of the cover, and a console card shows PREVIEW instead of just its icon.
- 🖐️ A fast trackpad swipe no longer throws a page back to where it began on macOS.
- 📜 An open queue row now scrolls through every track of a long playlist instead of hiding the rest past 500 tracks, with a slim scrollbar beside the rows ([issue #54](https://github.com/iamprivacy/Waves/issues/54)).
- 🎬 Waves finds an FFmpeg installed with Homebrew, MacPorts or Linuxbrew when opened from the Finder, the Dock or a desktop launcher, and passes over a broken one left behind instead of downloading with it or showing it as installed.
- 🧭 Ask MusicBrainz when unsure (Settings, Library) now reaches MusicBrainz on a Mac without Homebrew's OpenSSL; before, every request failed quietly there.
- 🔗 A TIDAL share link that ends in /u, a slash or a query opens again instead of reading "Could not open that link".
- 💾 After macOS ejects a network share, Waves mounts it back by itself again when the share's name has a space or when the folder you use was mounted from inside a share.
- 🛑 A mix queued after you stopped another download no longer fails straight away.
- 📁 A playlist, mix, album or song whose name holds a template token such as {artist_name} now stays in one folder instead of being split per artist.
- 📂 A download folder typed with .. in it now saves into that folder, and a file briefly locked on Windows after conversion no longer fails the track.
- 🎤 When LRCLIB has only plain lyrics for a song, Waves now uses TIDAL's timed lyrics if it has them, so you get a .lrc file instead of a .txt.
- ⚙️ A switch set to "false" by editing the settings file by hand now loads as off instead of turning itself back on.
- 🗂️ A bulk download no longer replaces files you already have: a copy Waves finds in the folder is checked for its quality, and one that does need an upgrade keeps the tags you added (Genre, Comment, Mood and the like) ([issue #55](https://github.com/iamprivacy/Waves/issues/55)).
- 🏷️ If the ownership file in the Waves settings folder is removed or replaced while the app is open, Browse cards still show which albums and playlists you already have.
- 📏 A downloading row's progress bar in the queue now resizes while you drag the queue edge instead of after you let go.

## 🗂️ v0.1.35 (2026-10-12)

### ✨ Added

- 🎼 Advanced settings has a FLAC signatures check: Scan reads every FLAC header in your Waves library or in a custom location chosen with Browse (switch on Deep check to also decode the audio and find damage) and saves a CSV report of all files (View reports opens them at any time), and Fix writes the missing audio signature into the files that have none (34 header bytes each, after decoding and checking the audio), so they pass `flac -t` and strict players again. The audio is never changed, and a file that already carries a signature is never rewritten. Scans read several files at once, which makes them much faster on a network share, and a later scan reads only the files that changed since an earlier one (switch on Recheck all to read every file again). Long runs show a progress bar with the time left, and a fix that stops part way (the app closed or crashed) resumes where it left off. After updating, a one-time notice on Browse explains which files are affected and opens the check.
- 🐧 The Linux AppImage now carries AppStream metadata, so software centers and the AppImage catalog show real screenshots and a description of the signed-in app instead of the first-run sign-in screen.

### 🔧 Changed

- 🪟 Pop-up buttons are sized to their labels like every other button in the app, instead of stretching across the dialog.

### 🐛 Fixed

- 🎼 Every extracted FLAC file is now checked against its audio MD5 signature after download; a file that arrived without one gets it computed and written, so `flac -t` and strict players (Music Assistant and others) no longer report it as corrupt.
- 🎚️ Downsampling works again with the FFmpeg builds Waves installs: they have no soxr resampler, and every downsample failed the track with "Error reinitializing filters"; FFmpeg's built-in resampler now takes over when soxr is missing.
- ⏭️ With Skip existing turned off, every track downloads again, including songs Waves already downloaded into another folder, so a playlist saved to a new folder gets all of its songs ([issue #53](https://github.com/iamprivacy/Waves/issues/53)).

## 🗂️ v0.1.34 (2026-10-07)

### ✨ Added

- 🅴 Explicit songs now wear an E beside their title in every track list, album and playlist expands included, so an explicit version and its clean twin are easy to tell apart ([issue #51](https://github.com/iamprivacy/Waves/issues/51)).

### 🐛 Fixed

- 🎚️ The HIGH quality badge now wears a cyan rim like the HI-RES and LOSSLESS badges wear theirs, instead of a faint gray one that only lit up under the pointer.
- 🐧 The Linux app starts on desktops that lack Qt's X11 helper libraries, such as a fresh Ubuntu 22.04; it no longer quits with "could not load the Qt platform plugin xcb".

## 🗂️ v0.1.33 (2026-10-02)

### ✨ Added

- 🎧 A release that TIDAL offers in both Dolby Atmos and stereo now lists ATMOS in its quality menu beside the stereo qualities, so you can pick either one per album or song. With Download Dolby Atmos on, its badge shows ATMOS.

### 🔧 Changed

- 🔊 The Write ReplayGain tags setting now explains that players which honor the tags play loud tracks quieter ([issue #48](https://github.com/iamprivacy/Waves/issues/48)).
- ⚡ Artist pages and Search results appear complete as soon as they open, with no fade-in pause.
- 🎤 An artist you open for the first time loads faster.
- 🖱️ Resting the pointer on an artist's name prepares that artist's page, as resting on an artist card already did.

### 🐛 Fixed

- 💤 Using Waves after the computer slept no longer crashes the app on macOS ([issue #47](https://github.com/iamprivacy/Waves/issues/47)).
- 🔊 A song or album you download in Dolby Atmos now reads ATMOS in the download queue from the moment it is queued, and the quality menu no longer marks it as Low, AAC 96 ([issue #45](https://github.com/iamprivacy/Waves/issues/45)).
- 🎚️ An album, playlist or mix button now judges your copies by the quality chosen on that album, playlist or mix, the same way its download does, so it no longer offers a download that fetches nothing or reads DOWNLOADED when the download would fetch everything again.
- 🎧 Turning Download Dolby Atmos on or off now updates the download buttons right away, not only the quality badges.
- 🧾 Clicking a stereo-only album again after toggling Download Dolby Atmos no longer adds a second identical row to the queue.
- 🐢 Scrolling no longer stutters while a page is still filling in, on high refresh-rate displays too.
- 📜 Browse listings keep loading as you scroll, and no longer show the same cards twice or freeze the window when more rows arrive.
- 🧭 Opening or going Back to a Browse page no longer freezes or blanks the window while it builds.
- 🎤 Long artist pages open without freezing and fill in from the top down.
- 🔎 Search results no longer shift as artist cards fill in, and changing the sort no longer makes the page jump.
- 🏠 Browse no longer rebuilds its home page when a refresh arrives.

## 🗂️ v0.1.32 (2026-09-28)

### ✨ Added

- 🔐 The release page now prints every download's expected SHA-256 next to it, together with the release public key and copyable verification steps; the README has a Verify a download section with the same steps for macOS, Linux and Windows.

### 🐛 Fixed

- 📋 My Tidal > Playlists lists each playlist once, and playlists that were missing from the list are back ([issue #46](https://github.com/iamprivacy/Waves/issues/46)).
- 🐧 The x64 Linux zip and AppImage start on Ubuntu 22.04, Debian 12 and other distributions older than Ubuntu 24.04, where they quit at launch with a GLIBC error.

## 🗂️ v0.1.31 (2026-09-24)

### ✨ Added

- ⬇️ My Tidal > Tracks has a DOWNLOAD ALL button that queues every favorite track after confirming the count ([issue #43](https://github.com/iamprivacy/Waves/issues/43)).
- ⬇️ My Tidal > Albums, Artists, Playlists, Mixes and Videos now have the same DOWNLOAD ALL button, each after confirming the count: Albums queues every favorite album, Artists every favorite artist's full discography, Playlists every playlist (folders included), Mixes every mix and Videos every favorite video.

### 🔧 Changed

- 📚 My Tidal pages open faster: a page arrives knowing which rows are already in your library.
- 📀 Expanding an album or playlist is faster too: its song rows arrive knowing which ones you already have.
- 🔄 A My Tidal page that quietly refreshes keeps the rows it already shows, instead of rebuilding every one; an open album stays open and a selection stays selected.
- ⏱️ A My Tidal page left open for a long time now quietly picks up favorites you added elsewhere, the way Browse already did.
- 🗑️ A page left open for a while now notices when you delete a downloaded file outside Waves, instead of showing DOWNLOADED until you navigate.
- 🎤 A playlist, mix, album or artist page left open for a long time now quietly picks up changes, such as a new release or a rebuilt editorial playlist.
- 🔖 M4A files now store the ISRC where tag editors and library managers look for it, and FLAC and MP3 files carry the explicit flag the way M4A files already did.
- 📝 The download delay setting now says plainly that it paces a long run.
- ⏸️ On macOS, with the window hidden or minimized and nothing downloading, Waves checks a network download folder every ten minutes instead of every minute.

### 🐛 Fixed

- 🔎 Pressing Enter while a pasted search is still animating in now searches the pasted text, not the animation ([issue #41](https://github.com/iamprivacy/Waves/issues/41)).
- 🔙 Going back to a library artist page that failed to load no longer stops the Back and Forward history from recording later pages.
- ⚙️ A settings section you once opened or closed by hand now still opens when an update notice or folder warning links to it.
- 🖱️ The quality menu rows and the Browse tiles no longer bounce past their resting size when hovered.
- 📂 The missing-folder, folder-unreachable and FFmpeg-missing prompts now appear above the download queue when it is open.
- 🔄 An update check that could not reach the server now says "Could not check" instead of "Up to date", for both Waves and FFmpeg.
- 🔁 After signing out, the next account's Browse shelves load more again and its My Tidal sort choices start fresh.
- 📥 An album or playlist downloaded earlier in the same session now opens the REDOWNLOAD prompt without a restart.
- 💿 An expanded album whose track list is still loading no longer flashes DOWNLOAD over a copy you already have.
- 🔙 Going back to the My Tidal category you were already on now refreshes it quietly, like every other visit.
- 🧰 Turning the diagnostics toggles on or off no longer marks Settings as having unsaved changes.
- 🃏 In the Console Browse layout, cards now show DONE for albums, playlists and mixes downloaded in an earlier session, and clicking one opens the redownload prompt.
- 🎞️ Track rows in an expanded album no longer flash the download arrow before Waves has checked what you already downloaded.
- 🔗 With "symlink to track" on, a playlist folder file that belongs to a different track is now left alone instead of being replaced by a link or moved.
- 🎛️ Downloading a mix while hovering over another mix card no longer risks queuing the wrong mix's tracks.
- 🃏 A Browse card built a moment after the page loaded no longer shows DOWNLOAD over an album you already downloaded.
- 🔁 A RETRY that waited for FFmpeg now keeps the quality its row was queued at, even if the setting changed meanwhile.
- 🎚️ Saving a new audio quality while a download is fetching a track no longer changes that track's quality.
- 🏷️ A library match confirmed through MusicBrainz now shows the same badge on every card of a page, not only the ones already on screen.
- 🔒 Log lines and diagnostics exports no longer include a network share's folder name, a scanner failure's file path, or a stream address.
- 🙈 The "also hide titles and searches" export switch now hides a title that contains « or » and very long titles in full.
- 🫧 A paused preview's cover no longer keeps animating on hidden tabs or in a minimized window.
- 🖼️ A release shown in two places in Browse keeps updating its download status after one of the two cards goes away.
- 🎬 A hover video that fails while its full-quality version is ready now keeps playing instead of pausing.
- 📋 The download queue opens faster when Completed is collapsed with many finished items.
- 🔍 Switching the search result filter to Albums or Tracks is quicker.
- 🎬 Picking a video quality in the player no longer stalls playback for a moment.
- 🧭 A Browse page is no longer shown before it has finished building.
- 🚀 The update notice and the FFmpeg setup card now fade in with the interface instead of appearing over the launch animation.
- 🧱 The tools the packaged app is built with were updated, to address a rare crash shortly after launch.
- 🏷️ IN LIBRARY badges no longer fade in all over again every time you move between My Tidal categories or tabs.
- 🏷️ Opening a My Tidal category while the library is still being read no longer draws the page bare and then lights every IN LIBRARY badge a moment later.
- 🔗 Turning "symlink to track" off no longer makes albums downloaded while it was on read as not downloaded when your download or library folder is reached through a link.
- 🎚️ A Best of Both download for an album given its own quality choice is now planned at that choice, not at the Settings quality, and the choice follows the download when it is queued under another edition.
- 🔐 Signing out while My Tidal is still reading your playlists or favorites no longer lets the next account see the previous account's playlists, folders or favorites.
- 🔁 RETRY after switching accounts now fetches the item again under the account that is signed in, instead of downloading through the previous one.
- 📂 The Videos fold and the SHOW ALL state of every artist-page section are remembered across launches like the other sections.
- 🧹 Reset application also removes the saved recent searches.
- ⚙️ A settings file with an empty value or a quality this version does not know now resets just that one setting, instead of setting the whole file aside or stopping Waves from starting.
- 🪟 An album or playlist whose tracks could not be loaded now says so in the panel and tries again when you collapse and expand it, instead of showing an empty list.
- 🛑 Pressing STOP while a download is still waiting for its playlist folders or its details now cancels it, instead of starting it after the press.
- 🚫 A download that could not fetch its item because of a rate limit or a connection drop now says "try again" instead of claiming the item is gone.
- 🏠 A first Home load or a scroll that fails now says so instead of reading as an empty library, and RETRY ALL says how many rows it could not restart.
- 🔎 A library rescan that fails now says so in Settings instead of returning to "Rescan" silently.
- ⏳ A throttled cover-art or track server can no longer hold a download for hours: it is retried after a short wait, and STOP works.
- 🔗 With "symlink to track" on, a system or share that refuses links now keeps a real copy in the playlist folder instead of leaving it empty with an empty playlist file.
- 🪟 On Windows, a deep folder with non-Latin characters no longer shrinks the temporary file name so far that two tracks could share it.
- 🍎 On macOS, tracks in a library or download folder whose name carries an accent are recognized as yours whichever way the volume spells the name.
- 🏷️ A downloaded file that cannot be tagged is no longer filed in your library untagged and counted as done; the row fails so you can retry it.
- 🔒 On macOS and Linux, the folder holding your settings, sign-in, caches and logs is now open to your account only, as the Privacy section always said.
- 🖼️ A track whose separate cover.jpg fetch fails now still lands, without the cover file, instead of failing the whole track.
- 🎤 Lyrics are written into the audio file only when "Embed lyrics" is on; "Save lyrics next to the track" alone now writes just the sidecar.
- 🧯 A settings or sign-in file that cannot be opened no longer stops Waves from launching, and a damaged one is now kept as a backup (without replacing an older backup) before defaults are used.
- 🌐 With "symlink to track" on, a library or download folder on a share that stopped answering no longer makes every ownership check wait on it at the same time.
- 🗑️ On Windows, albums sitting in the NTFS recycle bin inside your library folder no longer count as owned.
- 🐧 On Linux desktops without a system file picker, Browse in Settings opens a folder picker again.
- 🕵️ A Windows profile name with a space in it is now fully hidden in diagnostics, not just its first word.
- 🌙 A minimized Waves no longer checks TIDAL for fresher pages every five minutes.
- 📜 An album playlist no longer lists the same song twice when the folder holds a stereo copy beside its Atmos copy, or an old file beside its upgrade.
- 🎚️ A track borrowed from another edition in a best of both download no longer carries that edition's album loudness value.
- 🏷️ A file that arrives with an empty tag block is tagged instead of failing, and a track with no album artist no longer gets an empty artist field written.
- 💿 A track whose disc count is unknown is no longer tagged as disc 2 of 1.
- 🎬 A finished music video that the tagger cannot open is kept instead of being reported as failed.
- 🌐 A network share's server and share name no longer appear in the diagnostics log on Windows (UNC paths) or Linux (gvfs mounts).
- 🔞 When an album's files or folder name say whether it is clean or explicit, the library check and the IN LIBRARY badge no longer count a clean copy as the explicit release, or the reverse, so the other edition is still downloaded.
- 💿 A two-disc album kept in CD1 and CD2 folders, or kept flat and tagged per disc, now reads as complete instead of partial (such as "20 of 40").
- 🎭 A compilation with no album-artist tag can no longer stand in for an artist's album of the same name.
- 📀 One disc of a multi-disc set no longer reads as the whole album when TIDAL gives no track count, and disc folders from two different editions are no longer added up into one album.
- 📂 On macOS, revealing an album folder now selects it in Finder instead of opening it, so a folder named like an app is never launched.
- 🎛️ A best of both download whose borrowed tracks TIDAL refuses now fetches the album's own copies instead of finishing short and blaming TIDAL.
- 🎵 A radio edit that shares a code with the album version can no longer land under the album version's title, or be silently skipped, in a best of both download.
- 📋 Expanding a queued album that TIDAL listed short now shows every track, including the ones that failed, and a borrowed track predicts the tier it will really land at.
- 🔞 "Most-complete edition only" no longer swaps a clean album for a fuller explicit one, or the reverse, in a discography or on the artist page.
- 🎤 Two different guest tracks with the same title are no longer merged into one in a discography download.
- 🔊 An album offered only in Dolby Atmos that you download from now on no longer reads DOWNLOAD afterward when Atmos is off and the quality is Lossless or Max.
- 💽 A track already on disk that Waves has no record of (after a reset, or written by another computer) is recorded when a download finds it, so its button settles instead of reading DOWNLOAD forever.
- 🔢 A complete album with music videos no longer shows as partly in your library.
- ⚙️ A settings file that cannot be written no longer stops Waves from starting during its one-time video setting migration.
- 🗂️ Signing out or resetting while a page snapshot was being saved no longer leaves the old account's pages on disk.
- 🪟 On Windows, a preferences write that collides with an antivirus scan is retried instead of dropped.
- 🧵 A network folder that stops answering no longer piles up one stuck check after another for as long as it is down.
- 🔗 Editorial page links from TIDAL are fetched only when they point inside TIDAL's own API.
- 🧹 The artist credits kept for shown rows are cleared at sign-out, a queue row that is cleared frees its progress state, and decorative animations stop while the window is hidden.
- 🪟 On Windows, clicking Restart hours after an update was installed now applies the update instead of just closing Waves.
- 🪟 On Windows, an update that could not be applied because the install folder was in use now says so instead of asking for a restart again and again.
- 🍺 A Homebrew-managed update shows Downloading, Installing and Finishing instead of Homebrew's own output.
- 🛑 Update and FFmpeg install failures show a plain reason instead of raw error text, without folder paths or other machine details.
- 🪟 On Windows, updating or removing the managed FFmpeg works while a download or preview is still using it.
- 💾 An update copy that runs out of disk space no longer leaves a partial copy next to the app.
- 🔏 A release without a signed checksum manifest is refused before the download starts, and a pre-release build is offered its final release.
- 📜 My Tidal tabs now open at the very top instead of a few pixels down, so the first row no longer sits tight under the tab bar.

## 🗂️ v0.1.30 (2026-09-15)

### 🐛 Fixed

- 🎚️ A track you already hold at the best quality TIDAL offers for it no longer keeps offering DOWNLOAD TRACK under a Max setting, where a click fetched nothing: the button now judges the copy the way the download does, so a mixed-quality playlist reads as downloaded once it is ([issue #40](https://github.com/iamprivacy/Waves/issues/40)).

## 🗂️ v0.1.29 (2026-09-13)

### ✨ Added

- 🆕 Albums and tracks released in the last two weeks carry a small NEW mark, which stops pulsing once you have them, including on each track of an album page.

### 🔧 Changed

- 📁 Waves only counts copies you already have in your download or library folder.

### 🐛 Fixed

- 📚 A copy you already have reads DOWNLOADED or IN LIBRARY, and its button names the folder it is in ([issue #38](https://github.com/iamprivacy/Waves/issues/38)).
- 🔍 Pasted searches find results again, and an empty or failed search says so ([issue #39](https://github.com/iamprivacy/Waves/issues/39)).
- 📅 Album pages show the full release date at the top, not just the year.
- 🖼️ Cover art you have already seen appears at once instead of loading again.
- ❌ A queued discography or playlist reads QUEUED until it starts, and its ✕ cancels the whole batch.
- 🔔 Queue section headings bounce the count that went up, not the one that fell.
- 🧾 A single in the download queue no longer offers to expand.
- 🖱️ Moving the pointer down the queue no longer makes cards twitch.
- 📅 Reissues and anniversary editions show and sort by their own release date.
- 🌊 The launch wave animation stays smooth while the library is checked.

## 🗂️ v0.1.28 (2026-09-07)

### ✨ Added

- 🎼 A new Settings switch, "Show every edition on artist pages", lists every edition again when "Most-complete edition only" is on and the page would otherwise hide some.

### 🔧 Changed

- 🎼 With "Most-complete edition only" on, an artist page no longer lists an edition whose songs are all inside a fuller edition of the same album, so the page shows what a discography download would actually fetch.

- ⚡ Album covers you have already loaded are kept, so a page you come back to draws its artwork straight away instead of fetching it again.

- ⚡ Resting the pointer on an artist card starts loading that artist, so the page is usually ready by the time you click it.

- ⚡ A search Waves can already answer from what it is holding paints at once and corrects itself when the full results arrive, instead of showing nothing until they do.

### 🐛 Fixed

- 📚 A large music library kept on a network share is read correctly on macOS. Some shares hand back only part of the folder list, which left albums you already had looking missing, so they could be downloaded a second time. Waves now spots a short listing, finds the missing folders by name, and reads the share again over a fresh connection.

- 🎬 The video results grid no longer leaves a gap in its last row.

- ⚙️ If your settings file is ever damaged (a power cut or a crash mid-save), Waves keeps a copy of it beside the original and starts on the defaults, instead of quietly saving the defaults over your only copy.

- 📚 On a share that treats two spellings of a name as two folders, both artists stay in your library instead of one being dropped as a duplicate.

- 📚 An album downloaded by a version before 0.1.17 into a folder with a replaced character is recognized as already yours again, so it is not fetched a second time.

- 🎛️ The two controls on a browse console card no longer draw through each other.

## 🗂️ v0.1.27 (2026-09-02)

### ✨ Added

- 🎚️ Download one album or song in a different quality without touching Settings: click its quality badge and pick a tier from the menu. The badge keeps showing your choice, and downloads of that item keep asking for it, until you pick another tier or close Waves; a choice made on an album applies to every song in it ([issue #36](https://github.com/iamprivacy/Waves/issues/36)).

- 📚 The quality menu marks the tier you already have on disk, so a song or album is not downloaded again in a quality you are holding ([issue #36](https://github.com/iamprivacy/Waves/issues/36)).

- ✖️ The download queue has its own close button, so you no longer have to click the page behind it to put the panel away.

### 🔧 Changed

- ↩️ Collapsing an expanded album or playlist row folds it shut as the page scrolls back to where it was before you opened it, instead of snapping shut and leaving you further down the page.

### 🐛 Fixed

- ⬇️ The small download button on a song row is dark green again, like every other button, instead of a white tile.

## 🗂️ v0.1.26 (2026-09-01)

### 🔧 Changed

- 🏷️ Waves' internal code now carries its own name instead of the name of the project it began as a fork of; nothing changes in how the app looks or works, and the credits to that project remain.
- 🐢 The two rate-limit settings in Advanced now do what they say: Waves pauses for the set number of seconds after every N songs, so a long playlist does not ask TIDAL for too much at once. They are now called "Pause every N songs" and "Length of that pause (s)", and setting either to 0 turns the pause off ([issue #35](https://github.com/iamprivacy/Waves/issues/35)).
- ⏱️ A pause length over 30 seconds goes back to its standard value on this update; everything else is left exactly as you set it. Check both settings after updating: a "3" that used to mean three albums now means a pause every three songs.
- 🔒 On macOS and Linux, the files Waves keeps for itself (your settings, your sign-in and its caches) are now created readable by your account only, rather than by anyone else with an account on the same machine. Existing files take the new permissions the next time Waves saves them.
- 🆔 Downloaded songs now carry the TIDAL id of every artist they are credited to; players and library tools skip fields they do not know, so nothing looks or sounds different. It can only describe songs downloaded from this version onward.
- 📦 The app is a smaller download and takes up less space once installed.
- 🖼️ Downloading an album fetches its cover art once instead of once per track, so albums finish a little faster.
- ⚡ Scanning a large library keeps the app responsive while the scan runs.
- 🧠 Long download sessions use less memory.
- 🚀 Launch is a little quicker.
- 🔎 Search results appear sooner.

### 🐛 Fixed

- 🔎 Search now keeps up to 60 matching artists instead of 12, so a lesser-known artist who shares a name with a famous one can actually be found by expanding the ARTISTS row.
- 🎛️ The Artists/Albums/Tracks filter above search results no longer carries over to the next search: every search starts back on All, so a filter picked earlier can no longer hide the artist you just searched for.
- 👻 Opening Search no longer shows a lone "SHOW LESS" on an empty page, before any search has been run.
- 🌊 The wave animation on the launch screen plays noticeably smoother while the app loads.
- 🎤 An artist's page no longer lists a top song that belongs to a different artist with the same name, and holding the pointer on an artist to preview no longer plays one.
- 💿 Downloading a discography no longer saves albums by a different artist with the same name: a release TIDAL wrongly files under the chosen artist is skipped and counted in the log.
- 🔢 A song from an album TIDAL will not describe in full is no longer tagged "track 7 of 1": the total is left out when it is not known, so players and library tools stop reading the album as complete at one song.
- 📄 With "Create .m3u8 playlist" on, re-downloading an album you already have no longer replaces a playlist file the folder already held: Waves now writes a playlist only in folders it actually saved a song into, so a playlist you made yourself (or one from before you used Waves) is left alone.
- 🏷️ Songs saved as .m4a no longer carry blank extra fields (lyrics, UPC, initial key, release type) that tag editors showed as empty rows; the same song saved as FLAC never had them.
- 💨 Expanding an album in search results no longer pauses for a moment the first time, on the way to showing its songs.
- 🕵️ An exported diagnostics report with "also hide titles and searches" checked no longer shows the names of songs, albums and folders in its move, skip and error lines; they are hidden like every other title.
- 📋 Pasting the wrong thing into the sign-in box (say, a stray clipboard entry) is now refused with a hint instead of being written into the app's log.
- 🎤 An artist page that fails to load no longer leaves that artist unclickable until the next sign-in, and no longer leaves the loading spinner turning; the same slip could freeze a search or a pasted link on its "Searching" message.
- 🚪 Signing out now discards any search still in flight, so its results can no longer flash up over "Signed out" or be shown to the next account that signs in.
- 👥 Running two copies of Waves at once can no longer scramble the remembered window layout and interface state, and can no longer trip up an FFmpeg install the other copy is doing at the same time.
- 📅 A song saved by an older version into an album folder named "[None]" (an album TIDAL lists no release year for) no longer blocks downloading it again: fetching the album again now saves it under the corrected folder name, though the old "[None]" copy stays for you to remove.
- 🔢 The artist badge in Library no longer reports a track count higher than any copy on disk when two differently structured editions of the same album are both present.
- 💿 A song TIDAL served at a lower quality than it advertises no longer reads as fully downloaded for good: it counts as one to fetch again, so raising the quality setting or re-running the album picks it up. If TIDAL keeps handing back the same lower quality, Waves stops asking after two tries and keeps what it has, so an album cannot re-download itself every time you open it; Redownload asks again.
- 🔂 A playlist that lists the same song twice now saves it once, instead of leaving a second identical copy numbered "\_01" beside it that nothing would ever clean up or notice again, and the second listing is reported as skipped rather than as a failed song, which could finish a whole playlist in red over a song sitting correctly on disk.
- 🎬 A mix no longer downloads its music videos when music videos are switched off; every other kind of list already left them alone.
- 📃 An empty playlist, or one holding only videos, now finishes quietly instead of reporting "Failed: no tracks were downloaded" over a list that had nothing in it.
- 🔤 On drives that store accented names their own way (many external Mac disks and network shares), a playlist file again lists its songs in the playlist's order rather than the order they happened to finish in.
- 🪟 On Windows, saving to a mapped network drive with "link to the track" turned on no longer fails the whole playlist at its last step with every song already saved.
- 🛟 A song that has already landed in your library is no longer sometimes reported as failed anyway, which also cost it its lyrics and cover.
- 📝 A settings file that has been corrupted into something Waves cannot read is moved aside and replaced, as intended, instead of stopping the app from starting at all.
- 🔑 Pasting your sign-in link back no longer leaves the spinner turning over an app that still says signed out; that could happen even though the sign-in had gone through, and restarting picked it up.
- 🧹 A factory reset now removes everything the updater and the FFmpeg installer leave behind, including the note of a downloaded update waiting to be applied, which recorded the folder Waves is installed in; before, any one of those leftovers kept the whole folder, and the folders it named, on disk.
- 🈶 A very long song title in Chinese, Japanese, Korean or similar is now shortened by only as much as the path really needs, instead of losing half its name.
- 📁 On Windows, a song saved into a very deeply nested folder no longer fails every attempt.
- ⚙️ A section closing in Settings no longer blanks its contents before the section itself has finished closing.
- 🔁 On Windows, an update you installed but have not restarted into yet is picked up again the next time you open Waves, so leaving the app open all day (or shutting the PC down instead of restarting) no longer leaves you quietly on the old version.
- 🪟 Having two copies of Waves open at once can no longer spoil an update: one of them installs it and the other is told to restart, instead of both writing over the same half-finished files.
- 🔤 On Windows, an update now applies whatever the folder it lives under is called: letters outside the English alphabet, an "&", a percent sign; before, Waves said it had updated and then quietly stayed on the old version, every time.
- ⚡ On Windows, an update now finishes in an instant when you quit Waves, instead of copying the new version into place while the PC is shutting down, which could leave the app broken until you repaired the folder by hand.
- 📁 Installing an update no longer deletes files you kept in the Waves folder: anything in there that Waves did not put there is moved back after the update, and if something cannot be moved back the old folder is kept instead of deleted. When that happens Waves now names the folder it kept, so you can delete it yourself once you no longer need it, instead of it sitting there unmentioned, and later updates leave that folder alone rather than clearing it to make room for their own backup.
- 📃 A long playlist no longer fails over a song TIDAL has taken down: one song it no longer carries used to fail the whole playlist, every time you tried, so a 200 or 500 song playlist could never finish ([issue #35](https://github.com/iamprivacy/Waves/issues/35)).
- ⚠️ A failed album, playlist or mix now says how many songs failed, and out of how many, instead of only "Failed", so you can tell a download that saved almost everything from one that saved nothing ([issue #35](https://github.com/iamprivacy/Waves/issues/35)).
- 🔁 A busy download no longer gives up on a song the first time TIDAL asks it to slow down: Waves waits and tries again, which is what long playlists kept running into ([issue #35](https://github.com/iamprivacy/Waves/issues/35)).
- 🧯 One song that goes wrong mid-download no longer stops the rest of the playlist: the other songs finish, the playlist file is still written, and the queue reports how many were missed ([issue #35](https://github.com/iamprivacy/Waves/issues/35)).
- 🏷️ A playlist song whose album details are missing now downloads and is tagged with what is known, instead of failing.
- 🗂️ An album TIDAL lists no release year for now lands in a folder named after the album alone, instead of one beginning with "[None]".
- 📻 A download that stops answering can no longer hold the queue up forever waiting on it.
- 🛑 Pressing STOP while Waves is checking that your download folder is reachable now sticks: the row could go back to Downloading and the button re-light, until the whole list had been read.
- ♻️ A REDOWNLOAD you canceled or cleared before it started no longer forces the next download of that item: a later click on it, from a discography or a folder, could re-download and overwrite songs you already had without asking.
- 🔁 RETRY ALL no longer loses the rows behind one that cannot be restarted: the others retry, and the one that could not keeps its place with its RETRY button.
- 🎨 An artist download whose albums are waiting for a folder that went away now keeps its progress: the artist button went back to plain DOWNLOAD and never reported the albums that downloaded when the folder came back.
- 🎯 An artist or folder download that finishes with every album saved no longer ends on FAILED because one of them failed on an earlier attempt in the same run.
- 💿 Stopping a discography download no longer makes the next Download album on one of its albums skip the check for a more complete edition ("best of both").
- 🔀 Returning to the Search tab now brings back the whole artist page you left: it could come back as one artist's name and photo over another artist's albums and songs, with the download button aimed at the wrong one.
- 📋 Opening a queued or failed album, playlist or mix to see its songs now works after a new search, instead of showing an empty list.
- 🎧 Saving an audio quality change while a Dolby Atmos song is being fetched no longer lands on that song: it could be downloaded at the wrong quality, or fail to download at all, with nothing to connect it to the setting you had just saved.
- 🔊 A Dolby Atmos song you already have is never replaced by a stereo download of it, or the other way round: TIDAL hands both out under the same file name, so with "Skip existing" turned off, on a REDOWNLOAD, or after a quality change, the new one could land on top of the one you kept. Each is now saved beside the other, and an Atmos file you added yourself is protected the same way.
- 💬 The message shown when something you download is already in your music library now says what will actually happen under your "Skip existing" setting, instead of always promising that your existing files are never touched.
- 🧷 Having two copies of Waves open no longer risks your settings or your sign-in: they could write over each other's saved file, which reset everything to factory defaults or signed you out on the next launch.
- 🚀 Opening Waves twice on the first run after an update no longer stops the second one from starting.
- 🎬 Double-clicking INSTALL FFMPEG now installs it once, instead of downloading it twice at the same time and then saying "Install failed" over an install that worked.
- 🔢 The download queue header says "1 item" rather than "1 items".
- 🎚️ An album already at the best quality its release offers no longer keeps showing DOWNLOAD after you raise the audio quality setting, where clicking it finished at once and changed nothing.
- 📁 A discography no longer ends on FAILED when your download folder went to sleep between albums: the albums that waited for it are counted when they arrive, not the moment they are held.
- 📂 Choosing a new download location while albums are waiting for the old one no longer leaves that artist's button turning for the rest of the session, with an empty queue and no STOP to end it.
- 🧹 Clearing the queue no longer leaves an album downloading with no row to show it and no STOP on screen: a download that had only just started is now stopped along with its row.
- 🛑 STOP, CANCEL and clearing the queue now all end downloads that were waiting for your download folder to come back, instead of them starting again by themselves minutes later once it did, with no row on screen to stop them a second time.
- 🎛️ Turning "best of both" off now applies to an album whose earlier merged download you cleared, stopped, or left waiting for a folder you then changed: clicking it again saves the edition you chose, instead of quietly combining two.
- 🎨 Clearing the queue no longer counts an album that had just begun downloading as failed, which could leave the artist or folder it belonged to reporting a failure that never happened.

## 🗂️ v0.1.25 (2026-08-24)

### 🐛 Fixed

- 💾 Albums whose best available quality is below your audio quality setting no longer download again on every run: Waves now recognizes that the copy you have is the best TIDAL offers and skips it ([issue #31](https://github.com/iamprivacy/Waves/issues/31)).
- 🔁 REDOWNLOAD now applies to the download it forces and to its retries; once that download finishes, later downloads of the same item skip what you already have again.
- 🧹 Clearing or canceling queued albums out of a discography download no longer leaves the artist's progress bar stuck and the button unclickable until a restart ([issue #32](https://github.com/iamprivacy/Waves/issues/32)).
- 🛑 Pressing STOP right as a discography finishes scanning no longer queues the whole discography behind the press or leaves the artist button lit.
- 🧯 A discography scan that fails partway now hands the button back and says so, instead of showing a scan that never ends.
- 📄 Queueing an item that is already waiting or downloading at the same quality no longer adds a second copy of it to the queue.

## 🗂️ v0.1.24 (2026-08-23)

### ✨ Added

- 💿 Playlist pages have a "Download full albums" button that saves the complete album each song comes from, one copy per album ([issue #4](https://github.com/iamprivacy/Waves/issues/4)).
- 🎯 Search for a specific song, album, video or playlist and it appears as a Top result above everything else on the All page, so the thing you typed is the first row rather than the first row under the artists.
- 📈 Search results can be sorted by Popularity again, alongside Relevance, Release date and Name.
- 🔁 The search sort you pick (and its direction) is remembered, so Waves opens on it next time.

### 🔧 Changed

- ⏹️ STOP keeps what it stopped: every queued or running download stays in the queue, in a new Stopped section you can retry or clear. It used to empty the queue ([issue #27](https://github.com/iamprivacy/Waves/issues/27)).
- ⚙️ On "Download discography", "Best of both" and the other edition choices now follow "Most-complete edition only": with that switched off, every edition of an album is saved as it is. Saving a single album with "Best of both" is unchanged ([issue #27](https://github.com/iamprivacy/Waves/issues/27)).
- 🖼️ Open a playlist, album or mix from its card and its cover and title are on screen at once, while the songs are still on their way. They used to appear only once the whole page was ready.
- ⚡ Rest the pointer on a playlist, album or mix card for a moment and the click that follows opens the page at once, covers included. Resting on a song does the same for the album it comes from.
- 🖼️ An artist's page shows their picture straight away when you open it from a card that already shows it.
- ⚡ Rest the pointer on an album row for a moment and the click that expands it shows its songs at once, instead of the list popping in after the panel has opened.
- 🖼️ The round cover on a song row shows a loading mark until it arrives, and says so when a song has no cover at all. It used to be a blank gray circle in both cases.
- 💾 Waves keeps four times as many covers on your computer, so pages you have opened before come back faster.
- ⏳ While a page loads, a light travels along a row of cells under the "Reading the wire…" line.

### 🐛 Fixed

- 🐢 The window no longer gets slower and slower as a long download session piles up waiting, failed and stopped rows: with thousands of items in the queue it stays as quick as with ten, so a session that runs day and night does not need a restart to feel right again ([issue #30](https://github.com/iamprivacy/Waves/issues/30)).
- ⏳ RETRY ALL and STOP over thousands of rows act at once instead of freezing the window, and downloads waiting in the queue take almost no memory until their turn comes, so you can queue tens of thousands of songs and albums ([issue #30](https://github.com/iamprivacy/Waves/issues/30)).
- 🔁 RETRY on a failed or stopped download always works straight away, even after later searches: the queue keeps what it needs to try again, instead of asking TIDAL for the album all over again first.
- ⏹️ STOP now ends a discography, videos or editions download that has not reached the queue yet, and stays on screen while Waves works out what to download. Those songs used to arrive in the queue after the press, with no STOP left to press ([issue #27](https://github.com/iamprivacy/Waves/issues/27)).
- 🎬 Pages full of videos (search results, an artist's videos, your saved videos) fill in faster and use much less data.
- 📋 The Paste button in the search bar searches short terms too. Pasting three characters or fewer put the text in the box and then did nothing at all ([issue #28](https://github.com/iamprivacy/Waves/issues/28)).
- 📁 An album whose title is nothing but a dot gets a folder of its own, named ．. Its songs used to be saved loose in the artist's folder, mixed in with every other album that landed there. Songs you already saved the old way stay where they are ([issue #29](https://github.com/iamprivacy/Waves/issues/29)).
- 🔑 A Dolby Atmos song can no longer cost you your sign-in. If TIDAL turned the Atmos request away mid-download, Waves quietly dropped your saved sign-in and you had to sign in again the next time you opened it ([issue #30](https://github.com/iamprivacy/Waves/issues/30)).
- 🧹 "Reset Waves completely" now removes the saved cover pictures too.
- ⏹️ Signing out stops the downloads first, leaving them in the queue's Stopped section. They used to carry on against the account you had just left, failing one by one ([issue #30](https://github.com/iamprivacy/Waves/issues/30)).
- 🪟 Updating Waves on Windows can no longer leave the Waves folder empty: if the update does not arrive whole, the version you already have is kept and started instead. An update you put off restarting for is still applied whenever you do restart.
- 🧑‍🎤 A search's Artists view keeps its cards at their normal size when only one or two artists match. They used to stretch to fill the window, so tall that their buttons sat below the fold.
- 🔎 Sorting search results by Relevance keeps TIDAL's order, so a song or album you searched for by name and artist comes first even if it came out this week. Relevance used to order by popularity, which put a brand-new single under older songs that shared a word with your search.

## 🗂️ v0.1.23 (2026-08-20)

### 🔧 Changed

- ⚙️ The "When an album has several editions" setting now spells out that only "Best of both" works on its own: the other three choices take effect only with "Most-complete edition only" switched on ([issue #26](https://github.com/iamprivacy/Waves/issues/26)).

### 🐛 Fixed

- 🔊 With "Download Dolby Atmos" switched off, "Download discography" no longer saves the Dolby Atmos edition of an album alongside the regular one ([issue #26](https://github.com/iamprivacy/Waves/issues/26)).

## 🗂️ v0.1.22 (2026-08-19)

### 🔧 Changed

- 🔊 The Dolby Atmos version of an album or song now appears as its own entry in search results, next to the regular version, marked ATMOS SPATIAL. It used to be folded into the regular entry, so you could not see it or choose it. The same ATMOS mark is used everywhere a quality is shown, in place of a quality tier that did not apply.
- 📊 A download button's progress bar now fills the whole button with a denser grid of blocks. Hover the button (or the cover, on a Browse card) to see the percentage. The queue shows progress too: a percentage for a single song, and how many songs are done for an album, playlist or mix.
- 📊 The queue's per-row progress bar uses the same denser grid.
- ⚙️ "Best of both" no longer needs "Most-complete edition only" switched on, and its setting is always visible in Settings. It works on its own, both when you save a single album and when you save a whole discography.
- 🧩 "Best of both" now works on albums that also have a clean or explicit twin. It builds the version you asked for and never mixes the two: songs are only ever taken from editions of the same kind.
- 📚 Open a queued album, playlist or mix in the queue and the songs you already have are marked straight away, each with the quality of the copy you hold, in the same green (Waves wrote it) or gold (matched by tags) as the download button. They used to be marked one at a time as the download reached them, and showed no quality at all.
- 📋 A downloading playlist or mix opens in the queue like an album does: hover the row to peek, click for the per-track list with live progress and quality. Only album rows could open before. A playlist longer than 500 tracks lists the first 500 and says how many more it holds.
- 🔮 The queue now shows the quality a download will really get before it starts: the tier you asked for, capped by what TIDAL lists for that release and track.

### 🐛 Fixed

- ⏱️ The "Download delay" setting works. It had no effect either way before: an album always paused a few seconds between songs even with the delay switched off, and a single song never paused even with it switched on.
- 🎛️ Changing a setting part-way through a download no longer affects the songs still to come in it. Answering a question about your download folder, or ticking "Don't ask again", could leave the rest of an album without its finishing step, so those songs showed the wrong length, or could fail them outright.
- 📊 In the queue, each song's progress bar shows that song's progress. On a release with a long list of artists every song showed the same figure, and the album's overall bar could run ahead of the truth and stay there.
- 🔐 A connection problem when Waves starts no longer signs you out. TIDAL being busy, a server error, or a wifi sign-in page at a hotel or airport used to clear your sign-in for good, so you had to sign in again. Waves now keeps you signed in and tries again.
- 🔊 With Dolby Atmos downloads switched on and audio quality set to Lossless or Max, saving an album again no longer downloads its Atmos songs a second time, and the album shows as downloaded. Before, those songs were downloaded again every time and the button stayed on DOWNLOAD.
- 🔊 Dolby Atmos songs save straight after you sign in. On a first launch, or after signing out and back in, every Atmos song in every download failed until you quit Waves and opened it again.
- 🔊 Dolby Atmos songs now save in Dolby Atmos. They had been saving as ordinary stereo files instead, and were never marked ATMOS SPATIAL. If you already have one of those stereo copies, Redownload it to get the Dolby Atmos version.
- 🖼️ The progress bar on a Browse card (an album, playlist or mix cover) has its green outline back; since v0.1.18 it painted over its own edge.
- 🎚️ In the queue's per-track list, a track's quality no longer disappears for a few seconds when it says COMPLETED.
- 🎧 Changing the audio quality no longer affects downloads already queued or in progress. They finish at the quality they started at, and the new choice applies to what you queue next.
- 🚀 The Browse landing is ready sooner after launch, and cover art no longer holds up the interface.
- 🏁 A "best of both" album is no longer marked failed when TIDAL has withheld one of its songs. It finishes with the songs it could get and the status line names what was left out, the same as any other album.
- ⚖️ "Best of both" now builds a merged album only when that gets you better audio at the quality you chose. It used to build one whenever another edition listed a higher quality, even where your setting meant every song downloaded exactly the same.
- 🎵 "Best of both" no longer takes every song from an edition that happens to hold one higher-quality track, and never takes a song at a lower quality than the edition it started from.
- 💾 An album saved as a "best of both" shows as downloaded when you reopen Waves.
- ♻️ Saving an album again after a "best of both" replaces the files instead of leaving a second copy of each borrowed song beside them. This now works for a library saved by an older version too, where the album's folder was named a little differently: the higher-quality songs land in the folder you already have instead of the save quietly skipping them.
- 🔁 When Waves cannot compare an album's editions, it now says so and you can try again. It used to save the plain album and stop offering "best of both" for that album until you restarted.
- 📃 An album saved as a "best of both" gets its playlist file (.m3u8) when that setting is on, the same as any other album. It was the one kind of album that never did, and saving it again did not add one.
- 📁 Saving an album adds to the album folder you already have, even when that folder keeps a name from before v0.1.17 (the doubled space left where an illegal character was removed). On the file naming Waves ships with, the songs went into a second, tidier-named folder beside it, so the album ended up saved twice.
- 📚 Changing "Bulk downloads skip what you have" no longer affects downloads already queued. They run with the setting they were queued with, and the new choice applies to what you queue next, the same as the audio quality.
- 🖼️ The Preview and Download buttons that appear when you point at a cover in Browse now fit on the cover. On an album you had already saved the second one reads DOWNLOADED, which was wide enough to be cut off at both ends.

## 🗂️ v0.1.21 (2026-08-15)

### 🐛 Fixed

- 🎼 Albums whose tracks TIDAL marks as not streamable now save the tracks your account can play. Some editions (commentary or album-experience versions) carry that flag on every track even though TIDAL's own apps still play them, and Waves was refusing all of them up front, so an album could fail entirely when most of it was available to you. Waves now lets TIDAL itself decide, track by track: what TIDAL serves to your account is saved, and nothing more ([issue #25](https://github.com/iamprivacy/Waves/issues/25)).
- 🚫 A track TIDAL genuinely will not serve is now marked UNAVAILABLE instead of failed, and the rest of the album still finishes. Such a track used to be reported as a failure with a retry that could never work, and a whole album of them turned red ([issue #25](https://github.com/iamprivacy/Waves/issues/25)).

## 🗂️ v0.1.20 (2026-08-15)

### ✨ Added

- 🎧 Every queue row now shows its audio quality: the quality being fetched, then the quality that actually arrived, or MIXED when an album's tracks landed at different ones. Expanded tracks each show their own, so a release that arrives below the quality you asked for is visible instead of silent.

### 🔧 Changed

- 📋 Each track in an expanded album now states its outcome in words: QUEUED while waiting, DOWNLOADING with live progress, FINISHING while the file is tagged and moved into place, then COMPLETED, IN LIBRARY for a track you already own, or FAILED in red.
- 📐 The download queue drawer is wider and can be resized by dragging its left edge. The width you choose is remembered.
- 📚 A finished download only says IN LIBRARY when your library actually contains it. If downloads land outside your library folder, the done button says DOWNLOADED instead, and moving the files in flips it to IN LIBRARY on the next scan.
- 🖼️ A downloaded album's artwork keeps its Preview button: the download half now shows DOWNLOADED with a checkmark instead of replacing the whole control. It stays remembered across restarts, and clicking it asks whether to redownload; confirming re-fetches every track and replaces only the copies Waves itself wrote.
- ⚡ The download queue stays responsive through long batches: finished rows no longer pile up for the whole session, and progress updates cost far less. Nothing is forgotten: what you downloaded is recorded independently of the queue ([issue #24](https://github.com/iamprivacy/Waves/issues/24)).

### 🐛 Fixed

- 📚 Library detection no longer treats a song you own from one album as owned on every other album. Bulk downloads stopped silently leaving those tracks out of an album you asked for, and a compilation reusing recordings you hold now shows the gold MAYBE IN LIBRARY badge instead of a confident green one ([issue #24](https://github.com/iamprivacy/Waves/issues/24)).

### 🗑️ Removed

- 🔁 The "Skip songs you already have" setting is gone: owning a song on a single or another edition could leave a hole in an album you explicitly asked for, so an album you ask for now always arrives complete. Skip existing still skips files already in place, and library detection still skips a whole release you already hold ([issue #18](https://github.com/iamprivacy/Waves/issues/18), [issue #24](https://github.com/iamprivacy/Waves/issues/24)).

## 🗂️ v0.1.19 (2026-08-13)

### ✨ Added

- 📚 New, experimental: point Waves at your music library (Settings, Library) and albums, artists and tracks you already own wear an IN LIBRARY pill wherever they appear, color-coded by the quality you hold and one click from the matching folder. The feature is off by default (nothing is scanned until you turn it on and save), and the files you already have are only ever read, never modified, moved or renamed. Clicking the pill opens that album's folder in Finder or Explorer, so a downloaded album is one click from the file manager ([issue #23](https://github.com/iamprivacy/Waves/issues/23)).
- 🏷️ The scan identifies your albums by their tags, so it recognizes a library Waves did not create, whatever your folders are called. A multi-disc set counts as one album, edition names match by meaning ("Deluxe Edition" and "Deluxe Version" are one edition, "(2011 Remaster)" matches "(Remastered 2011)") while a live or acoustic release never matches the studio cut, and a folder short a track is never called complete. Real-world tag noise is absorbed too: accents match plain spellings (a library tagged Bjork finds Björk), "&" and "and" are one word, "The Beatles" and "Beatles" are one artist, featuring credits match however they were written, and one mis-tagged stray file no longer hides a whole album. Rescans re-read only what changed, and every folder you have scanned keeps its own saved index.
- ⏱️ Play length is part of the match: an undated copy whose track count and total seconds agree with the release is confirmed instead of being left as an unproven "?", a same-count copy minutes apart is recognized as a different recording, and a single track is confirmed by its own seconds. Seconds outrank the year tag, so a remaster tagged with the original album's year still matches.
- 🔎 An optional MusicBrainz check (Settings, Library, off by default) confirms matches the scan cannot settle on its own. It sends artist and album titles to musicbrainz.org, one request per second, and caches the answers locally.
- 🟡 Download buttons say what the scan found: green ALBUM IN LIBRARY for a complete copy it can confirm, gold MAYBE IN LIBRARY for one it cannot, cyan PARTIALLY IN LIBRARY for a copy you hold part of (a click fetches the rest). Single tracks say the same in their own words. Every one of them stays clickable, naming the matched folder with Download anyway behind it, because a tag match is a recognition, not a receipt.
- 🖼️ Browse cards carry the same verdict on the artwork, without waiting for a hover, and clicking a claimed one explains the match exactly as the full button does.
- ⏭️ Bulk downloads skip what your library already has (on by default while the scan is on, its own toggle on the Library card): a discography leaves out matched albums, an album or playlist skips its matched tracks, and the status line counts what was left out. A single track click always downloads, and best of both merges stay complete.
- 🟢 Done labels now name what they are about: ALBUM IN LIBRARY, TRACK DOWNLOADED, VIDEO IN LIBRARY.
- 🎬 A video you have downloaded shows a DOWNLOADED mark on its thumbnail.
- 🎤 Artists say what you hold of theirs: an artist in your library wears IN LIBRARY across the lower edge of their picture, with how many albums and songs you own, on search results, browse shelves and your followed artists alike. The artist's own page says the same under their name, above Download discography.
- 🔁 Skip songs you already have (Settings, Downloads, off by default): a song is skipped when the same recording already sits in another album's folder under that artist, so a deluxe edition downloaded after the standard one fetches only what you are missing. Matching uses the recording's ISRC code, so a live take, an alternate version or a re-recording is never mistaken for the same song. Best of both merges ignore the setting, since their job is one complete album ([issue #18](https://github.com/iamprivacy/Waves/issues/18)).
- 🔁 Failed downloads gather in their own Failed section of the queue drawer, and its header offers RETRY ALL: one click retries every failed row instead of hunting each one down ([issue #18](https://github.com/iamprivacy/Waves/issues/18)).

### 🔧 Changed

- 🧹 Each queue section clears itself: a CLEAR chip rides the Completed, Failed and Queued headers, and the footer keeps a single CLEAR ALL. Clearing never interrupts a download that is already running, and failed rows are only ever cleared from their own header ([issue #18](https://github.com/iamprivacy/Waves/issues/18)).
- ⏸️ The queue's PAUSE button turns gold while downloads run and becomes a green RESUME once paused.
- 🎞️ Download buttons roll between states instead of snapping, on the same belt browse uses for its live swaps. Turning off "Hover controls slide in" in Settings stills it.
- 📋 The search bar's paste button now runs the search too, instead of leaving the term in the box waiting for Enter. Ctrl+V (Cmd+V on Mac) still only fills the box, so a term can be edited before searching ([issue #18](https://github.com/iamprivacy/Waves/issues/18)).
- 📜 The first-run terms are clearer about what Waves is and what you take on by using it: a personal, non-commercial tool (the word "educational" is gone), your use may breach TIDAL's own Terms of Service and you accept that risk, liability is limited as the AGPL-3.0 sets out, and you agree to indemnify the project. They now carry a version stamp, so a later revision can ask only the people who saw an older one.
- 📏 The first-run terms card scrolls inside itself, so the checkbox and button stay reachable at the smallest window Waves allows.

### 🐛 Fixed

- 🎶 A downloaded playlist's file now lists its songs in the order TIDAL plays them, instead of the order the file names happened to sort, so a media server like Jellyfin plays it back as it was made. It is also written as .m3u8, the name the setting always promised; an existing .m3u file keeps its name and keeps receiving updates ([issue #22](https://github.com/iamprivacy/Waves/issues/22)).
- 🌐 A library folder on a NAS is scanned by a small crew of threads instead of sixteen at once, so a first scan can no longer stall a struggling SMB mount. A library on a local disk scans at full speed as before.
- 🔌 The library gets its share back on its own: macOS quietly ejects idle network volumes, and a library folder on one read as missing until you navigated to the share in Finder by hand. Every scan now asks macOS to mount it back first, the same way the download folder already reconnects, so a launch, the hourly re-check or one press of RESCAN restores the library without a trip to Finder.
- 🎼 An album whose songs all share one title keeps every one of them when Waves is allowed to replace files ("Skip download if file already exists" off, or a re-download upgrading quality). Songs downloading at the same moment could aim at one file name, so a six-track album downloaded three at a time ended up as four files, a different four every run ([issue #19](https://github.com/iamprivacy/Waves/issues/19)).
- 🪟 The "Exit while downloading?" prompt is no longer hidden behind the queue drawer, which used to leave the window looking stuck.
- ⏳ Library badges arrive with the page they belong to instead of a second later: your saved library index is now read before the scan starts rather than behind it, and a search waits for that first answer. A badge the running scan turns up while you are looking at the page still appears, now fading in rather than snapping on.
- 🖼️ A page of search results finishes building before it is shown, so the last rows no longer land after the page has already appeared.
- 📜 The terms you have to agree to are the first thing you see: the launch animation now fades straight into the agreement, and the rest of Waves is neither shown nor usable until you accept it.

### 🗑️ Removed

- ✂️ The unused audio decryption path is gone: TIDAL serves standard MPEG-DASH streams for every quality Waves requests, so it had no job to do. A stream that somehow arrives encrypted now stops with a clear error instead of leaving an unplayable file in your library.

## 🗂️ v0.1.18 (2026-08-09)

### ✨ Added

- ❌ A queued download can be called off from the button that queued it. The download button carries an ✕ beside QUEUED while a click is waiting its turn: pressing it drops that item from the queue, without opening the queue drawer to find the same row. The button goes back to offering the download.
- 🔣 Per-character stand-ins (Settings, File organization, under the illegal-character stand-in). One stand-in for every rejected character reads badly on the ones that carry meaning, so each character a file name cannot hold can now be given its own: " · " for ":" writes "Rarities Edition · Live" instead of "Rarities Edition- Live", while "?" still becomes "-" and "/" is simply removed. A character left alone follows the general stand-in, shown grayed in its box, and the table stays folded away until you open it. Like the general stand-in, it applies to future downloads only: folders and files already in your library keep the names they have, including the ones named with the general stand-in before an override was added ([issue #16](https://github.com/iamprivacy/Waves/issues/16)).
- 🎁 A recommended set of stand-ins comes with the table: ":" becomes " · ", "/" and "\" become "-", '"' becomes "'", and "?" becomes a full-width "？" so an album called "?" still has a name. A new install starts with them. An existing library is asked first, on the File organization card, because its folders are already spelled the old way: take them, keep removing the characters as before, or set your own. Whichever you pick is remembered, and the card's "Recommended" link brings the set back at any time.

### 🔧 Changed

- 📖 Artist pages open as an overview, the way search results do: every section (Top tracks, Albums, EPs & singles, Videos) shows its first five with a SHOW ALL beneath it, instead of Albums and EPs unrolling in full. A section you expand stays expanded on every artist page you open after it, across launches too, section by section, and showing all of one never touches the others.
- 🖼️ Cover art picks up a soft shadow as it tilts under the pointer, so it reads as lifting off the page rather than only leaning.
- 💿 Album art that is previewing stands out from the artwork around it: it stops tilting toward the pointer, settles very slightly raised, and its shadow deepens and moves underneath it, so you can tell at a glance which cover on a page the music is coming from. Pausing keeps the cover raised and sets the shadow breathing gently instead, and the whole effect eases away as soon as the preview stops. Only the artwork you started the preview on is marked. Turning "Cover art tilts on hover" off in Settings, Advanced, turns all of this off with it.
- 🎰 The hover controls on artwork change over instead of blinking. Pressing PREVIEW or DOWNLOAD used to make the PREVIEW | DOWNLOAD strip vanish and the playback bar (or the download progress bar) simply be there in its place. Now it is one pill throughout: the old contents roll up and out of the top as the new ones arrive from the bottom, and the pill stretches to fit whatever has arrived. It runs the same way in reverse when playback stops or a download finishes. Turning "Hover controls slide in" off in Settings, Advanced, keeps the swap instant, as it does the rest of the hover-control motion.

### 🐛 Fixed

- ⏳ A download button no longer flashes a progress bar before it settles on QUEUED. Some clicks have a step to take first (fetching the item again, loading your playlist folders, comparing an album's editions), and the button acknowledged those by showing progress for a download that had not started, then snapped to the queued design a moment later. It now shows the queued design straight away, and the ✕ that calls the download off fades in once there is a queue entry to cancel.
- 👯 An album carrying several tracks with the same name (Eddie Amador's "I Feel You" and its mixes) downloads all of them intact. When two of them were downloading at the same time they could both aim at the same file name, and one would overwrite the other or quietly fail, which is why a track or two went missing and reappeared as a numbered copy the next time the album was downloaded. A name is now held from the moment it is chosen, and a download that cannot reach its place says so ([issue #15](https://github.com/iamprivacy/Waves/issues/15)).
- 🔤 Two tracks whose names differ only in capitalization, or only in how an accent is spelled internally, keep their own files. macOS and Windows treat those as one and the same file; Waves compared the names letter by letter, so both downloads aimed at what was really one file and one was written over the other. Re-downloading such an album also recognizes its numbered copies now, instead of fetching them again. Nothing is renamed: only the comparison changed, never what is written.
- 🈵 A track with a long title in Japanese, Chinese, Cyrillic or emoji no longer fails to land. The two places that shorten a name to fit counted characters, but the 255 limit filesystems enforce is in bytes, and those scripts cost three or four bytes per character, so the move failed after the download had finished and failed the same way on every retry.
- 📏 A very long track name in a deeply nested folder no longer produces a path the operating system refuses, which on Windows (where the limit is 260 characters) failed at the very last step with "no such file or directory", every retry included, so exactly the longest-named tracks of an album were the ones reported failed. The folder was measured on its own and the file name on its own, and both could fit while the two together did not; and the hidden temporary name each file is moved into place through, a little longer than the final one, was never measured against that limit at all. Names are now shortened just enough to fit, keeping the file extension, and the temporary name gives up its readable part first, so the album folder and the file's actual name are left as they were ([issue #17](https://github.com/iamprivacy/Waves/issues/17)).
- 📝 A lyrics file you edited by hand is no longer replaced by a re-download. The .lrc (or .txt) beside a track followed no rule of its own and was always written over; it now follows the same one the audio does, so with "skip existing files" on it is left exactly as you have it, and with the setting off it is replaced along with everything else.
- 🎶 The generated playlist file (.m3u) is written whole or not at all. It was the one file written straight at its place in your library rather than moved into it, so a crash, a full disk or a network share going away mid-write could leave an emptied or half-written playlist where a complete one had been. The previous one now survives such a failure untouched.
- 📦 The album cover and lyrics files are written into your library only after the track itself has landed there. They used to go first, so a track whose move then failed left a cover.jpg and a .lrc behind for music that never arrived, and Waves never removes a file once it is in your library.
- 📁 A TIDAL playlist folder's name follows the illegal-character stand-ins too, so a folder called "?" keeps its level in your library instead of losing it, and a folder called "Chill: Night" is written with the stand-in you chose for ":" ([issue #16](https://github.com/iamprivacy/Waves/issues/16)).
- 🏷️ A playlist's file name follows the illegal-character stand-ins like every other name in your library. A playlist called "?" used to lose its name entirely while an album called "?" kept one, and a stand-in such as " · " for ":" was ignored there ([issue #16](https://github.com/iamprivacy/Waves/issues/16)).
- 🕳️ An empty file left behind by an interrupted download no longer keeps that track out of your library. A crash or a dropped network share between creating a file and writing it leaves a 0-byte file: the download started again, as it should, but the move then read the empty file as somebody else's and refused to land, every time, for good. The finished download now completes the interrupted write. A file that holds anything at all is still never touched.
- 💯 A track whose name and all 99 of its numbered copies are taken is now reported as a failed download and says so, instead of quietly aiming at an occupied name and reporting a collision that was not one.
- ♻️ Two same-name tracks keep their own files when the download is allowed to replace what is already there, which happens when "skip existing files" is off and whenever a track is re-fetched at a higher quality. In those modes no name was held, so the two mixes aimed at one file: one was written over the other, and its old copy was left behind at the lower quality under its numbered name. A name a download is holding is now off limits in every mode, while a file already in your library is still replaced when you asked for that.
- 🔗 With "symlink to track" on, a playlist track whose name collides with a different track already in your artist folder is kept instead of being thrown away. The move into the artist folder recognized a neighbor by its name alone, so it treated a stranger's file as this track: the audio just downloaded was removed and the playlist entry was pointed at the wrong song. Names are now matched by the track they belong to, a genuinely new track lands beside the neighbor as a numbered copy, and two such tracks downloading at once each keep their own file.
- 🔢 Re-downloading such an album recognizes the numbered copies it already made, even where one of them was since deleted or where the copies predate the release that started marking tracks with their TIDAL id. Both cases used to fetch a track again and leave a duplicate behind ([issue #15](https://github.com/iamprivacy/Waves/issues/15)).
- ❓ An album whose title is nothing but characters a filesystem rejects (XXXTENTACION's "?") now gets its own folder when an illegal-character stand-in is set, instead of spilling its tracks loose into the artist folder ([issue #16](https://github.com/iamprivacy/Waves/issues/16)). Such a title leaves nothing behind once the illegal characters are removed, and the guard that keeps an existing library from being restructured mistook the artist folder above it for the album's old home. Tracks already downloaded loose stay exactly where they are, nothing is moved or downloaded twice.

## 🗂️ v0.1.17 (2026-08-09)

### ✨ Added

- 🔣 A new "Illegal-character stand-in" setting (Settings, File organization) chooses what is written where a character a filesystem rejects is removed from a file or folder name: set it to "-" and "AC/DC" is saved as "AC-DC" instead of "ACDC". Left empty, the default, names are written exactly as before. The setting applies to future downloads only, anything already in your library keeps the name and place it has, and the path previews on the Settings page show its effect before anything downloads. Typing a character a file name cannot hold turns the box red and holds Save Changes until it is taken out, so the setting can never be saved as something the download would quietly ignore.

### 🔧 Changed

- 🧹 The File organization settings are laid out more compactly: the short-value boxes (the illegal-character stand-in and the two artist separators) are sized for the character or two they hold and share a single row, the switches beneath them line up three across, and the decorative filler tile that padded out an odd row is gone.

### 🐛 Fixed

- 🌊 The WAVES wordmark no longer hitches partway through its zoom at launch. The interface was being drawn for the very first time in the middle of that animation, which cost one long frame in the same place every time; it is now prepared while the version readout drains, before the zoom starts.

- ↩️ Cancel on the Settings page no longer throws you back to Browse. It now does what it says: puts every setting back the way it is saved and leaves you exactly where you were, at the same spot on the page.

- ✂️ Removing an illegal character from a name no longer leaves its surrounding spaces behind: "The Better Life / Dead Love" now becomes "The Better Life Dead Love" instead of keeping a doubled space ([issue #15](https://github.com/iamprivacy/Waves/issues/15)). Libraries that already hold the old doubled-space names are left untouched: existing folders and files keep receiving downloads under the name they have, so nothing is moved, renamed, or downloaded again.

## 🗂️ v0.1.16 (2026-08-08)

### ✨ Added

- 🚪 Closing Waves while downloads are queued or running now asks first: exiting ends them and unfinished tracks would need downloading again, so a small prompt offers Keep Downloading or Exit Anyway, with a "don't warn me again" checkbox for people who prefer the old instant exit. With an idle queue, closing exits immediately as before.

- 🔔 Waves now asks whether it may check for updates. Update checks have always been off by default and nothing ever raised the question, so people stayed on old versions while the problems those versions had were already fixed. New installs meet the question at the end of first-run setup, right after the privacy terms; existing installs meet it on the first launch after updating. Saying yes turns on the once-a-day check and runs one right away; saying no is remembered and the question never returns. Nothing is ever downloaded or installed without you choosing it, and the check can be turned on or off in Settings as before.

- 🎬 An artist's videos can now be downloaded in one click: the VIDEOS section on the artist page carries its own All Videos button, with the same live progress and retry states as the discography button. It queues only the videos, and it works whether or not "Music videos" is enabled as a discography source (that setting only governs what a full discography download includes).
- 🏷️ Downloaded music videos now carry real metadata: title, artists, release date, explicit rating, an embedded thumbnail, and the media-kind tag that makes players and library managers file them as music videos. Applies to videos converted to MP4 (the default).
- 📋 Playlist search results now behave like albums: click the row to expand the track list in place (with per-track selection and Download selected), and click the title to open the playlist's page. Every search starts its playlist rows fresh, a track the playlist contains twice gets its own checkbox per appearance, and ticks made while the list refreshes survive the refresh.
- 💿 While a track buffers, the cover art now spins up like a record, accelerating through the first turn then cruising. The moment the song is ready the disc eases back to rest, a spark pops in at 12 o'clock, and the progress ring rises from that exact spot.

### 🔧 Changed

- ⚡ Previews start much faster. The audio pieces of a track are now fetched all at once instead of one after another, so the wait is set by your connection speed rather than by the round trip to the server repeated dozens of times; when that fast path hits a network error it hands over to the slower fallback immediately instead of waiting out every remaining piece. The track title, artist and artwork also appear the moment you press play instead of only when the audio is ready, so there is no longer a blank bar during the load.
- 📺 The Video download switch moved from Downloads to Discography & editions, renamed "Music videos", and now actually does something: with it on, Download discography also downloads all of the artist's music videos alongside the albums. Downloading a single video yourself always works, with or without it. Because the old switch was connected to nothing, it starts off for everyone after this update: flip it on in Settings to opt in.
- 🐍 The buffering snake hunts faster on video loads, with its food spawned just ahead of it, and the word BUFFERING returned to the bottom bar while a preview loads, shown only when there is room for it.
- 🎚️ The "Concurrent downloads" setting is now "Concurrent track downloads": it always governed the parallelism inside one album or playlist, and with the queue now strictly ordered that is its only meaning.
- 📁 Videos now save into a folder per artist with the release year leading the file name (Videos/Artist/[2026] Song), so a plain file explorer sorts them chronologically. The folder uses only the primary artist, so collabs land in that artist's folder instead of minting a new "Artist1, Artist2" folder per combination; every credited artist is still written to the file's metadata. A customized video template is never touched; only the old default follows along.

### 🐛 Fixed

- 🔇 Turning Dolby Atmos downloads off now really skips Atmos tracks ([issue #15](https://github.com/iamprivacy/Waves/issues/15)). An album's separate Atmos edition has no non-Atmos stream to fall back to, and it used to be downloaded anyway; with the option off it is now skipped with a log line instead.
- 👯 Tracks that share a filename are no longer lost ([issue #15](https://github.com/iamprivacy/Waves/issues/15)). Distinct tracks whose names collide (several mixes with one title) used to be skipped after the first one, or overwrite each other. Every download now carries its TIDAL id in a tag, colliding tracks get numbered names, and "skip existing" compares ids instead of trusting the filename, so re-downloading an album completes the set without duplicating it. Untagged files from older releases keep the old skip behavior.
- 🍎 Waves runs on macOS 12 Monterey and newer again, and says so ([issue #14](https://github.com/iamprivacy/Waves/issues/14)). The Qt release the app bundled claims to support macOS 13 but secretly ships libraries built only for macOS 15, so on anything older the app just bounced in the Dock and died with no message. Each release now ships two macOS downloads: the regular build (current Qt, macOS 15 and newer) and a legacy build marked `legacy` in the file name (the newest Qt honestly built for macOS 12, for Monterey through Sonoma). The in-app updater and Homebrew both pick the right one for your machine on their own, each app declares its minimum so an unsupported system gets a clear "requires macOS N" dialog instead of a silent bounce, and the release pipeline now verifies the real floor of every file in both bundles on every build.
- 🔢 The download queue now processes items strictly in the order you queued them, one at a time. Several items used to run side by side, which read as the queue jumping around: a long album crawled while single tracks queued after it finished first, because everything running at once was competing for the same connections. Parallel downloading still happens inside each album or playlist (the "Concurrent track downloads" setting), so this costs little speed and the queue keeps its promise of order.
- 🔎 A new search now always starts at the top of the results page. It used to keep the previous search's scroll position, so the fresh results could open already scrolled deep into the albums or tracks. Returning to Search from another tab still restores your exact spot.
- 👀 The download queue's hover peek (and an expanded album's track list) no longer jitters while that album is downloading; live progress ticks were rebuilding the visible track rows twice a second.
- 📅 On video results, a long artist credit line no longer pushes the release date underneath the download button; the date keeps its place and the artist list trims to the room that is left.
- 🌊 Switching to another app, or back, no longer disturbs the moving water, the pulsing download dots or any other ambient animation. Two separate faults were at work: the animations paused the instant the window lost focus and lurched back to life on return, and the switch itself froze the whole window for a third of a second in each direction. Animations now keep flowing while the window is visible and pause only when it is hidden or minimized, a window that was covered or minimized wakes on the exact frame it went away on instead of jumping ahead, and clicking the search box while Waves is in the background selects the whole term again so the next keystroke replaces it.
- ⏱️ Moving the mouse across a playing disc to pause it no longer flashes the seek-time readout in passing. The readout and its ring marker now appear once the pointer rests over the ring for a moment, both fade in and out gently, and the play/pause glyph over the art eases in and out instead of popping.
- ⏯️ When a preview finishes buffering, the mini player in the bottom bar no longer shifts sideways as the buffering label collapses; the label now simply gives way to the play glyph and the title, artist and artwork stay put.
- 🔄 An artist's download button no longer spins forever when one member of the discography could not be re-fetched for its download; the failure is now counted and the button settles, showing that something failed instead of running without end.
- 🐢 Progress bookkeeping no longer does work proportional to the queue's length on every tick, so the window stays responsive while a very large discography (hundreds of albums and videos) is queued.
- 🙈 The optional "also hide titles and searches" switch on diagnostic exports now also covers the download engine's log lines that name a track, album, artist or video; a handful of engine messages used to escape the hashing.

## 🗂️ v0.1.15 (2026-08-05)

### ✨ Added

- 🎤 Lyrics now come from the community LRCLIB database first (the same source the LRCGet app uses), with TIDAL's own lyrics as the fallback. TIDAL machine-transcribes lyrics for many newer track IDs (re-recordings and reissues especially) and often gets them badly wrong; LRCLIB carries human-submitted synced lyrics. A new "Prefer LRCLIB lyrics" switch in Settings turns this off.
- 📝 Saved lyrics files now match their content: timed lyrics keep the .lrc extension, untimed lyrics are written as .txt instead of a fake .lrc. A nested "Only when lyrics are timed" option under Save lyrics file skips the .txt entirely if you want lyrics files only when they are timed.
- 📺 A "Videos preview on hover" switch in Settings > Advanced: turn it off and video thumbnails stay still, with no sound-on preview growing from a hover; videos then play only when clicked.

### 🔧 Changed

- 🖼️ Video search results are art-first: each video is now a large 16:9 thumbnail in a grid that follows the window width, with its title, artist, release date, resolution and a full Download button underneath instead of a thin one-line row. Hovering still previews the video, and clicking still opens the player.
- 🖱️ Hovering across video results no longer previews every thumbnail the pointer crosses: a preview waits for the pointer to actually rest on a video, and a brief pause follows one closing.
- 🌀 The mouse wheel scrolls the results again while a video preview is open, instead of being swallowed by the preview card.
- 🎬 Artist pages now end with a VIDEOS section: the artist's music videos in the same art-first grid as the search results (hover preview and all), whole rows only with SHOW ALL, collapsible like the other sections.
- 🏅 A video's resolution now sits as a small gold badge on the thumbnail's top-right corner instead of a VIDEO tag beside the title, which ate most of the title on typical song names.
- 👯 Duplicate video listings (the same video re-listed per quality, region or clean/explicit edit) now collapse to one, following the explicit preference, exactly as albums and tracks already did. Same-titled but genuinely different videos are kept.
- ↕️ The search sort control (Relevance, Release date, Name and the direction arrow) now reorders the tracks and videos sections too, instead of quietly applying to albums only.
- 🐍 A video preview that is still loading now waits on a "LOADING VIDEO" panel with a small snake circling it, eating the bites laid on its path and growing as it laps (the first bite always lands right ahead of it, so even a quick load shows a catch), instead of blowing the thumbnail up to a size it was never made for.
- 🔗 The lyrics settings are linked instead of free-floating: the synced-only option lives inside the Save lyrics file tile, and Prefer LRCLIB lyrics grays out while both lyrics switches are off.
- 🗂️ Settings sections all start collapsed on a first visit (Downloads is no longer forced open) and remember which ones you open or close, across visits and across launches. Links that jump to a specific section still open it for you.

### 🐛 Fixed

- 👻 The opening wave animation no longer hides a live, clickable interface: a click on the launch screen used to land on the invisible page behind it and could start a full-volume preview out of nowhere, which read as Waves autoplaying at startup ([issue #13](https://github.com/iamprivacy/Waves/issues/13)). The launch screen now swallows clicks and scrolling, the interface stays inert until it is actually visible, and the cursor no longer turns into a pointing hand over buttons that cannot be seen.
- ⏳ The launch animation holds its opening frame until your home landing has actually arrived, so a slower sign-in no longer ends the reveal on an empty page that loads in afterward. A dead network still can't pin the launch screen.
- 🔌 A download folder on a network share that macOS quietly ejected (sleep, a network blip) now gets mounted back automatically, the same request Finder makes when you navigate to the share by hand. Waves remembers where the share came from while it is healthy and asks macOS to reconnect it (using the credentials saved in your keychain) whenever a download, "Try again" or the background recovery watch finds the volume gone, instead of endlessly re-checking a mount point that could never come back on its own.
- 🧟 A network mount that is still listed but answers nothing (the zombie state a hung SMB session leaves behind) is now force-ejected and mounted back after a few seconds of silence, instead of being watched forever.
- 🛟 A download that loses its folder mid-flight (share ejected or hung between the start check and the writes) is now held and retried automatically like any other folder outage, instead of turning the button red with a failure no dialog ever explained.
- 📂 The Browse button in Settings opens at the saved folder's nearest existing ancestor when the folder itself is unavailable, instead of wherever the picker last was.
- 📍 Returning to Settings now puts you back at the exact spot you left, even right after saving a change (the save used to rebuild the page on the way back in and strand the view near the top).
- 🏷️ Tracks with only untimed lyrics now show them in players that read just the main lyrics tag (the FLAC and M4A primary field used to stay empty unless timed lyrics existed). Re-downloading a track that later gains timed lyrics upgrades the tag to them.

## 🗂️ v0.1.14 (2026-08-03)

### ✨ Added

- ⭕ Track previews are seekable: hover the progress ring around the album art for a ghost marker and time readout, then click or drag to seek. The ring is now a smooth arc instead of blocky cells.
- 🎚️ The playback line along the bottom of the window is a seek bar: hover for a time readout, click or drag to jump. Slightly taller, with a glowing spark at the playhead.
- 🎴 Album covers tilt toward the cursor and lift while hovered, springing back on leave. The tilt waits for the pointer to rest, so lists scrolling under a still cursor stay calm. Round track thumbnails and the Browse front page's big cards join in. Settings > Advanced turns it off for anyone who would rather artwork stayed flat and still.
- 👀 Hover video peek: rest on a video thumbnail and a floating preview grows out of it, playing with sound but no controls, so you can tell what a video is before opening it. Clicking it opens the full player without a break (the preview simply becomes the player, then steps up to your usual quality). Move away and it goes away.
- 🔖 The status bar's wordmark now ends with the version you are running, and clicking it checks for an update on the spot: it reports back "up to date", or raises the usual update notice when a newer build is waiting.

### 🔧 Changed

- ▶️ The full-width green PLAY bar across video thumbnails, which covered a quarter of the picture, is now a small play mark in the corner over a soft shadow.
- 🔌 When the download folder is on a network drive that dropped off, Waves now keeps checking for it and resumes the held downloads on its own the moment the drive is back, instead of waiting for you to click Browse or "Try again". On a Mac, a remounted volume is noticed immediately.
- 😴 A network folder that is mounted but slow to wake (macOS quietly drops idle connections and reconnects on first touch) no longer triggers the "isn't reachable" dialog: the download waits out the wake-up and starts by itself. While Waves runs, it also keeps the connection warm so the folder rarely goes to sleep in the first place.
- 💡 The Browse button next to path settings stays at full strength once a path is set, so it always looks as clickable as it is.

### 🐛 Fixed

- 🔒 Waves no longer crashes at launch on Windows when another program (an antivirus scan, a backup tool, or a second Waves instance) briefly holds the settings file: the save retries for a moment and, at startup, falls back to in-memory settings instead of failing to open.
- 💾 Finished downloads are flushed to stable storage before they get their final name, so a power cut mid-move can no longer leave a truncated file under a name Waves would trust. Zero-byte leftovers from an older crash now read as "not downloaded" instead of being skipped forever.
- 🛟 An update whose unpacked payload is missing the app executable now restores the previous install instead of leaving the app uninstalled.
- 🔢 The path preview for video templates now pads numeric tokens exactly the way real video downloads do.
- 🚪 Signing out now fully forgets the previous account: cached items can no longer be fetched or downloaded through the old session, and the old account's page snapshot can no longer be re-written to disk mid-sign-out.
- 🧠 Several long-session memory and freshness gaps are closed: drilled Browse pages and the ownership cache are now bounded, tile-art mosaics refresh weekly even when the app never restarts, and cache eviction can no longer race between loaders and drop a page repaint.
- ↕️ Re-sorting a My Tidal category while it is still loading more rows no longer splices the old order into the new list or skips a window of items.
- 📁 Opening Mixes first no longer makes Playlists briefly render (and save) a folder-less list.
- 🩹 The download-folder auto-heal is stricter and fairer: it only follows a remounted volume that actually carries your library folder (never a different drive that merely shares the name), a healed folder now reaches the download already in progress, changing the folder mid-download no longer skips the new folder's reachability check, and a share with odd delete semantics no longer reads as dead.
- 📥 The download queue can no longer lose a just-added row when another download finishes at the same moment, and an album finishing quickly no longer skips recording which tracks belong to it.
- 🗑️ A failed preview no longer leaves an orphaned temp file behind, and quitting mid-FFmpeg-install no longer orphans a partial archive.
- 🗄️ Quitting no longer risks "database is closed" errors from ownership records still being written.
- ❌ Canceling an app update now also works during the install phase, and a failed update no longer leaves a full extracted app copy in the config folder.
- 🧩 Path templates: {album_date} and {isrc} without a value no longer write literal braces into folder names, {album_artist} on a release with no artist credit no longer fails the download, and de-duplicated filenames at deep paths are no longer shredded to "\_01.flac".
- 🌀 A hiccup loading Mixes no longer makes My Tidal report "0 playlists".
- 🔁 RETRY works on every Browse page again: drilled playlist grids and playlist/mix/album pages used to clear the error, show "loading" and never load; the button now re-requests the right page.
- ⏳ An expanded album no longer sits on "Loading tracks…" forever after a search; the track list is re-fetched and a failure leaves the row re-expandable instead of dead.
- 🎯 Fast scrolling through long album lists can no longer carry one album's selected tracks over to another row and download the wrong tracks.
- ⚙️ Clicking Install twice (in Settings and on the update toast) no longer runs two updaters over the same staging folder, and canceling an update can no longer be undone by a stray second Install click.
- ♻️ RETRY on a failed download row works even after searching for something else in between; a row whose item cannot be re-fetched keeps its RETRY instead of dying silently.
- 🐧 On Linux, an update started from a build that was launched out of another application's AppImage environment no longer overwrites that application's file.
- 🔄 The Settings page now refreshes when the app changes a setting on its own ("Don't ask again", the player's video quality menu, the download folder auto-heal), instead of showing the old value until a manual save.
- 📌 Picking a network share (\\nas\music) as the download folder now saves the real share path; it used to be saved as a relative folder that landed downloads next to the app's working directory.
- 🧱 Drilled Browse pages with link tiles (e.g. Record Labels) keep their cover mosaics on revisits and from the second launch onward.
- ⏲️ DOWNLOAD ALL on a Browse playlist category now waits for your playlist folders to load first, so foldered playlists are not written a second time outside their folder.
- 💿 Clicking an album's download button again while its edition scan is still running no longer queues the album twice into two folders, and a failed scan returns the button instead of leaving it stuck.
- 🧭 Going Back to an artist page that fails to load (e.g. offline) no longer stops the app from recording navigation history.
- 📏 Tracks with very long names now download reliably to network (NAS) and external libraries: the temporary staging file no longer overflows the filesystem's name-length limit.
- 🔗 With "symlink to track directory" enabled, downloading a playlist whose tracks are already in the track library no longer crashes the playlist job; the playlist folder is created for the symlinks, and a failed symlink is logged instead of failing the download.
- 📶 A brief network blip while sizing a track no longer fails the download: the progress bar just runs without a percentage. Redirected download links no longer show a stuck 0% bar.
- 🏠 A track whose full path exceeds the operating system's limit (mostly a Windows concern) now shortens its folder names to fit instead of silently saving into the user's home folder, outside the library.
- 🧨 "Reset application" now also erases previously exported diagnostic bundles, matching what the confirmation dialog promises.
- 🚦 Saving the page cache while the app is busy loading in the background can no longer crash a loader and leave the busy indicator stuck on.
- 🎛️ Bulk downloads (a folder, a Browse category, a whole discography) started without FFmpeg set up now ask about FFmpeg first and continue after "Continue anyway", instead of freezing the button at "running" for the whole session.
- 🤝 Downloading two discographies that share an album (or a guest track) now completes both artist buttons; before, the second one could stay stuck at "running" forever.
- 🔘 A download button no longer dies for the session when an aged-out item is re-fetched while no download folder is set, or when the download-folder question is dismissed: the button returns to idle so it can be clicked again.
- 🛡️ An artist page whose fetch partly failed (for example a rate limit on the albums list) is no longer saved or allowed to wipe the album grid on screen; the last good page stays until a complete fetch succeeds.
- 🗃️ A failed album track-list fetch no longer erases what Waves had already learned about that album's tracks (ownership badges kept working data).
- 🔂 A failed playlist-folder scan no longer retries in a loop with the download button spinning forever; it stops, says so, and your next click retries.
- ✂️ The favorites list used by library-scoped artist pages is no longer silently truncated when TIDAL returns a short page, and a failed load is no longer remembered as "no favorites" for ten minutes.
- 🗂️ A library tab whose very first load failed no longer saves an empty page as the truth; reopening the tab retries instead of showing an empty library.
- 🚫 Downloading a discography now refuses to run on a partial scan (some release lists failed to load) instead of quietly downloading a truncated discography and reporting success, or claiming "No albums to download".
- 🎼 A "best of both" album merge no longer skips tracks you already own in a different folder: every track lands in the merged album's own folder, so the album is complete on disk when the download reports done.
- 🛑 If one edition's track list cannot be fetched during a best-of-both scan (a network hiccup, a region-locked edition), that edition is kept and the merge is called off instead of silently dropping its exclusive tracks.
- ✅ A merged album now remembers it was downloaded: its download button stays on DOWNLOADED after you reopen the album or restart the app, instead of flipping back as if nothing had been fetched.
- 📊 The queue drawer shows a merged album at its real length, with every row progressing, instead of doubled-up rows half stuck at "pending".
- 🩺 Exporting a diagnostic report no longer switches your two diagnostics settings back off. Turning on verbose diagnostics and "also hide titles and searches", reproducing a problem, then clicking Export used to silently disable both and produce a report containing the very details you had asked to hide. Settings also now shows the true state of those switches when you reopen the page.
- 🧊 Previewing or downloading an artist from a card that came out of the search cache no longer freezes the window while it fetches.
- 🚧 A stalled connection to TIDAL while Browse is loading no longer blocks search, artist pages and downloads along with it.
- ❓ An artist whose name is only punctuation (`?`, `*`, `<>`) no longer sends the download outside your download folder. On Windows those tracks were written to the root of the drive and still reported as done; on macOS and Linux the download failed with an unexplained error.
- 🕶️ Dialogs now dim the window behind them. Every modal (download folder, bulk-download confirm, settings reset, factory reset, folder unreachable, FFmpeg, terms) and the sign-in panel were drawing their backdrop at 2% opacity, so the interface behind stayed fully bright. The video overlay, the play/pause glyph disc and the "buffering" text outline had the same fault.
- 🔏 Answering the download-folder question with "keep it", or ticking "Don't ask again" on the bulk-download confirm, no longer silently switches off FLAC extraction and video conversion on disk (the loss only showed up on the next launch), and no longer writes a path containing your username into `settings.json`.
- 🧽 `crash.log` is now scrubbed the same way every other log is. Crashes could previously write your username, home folder path and the name of the track being handled into that file, which the bug-report template asks you to paste into a public issue.
- 🙈 "Also hide titles and searches" now actually hides them. The switch had nothing to act on, so an exported report taken with it turned on still contained your search terms and media names.
- ➿ An album or playlist containing one track that fails to download no longer loops forever, re-downloading and rewriting every other track in it on every pass. The download now finishes and the queue row completes, instead of staying stuck on "running" until canceled.
- 👻 Downloading from a Mac to a WebDAV network drive no longer litters the server with hidden 4 KB `._` companion files next to every track, cover and playlist (macOS metadata files that other systems show as ghost files). Generated m3u playlists also no longer pick up any existing `._` files as tracks.
- 🟢 Album rows in search results now show the artist name, clickable in green like everywhere else, both on the collapsed row and in the expanded album panel.
- 📜 Playlists longer than 200 tracks now show every track: the track list stopped after two pages of the paged playlist endpoint, truncating long playlists even though the header count was right ([issue #12](https://github.com/iamprivacy/Waves/issues/12)).
- 🚀 Very long playlists scroll smoothly again. Waves now builds only the rows around what you are looking at and fills the rest in as you scroll, instead of building all of them at once, so a several-hundred-track playlist no longer stays sluggish the whole time you are on it. Download buttons also stopped building their progress bar while nothing is downloading. Together these cut the memory a browsing session holds to roughly an eighth.
- 🔙 Browse and My Tidal keep their pages alive behind the scenes: going Back or Forward between the Browse front page and an open playlist or album is instant and lands exactly where you left off, with nothing visibly assembling, scrolling or reloading, and each My Tidal category (Albums, Tracks, Artists, Playlists, Mixes, Videos) holds its rows, scroll position and expanded albums for as long as the app runs instead of reloading every time you switch. Leaving for another tab and returning is just as seamless, and fresh favorites are still picked up quietly in the background without moving the page under you.
- 🍞 A page reached by returning to its section through the nav tabs no longer leaves you without breadcrumbs: the trail now always begins with the section's home pill (Browse, Search, or My Tidal), so there is always a visible way back up, not just the Back gesture.
- 🥖 Breadcrumbs no longer wipe in whenever a page opens: crumbs now appear in place, with only a barely-there fade when one is removed.
- 🌊 The launch animation hands over cleanly again: the version readout always finishes its drain before the wordmark zooms away and the interface fades up, instead of the two overlapping on a busy start.
- 📍 The Settings page holds your place: changing a setting, or leaving for another tab and coming back, no longer collapses the sections you had opened or throws you back to the top of the page.

## 🗂️ v0.1.13 (2026-07-28)

### 🐛 Fixed

- 🌊 The opening WAVES animation is clean water again: the dark scroll-edge fades of the page loading behind it no longer show through as bands across the top and bottom of the launch screen.

## 🗂️ v0.1.12 (2026-07-28)

### ✨ Added

- 🖱️ The mouse "forward" side button now navigates forward, completing [issue #8](https://github.com/iamprivacy/Waves/issues/8) alongside the back button shipped in v0.1.11.
- 📁 Your TIDAL playlist folders now appear in My Tidal > Playlists ([issue #11](https://github.com/iamprivacy/Waves/issues/11)). Folders drill in like a file manager with a breadcrumb strip, and each folder row has a "Download all" button with a count badge that ticks down like an odometer as each playlist finishes, ending on a checkmark. On disk, playlists mirror your TIDAL folder tree (for example Playlists/Country/Bluegrass/My Playlist/), even when downloaded one at a time, via a new {folder_path} piece in the playlist path template. A playlist that is in no folder lands exactly where it always did, and a customized "Playlist path & name" setting is left untouched: add {folder_path} wherever you want the mirroring. Files already on disk are not moved, so a foldered playlist you download again lands in its new nested spot beside the old flat copy; drop {folder_path} from the setting to keep the previous layout.
- 📄 Playlist rows in My Tidal now open the playlist page (the same art header and track list playlists get in Browse), inside folders too.
- 🗂️ Browse gains a folder-style "All Playlists" section: drill from playlist folders (moods, genres, decades) into a grid of just that category's playlists, no albums or tracks in the way. Hovering a folder offers PREVIEW and DOWNLOAD ALL: the whole category queues in one click, with the count badge ticking down as playlists finish. A confirm states how many playlists are about to download ("Don't ask again" available). Both landing styles get there: in the console style the section headlines are now openable too, so the genre and decade folders are reachable without switching to the art view.
- ↩️ Every path, name template and separator in Settings now carries its own default. A field you have changed offers "Restore default" beside its label and goes back to the shipped value on its own, with nothing else reset; an unchanged field just reads "Default", so you can see at a glance which settings you have edited.
- 🧿 Browse now carries the personalized shelves from TIDAL's home page: "Essentials to explore", "Popular playlists on TIDAL", "Albums you'll enjoy", "Suggested new albums for you", "Your forgotten favorites", your genre rows and more, each one downloadable like any other Browse row.
- 🍞 The "Back to X" bars on artist and Browse pages are now a breadcrumb trail: every step of how you got there as clickable pills, with the page you are on lit at the end. Click any crumb to jump straight back to that spot (scroll position and expanded albums included). Long trails fold their middle behind a "…" pill that expands in place and turns into "›‹" to fold back down. The trail shows where you drilled in, not the tabs you passed through: switching to Browse, Search or My Tidal starts it fresh rather than piling up Search > My Tidal > Search. Back and Forward still cross between tabs as they always did.

### 🔧 Changed

- ✨ The preview and download controls on covers no longer fade in on hover: they rise from the bottom edge with a soft bounce, and drop back out of sight when the pointer leaves. Settings > Advanced > "Hover controls slide in" turns the movement off and brings the plain fade back.
- 🧹 The two artist separator boxes now share one row instead of taking a full-width box each for a single character.
- 🔲 The download and preview buttons carry a slightly heavier outline, and so does the divider between PREVIEW and DOWNLOAD, so they hold their edge over busy artwork.
- 💡 Hovering a download control now lights it up: the outline of the part under the pointer (just that half, on the PREVIEW | DOWNLOAD pills) turns bright and breathes slowly, and fades back out in place when you leave.
- 🌊 The launch screen opens more gently: the WAVES wordmark is larger, the version sits tucked under it instead of adrift below, and both fade up together rather than appearing all at once. The hand-over to the app now reads as two clean beats as well: the version empties out completely, and the wordmark starts zooming only once it has, instead of the tail of one running under the start of the other.
- 🎞️ Rows that scroll sideways (the Browse and My Tidal shelves, the folder tiles, the artist strip in search) now fade at their left and right edges, the same soft edge the top and bottom of a page already had, so covers slide out of frame instead of being cut off. The fade only appears on the side you have actually scrolled past: a row that fits on screen keeps both edges clean.

### 🐛 Fixed

- 👯 Browse no longer shows the same covers twice. TIDAL serves one set of releases under several headlines ("New Albums", "New releases for you" and "Suggested new albums for you" were the same albums three times), so a shelf whose items all appear in a larger one is now dropped and only the row carrying the most of them is shown. Shelves that merely share a few entries are untouched.
- 💬 Settings descriptions read properly again. Every comma in them was being shown as a semicolon ("16 Bit, 44,1 kHz" appeared as "16 Bit; 44,1 kHz"), and the artist separator fields advertised a default of "; " when they actually ship with ", ".
- 🧭 Opening an album or playlist you had visited earlier in the session now remembers where you came from. Before, Back skipped that spot (a playlist folder, a My Tidal shelf) and jumped to somewhere older, often Search.
- 🎯 Clicking an artist or album name while a search (or a pasted TIDAL link) was still resolving no longer yanks you to the search page when its results finally arrive: late results are dropped, your click wins.
- 🌊 The launch sequence stays fluid, and hands over to a finished page. When Browse's landing refreshed behind the opening water (its editorial and For You shelves change between sessions), the rebuild froze the animations for a beat; and the wordmark lifted on its own schedule, so a landing still assembling was watched dropping in shelf by shelf. The refresh now builds in the background, and the launch screen holds until the page behind it is complete.

## 🖱️ v0.1.11 (2026-07-21)

### ✨ Added

- 🖱️ The mouse "back" side button now navigates back, same as the Back bar and the macOS three-finger swipe ([issue #8](https://github.com/iamprivacy/Waves/issues/8)).

### 🐛 Fixed

- ✂️ A download whose final piece fails can no longer be saved short and reported as done. TIDAL delivers tracks in pieces, and on very short tracks the server lists one piece more than the audio actually has, so a failure on the last piece used to be waved through for every track. Waves now reads the track's manifest to tell the harmless extra piece apart from a real final piece, and a genuine failure there marks the download failed instead of leaving a truncated file.
- 🚀 Waves can no longer hang on "Signing in…" at launch. If an internal cache file had been damaged, the sign-in never finished: the startup screen sat there forever and you stayed signed out. An unreadable cache is now discarded and start-up carries on without it.
- 🔑 A network problem at launch no longer signs you out for good. If Waves could not reach TIDAL while restoring your saved sign-in, it deleted the saved credential, so the only way back was a full re-login. It now keeps the credential and simply reports you as signed out; retrying, or restarting once you are back online, restores the session. A real rejected or damaged sign-in is still cleared, as before.
- 💾 Your settings and saved sign-in are now written whole or not at all. A crash or power cut during a save could leave a half-written file, which meant corrupted settings or a lost sign-in on the next launch. Waves now writes to a temporary file and swaps it in, so what is on disk is always either the old version or the new one.
- ⬇️ An album or playlist where some tracks failed no longer reports a clean "Done". A 20-track album that lost one track rode its 19 successes to a green done and dropped the missing one silently. It now shows as failed and says "1 of 20 tracks failed"; retrying re-downloads only the tracks you are missing, so it is cheap.
- 🚨 A download of a partially owned album now reports a failure when none of its new tracks could be fetched (for example on an account without download entitlement). Before, the tracks skipped as already-in-your-library counted as successes, so the job could show a green "done" while every new track had silently failed. An album where everything is already owned still completes as a success.
- 🎚️ Changing the audio quality in Settings now applies to the very next download; previously new downloads kept the old quality until the app was restarted ([issue #9](https://github.com/iamprivacy/Waves/issues/9)).
- ↩️ Going Back from a playlist (or any long page) to Browse now returns you to the spot you left, instead of jumping to the top of the page.

## 🔎 v0.1.10 (2026-07-15)

### ✨ Added

- 🧹 Advanced settings gained two reset actions at the bottom of the section: "Reset all settings" puts every option back to its factory default (you stay signed in), and "Reset application" erases everything Waves has saved on this computer (settings, sign-in, caches, ownership history and logs, never your downloaded music) and closes the app so the next launch starts like a brand-new install. Both ask for confirmation before anything happens.

- 🪟 Waves now remembers its window size, position and maximized state, and restores them the next time you open it. If the monitor it was on is gone or its resolution changed, the window is nudged back onto a visible screen so it can never open off-screen. On a first launch, before anything has been remembered, the window opens centered at a 4:3 size instead of wherever the OS drops it.
- 🖱️ Clicking the blank space of a track row now goes where clicking the track title goes (the track's album page, or the video player), so most of the row is clickable while the artist and album links beneath the title still drill into their own pages.
- 🔎 Clicking or tabbing into the search box selects the whole current term, so you can start typing to replace it (no highlighting or backspacing first).

### 🔧 Changed

- 🌊 While a page loads, the finished page now fades in gently over the ambient water animation rather than snapping on in one hard paint. The "Reading the wire…" hint rides that same living water while it works.
- 🎚️ The mini player in the bottom bar now sits in the right corner while that corner is free, leaving the middle of the bar clear. If an update notice needs the corner, the player slides to the center in one smooth move and slides back when the corner frees up again.
- ⚡ The wave-logo box now carries an occasional lightning storm at rest: seven strikes spread across a slow 20-second loop, tall bolts framing the box at the left and right, smaller ones scattered between, and a big center strike that lights the whole box with a brief flash. Hovering the box still summons the full storm.
- 🕶️ The soft darkening at the top and bottom scroll edges now appears only while rows are actually being cut off there. At the top or bottom of a page it fully lifts, so artist artwork, heroes and the back bar are no longer dimmed when the page is not scrolled.
- 🧭 Collapsing an expanded section with SHOW LESS now brings you back to the top of that section (with a little breathing room above), instead of dropping you at whatever the bottom of the shorter page happens to be.
- 🔤 Track titles in track rows (search results, top tracks, album pages, recent tracks) are now slightly larger and a touch heavier than the artist and album line beneath them, so the title leads the row at a glance.
- 📂 The Browse… button next to folder and file settings lights up green while the field is still empty (it is the thing to click) and settles to a faded green once a value is set.
- ✳️ The SHOW ALL links under top tracks, search sections and the artist strip are now a soft mint green at rest, so it is clear at a glance that they can be clicked (they used to sit gray until hovered).
- 🔊 ReplayGain tags are now written by default, so players that support it can level volume across your library without changing the audio. This update switches it on for existing installs too; you can turn it back off any time under Settings > Advanced > Write ReplayGain tags. Tracks TIDAL never measured are left untagged instead of stamped with a wrong level, and gain is written in the standard "-7.36 dB" form.
- 🔎 Every section on the search page now shows just its first few results with a SHOW ALL beneath it, so the page reads as a quick overview instead of a long page you scroll past: albums, tracks, videos, playlists, and mixes each show their first 5, and artists sit in a single sideways-scrolling row. Whichever sections you open are remembered and stay open on your next search, per section, so you do not have to expand them again each time. Picking a single category from the filters still shows everything in it. Results collapsed behind a SHOW ALL do not download their covers until you expand them, so the art you can actually see loads sooner on a new search.

### 🐛 Fixed

- 🖼️ Cover art keeps loading and the app stays smooth to scroll while downloads run: progress updates no longer redraw every download control on the screen dozens of times a second.
- 📁 On macOS, a download folder on a NAS or external drive stays valid between launches instead of reading as unreachable until you re-pick the same folder. macOS grants that access when you pick the folder (usually silently, sometimes with a one-time prompt) and now remembers it.
- 🖱️ The mouse cursor works normally on the search page again: buttons show the pointing hand instead of the plain arrow. The focused search box was quietly overriding the cursor for the whole window.
- ⌨️ Clicking outside any text field now releases it, the blinking cursor and green outline go away, matching how the search box already behaved. Settings fields like the download folder path used to hold their outline until you clicked another field.
- 🏷️ The search category filters (All, Artists, Albums, and so on) stay put instead of fading out and back in on every search, and they appear as soon as results arrive instead of only after the result cards finish drawing.
- 🖼️ Artist artwork no longer flickers to gray boxes while you resize the window; covers hold their image steadily instead of reloading on every frame of the drag.
- 🎞️ Result rows no longer hold a stale look after switching tabs or changing the result filter; the subtle curve at the top and bottom edges now settles into place right away instead of only correcting once you scroll.
- 🪟 Resizing the window on the search page no longer stutters or jumps: the matching and similar artist cards now hold a fixed size, so a resize reveals more or fewer of them instead of rescaling every card on screen as you drag.
- 🖼️ Track rows in search results no longer show an occasional blank gray circle where the album cover should be. The small round covers now load the same reliable way as the rest of the app (with caching and a retry), instead of a one-shot fetch that could silently fail and leave the circle empty until you reopened the album.
- 🧭 Browse stays current while you keep it open. Its New, Top, and For You rows now refresh on a timer as well as when you return to the tab, so an app left running for days follows what TIDAL is featuring instead of staying pinned to whatever loaded when you first opened it.

## 🚀 v0.1.9 (2026-07-14)

### ✨ Added

- ⏳ Download buttons acknowledge the click instantly with an animated QUEUED state, then flip to the usual progress bar when the download starts.

### 🔧 Changed

- 🚀 Finished tracks land on network drives much faster: a few large writes instead of hundreds of tiny ones, with far less folder and bookkeeping chatter per album.
- 🧵 Downloads use fewer threads and less memory.
- 🟩 The playback ring around track art in search results uses the same square LED blocks as every other progress bar and stays inside the artwork tile.

### 🐛 Fixed

- 🧊 No more multi-second freezes while downloading to a network drive (macOS SMB shares especially): finished-track bookkeeping now runs fully in the background.
- 📡 A busy network share no longer trips the "Download folder isn't reachable" dialog over and over: busy is no longer mistaken for dead, and slow shares get more time to answer.
- 🔁 "Try again" on the unreachable-folder dialog retries every queued download, not just the most recent click.
- 📂 A brief network-share hiccup no longer fails a whole album: creating the destination folders now retries with backoff.
- 🔄 Quitting during a background update check no longer records a bogus "background worker crashed" error in the diagnostic log.
- 🖼️ Cover art no longer stalls on its loading placeholder or fails in batches while downloads are running.
- 🏷️ Downloaded badges stop re-checking the download drive while you scroll during a download; freshly finished tracks still update instantly.
- 📸 Two tracks finishing at the same moment can no longer trip a "File exists" error while writing the shared album cover to a network drive.

## 🌊 v0.1.8 (2026-07-13)

### ✨ Added

- 🌊 Waves now makes a splash on open (pun intended): a new launch sequence that also shows the version you are running.
- 📁 Path templates now show a live example: each "path & name" field in Settings → File organization displays the exact folders and file name a download would get, updating as you type. The example uses a built-in generic sample (Example Artist / Example Album), so it works before anything is downloaded; unknown `{tokens}` are highlighted so typos jump out.
- 🏷️ New "Want to know more about these paths and tags?" reference under Settings → File organization, below the path & name fields: every available `{token}`, grouped by category, with a short description, an example value, and a one-click copy button.

### 🔧 Changed

- 📜 Expanding an album now gently scrolls it up toward the top of the window, so the track list it reveals is on screen instead of below the fold. Rows already near the top stay where they are.
- ⬆️ A subtle TOP pill rides the top of any page you scroll down; one click glides you back to the top.
- 🎞️ Pages now scroll with more depth: rows fade in and out of frame at the top and bottom edges, with a subtle rolodex tilt as they cross, instead of being cut off hard at the chrome edge.
- 🗂️ The My Tidal tab now reopens in the category you left, exactly as you left it; pressing it again returns to Home (like Browse's second press).

### 🐛 Fixed

- 📰 The TIDAL Magazine tile no longer appears in Browse rows like Moods & Activities: it is editorial articles, so opening it always showed an empty page.
- ⚡ Expanding an album's track list is instant after the first time: track lists are now remembered for the session instead of re-fetched each time.
- 🏠 My Tidal opens instantly after launch: the Home shelves are remembered from your last session and shown immediately, then quietly refreshed in the background.
- 🌱 Home and the library lists stay current while the app runs: new favorites show up on their own, no restart needed.
- 📜 Scrolling or re-sorting the Playlists and Mixes tabs no longer re-downloads your entire collection for every page, so large collections stay snappy.
- 🔍 Search results no longer freeze the app while they appear: the cards are built in the background and the finished page appears all at once, same look as before.
- 🔁 Repeating a recent search shows its results instantly, popularity meters included.
- ▶️ Replaying a recent track or artist preview starts instantly instead of rebuilding the clip each time.
- 🎯 Going Back to an artist page now lands exactly where you left it: scroll position, expanded albums, expanded bio and top-tracks all come back, with no visible jump. Opening a different artist also starts at the top of the page instead of inheriting the previous page's scroll offset.
- 🏄 Switching to the Browse tab no longer stutters: the shelves are built in the background and the finished page appears all at once, same look as before.
- ⚡ Returning to Browse (and the My Tidal home) is instant: the cards stay alive while the tab is hidden, so switching back just shows them.
- 🖱️ Top-bar tabs (Browse, Search, My Tidal, Settings) now respond the instant you click: the tube starts expanding on the click itself with the static riding on top, and the outgoing tab collapses in half the time. Same look, no dead time.
- 📺 Video playback in installed builds now really selects a resolution: videos start at the best your connection and Video-quality setting allow, the quality menu works, and seeking jumps straight to the chosen spot. Video downloads get the same fix.

## 📦 v0.1.7 (2026-07-12)

### ✨ Added

- 🍺 Waves is now installable on macOS via Homebrew:

  ```bash
  brew tap iamprivacy/waves && brew install --cask waves
  ```

  Keeping it current is a `brew upgrade`, or just the usual Update & restart button in the app.

- 🐧 Linux releases now also ship as an AppImage: one file, no unzipping, no install step, just download and run. The built-in one-click updater works on it too, replacing the file in place.

### 🔧 Changed

- 📁 Waves settings now live where your system expects them: Application Support on macOS and AppData on Windows (Linux keeps ~/.config). Existing settings, login and history move over automatically the first time the new version starts; nothing needs to be set up again.
- 📦 Copies of Waves installed through a package manager (like the Homebrew tap) update through that package manager instead: the familiar Update & restart button simply runs its one-line upgrade for you, same one click, and the manager's records stay correct. Direct downloads keep the built-in updater, unchanged.

### 🐛 Fixed

- 🏷️ Album, playlist and mix DOWNLOADED badges now reflect what is actually on disk, not just the current session: an album downloaded on its own now shows DOWNLOADED the same as one downloaded as part of a full discography, and playlists and mixes pick up the badge too. Collapsed album rows and browse shelf cards get the same accurate badge as an opened page, learned locally the first time Waves sees that album, playlist or mix, so it never needs a network check to answer.

## 💾 v0.1.6 (2026-07-12)

### ✨ Added

- ⬇️ Waves now remembers what it has downloaded. Track and video download buttons show DOWNLOADED across sessions when the file from an earlier download still exists on disk, and clicking a DOWNLOADED button will not re-download the file. Album, artist, playlist and mix downloads skip the tracks you already have too (marked HAVE in the queue), fetching only what is missing. The check follows the real file: delete or move it and the item downloads again. Quality upgrades still work: raise the audio quality setting and copies below it show DOWNLOAD again, and downloading replaces the old file in place with the better one.

  An honest limitation for now: this only knows about downloads made from this version onward, so files downloaded before updating, or with other tools, are not detected. Proper library detection and management (recognizing music already in your folders, whatever put it there) is coming in a bigger future update, no ETA yet.

### 🐛 Fixed

- 📊 Download progress bars no longer flash or jump backward when a track finishes while others are still downloading or finalizing.
- 🖥️ Checking whether a track is already downloaded no longer risks freezing the app when the download folder sits on a network drive that has dropped or gone slow: the check now answers from a short‑lived cache and refreshes in the background, so the interface stays responsive either way.

## ⚡ v0.1.5 (2026-07-11)

<p align="center">
  <strong>🌊 If you enjoy Waves, a star on this repo goes a long way, and if you'd like to help me afford to keep developing it, consider donating.</strong>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/iamprivacy"><img src="https://img.shields.io/badge/-Buy%20me%20a%20coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

### 🔧 Changed

- 📋 The Completed section of the download queue now lists the most recently finished item first, oldest at the bottom.
- 🔍 Pressing Search puts the cursor in the search bar, ready to type. Any previous query is selected, so typing starts a fresh search.
- 🎤 Artist pages show the first 5 top tracks with a SHOW ALL link for the rest, and the Top tracks, Albums and EPs & Singles sections are now collapsible. A collapsed section stays collapsed on every artist page until you reopen it, so album hunters skip the top tracks for good.
- ✨ Download bars no longer freeze at 100% while the final steps run (merging, converting, tagging): the dots twinkle softly until the item is actually done. Applies to the queue rows, download buttons and the small hover-card bars alike.

### 🐛 Fixed

- 🖥️ Starting a download no longer spikes the CPU to 100% (most visible on Windows). TLS setup for the segment connections is now done once and shared, and at most 10 connections open at a time instead of up to 60 at once.
- 🎬 The connection check that picks the starting video quality no longer counts connection setup time as slowness, so slower machines get a more accurate (often higher) starting quality.
- ⚡ The Download button reacts instantly. The safety check that verifies the download folder is reachable used to run before anything appeared on screen, which could freeze the click for several seconds when the folder lives on a network drive. The queue row now appears immediately and the check runs in the background; an unreachable folder still shows the same warning with Try again.

## 🔄 v0.1.4 (2026-07-11)

<p align="center">
  <strong>🌊 If you enjoy Waves, a star on this repo goes a long way, and if you'd like to help me afford to keep developing it, consider donating.</strong>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/iamprivacy"><img src="https://img.shields.io/badge/-Buy%20me%20a%20coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

### ✨ Added

- 🔔 A new-release toast that carries the whole update. When the automatic update check (opt-in) finds a new version, a small notice appears at the bottom of the window and INSTALL runs everything right there: download, signature verification and staging with live progress, then a RESTART NOW prompt (CANCEL available mid-install, RETRY on failure). It stays up until you act on it or dismiss it, and returns at every launch until you do (per version). A manual check from Settings never toasts (you are already on the updater card), and the gold update notice in the status bar plus the full Settings updater card remain as before.
- 🛡️ Downloads now check for FFmpeg up front. Starting a download without FFmpeg used to quietly produce degraded files (FLAC left in its stream container, no video conversion, track lengths unrepaired so strict players show 0:00). The download is now held while a dialog explains the problem, with "Set up FFmpeg" jumping straight to the one-click install and "Continue anyway" available for those who want the files regardless (asked once per session).
- ▶️ Artist cards in My Tidal now carry the same compact preview player as the Browse cards, centered under the artist's name: one click plays that artist's top track (with the elapsed counter and STOP control), filling the blank strip at the bottom of each card.

### 🔧 Changed

- 🔍 The Search tab now remembers where you were. Coming back from My Tidal or Browse returns you to the exact page you left, artist page, expanded album, scroll position and all, instead of dropping you back on the results list. Pressing Search again while already on it starts a fresh, blank search, the same two-step behavior the Browse tab already had.
- 📊 Album, playlist, and discography progress bars now move continuously. They used to sit still and then jump each time a whole track finished; the bar (and the matching media buttons) now creeps along with the tracks that are currently downloading, and the "N/total tracks" count only ticks up when a track really completes.
- 🛠️ When FFmpeg is missing, Waves says so instead of quietly degrading. Without FFmpeg it cannot extract FLAC, convert video, or repair track length, so it now warns once per session, and it records which FFmpeg it used (managed, custom, system, or none) in your settings file so a pasted config shows whether FFmpeg was available. The FFmpeg path field itself is left untouched.
- 💡 The dot-matrix progress pill's status text now sits on a dark backing plate, so it stays readable as the lit cells fill in behind it (updater cards, FFmpeg installs, and the new update toast all share the fix).

### 🐛 Fixed

- 🔥 Downloads no longer peg the CPU or freeze the window. Every track segment was opening a brand-new encrypted connection (a fresh TLS handshake) instead of reusing one, so a high-resolution album fanned across many parallel connections became a storm of handshakes. Handshake crypto runs across all cores, so it could drive CPU to 100% and make the app unresponsive the moment a download started (worse the more cores a machine has). Segments now reuse pooled connections, which cuts the download CPU cost by roughly 16x and downloads faster, on any hardware and without lowering the parallelism.
- 🌡️ Starting an album download no longer causes a brief CPU spike. The connection pool that keeps downloads cheap was being rebuilt from scratch for every queued album, so each one began with a burst of encrypted-connection handshakes (CPU jumps to 100% for a moment, then settles). The warm pool is now shared across the whole session, so only the very first download pays that cost.
- 🎧 Downloaded tracks now carry their real length everywhere. Tracks delivered as segmented streams (most AAC and lossless files) were saved in a container whose header reported a length of zero, so strict players (for example Winamp) showed 0:00 and refused to play them, even though VLC played the same file fine. Waves now rebuilds the container after downloading so the correct duration is written, keeping the audio bit for bit identical (this needs FFmpeg).
- 💾 Downloads to a network drive or NAS no longer fail one by one after the drive drops off (for example when the laptop lid was closed). Waves now checks that the download folder really accepts writes before starting, and if the same share simply reconnected under a new name (macOS often remounts it with a "1" suffix) it follows the live mount automatically. If the folder is genuinely unreachable, the download is held and a dialog explains what happened, with "Try again" (after reconnecting) and "Choose a new location" actions, instead of a wall of silently failed tracks.
- 📂 Finished downloads now tuck themselves into the queue's Completed section even while the queue panel is closed. The 5-second tidy-up only ran while a row was on screen, so opening the queue after a big batch made every finished row fold away at once, in one distracting cascade. Rows you are watching still fade out gently; everything else is already in place when you look.
- 🪟 Windows: downloads no longer flash open a command-prompt window for every track. FLAC extraction and format conversion run ffmpeg as a child process, and the flag that keeps that process windowless was being discarded before the process started, so a console popped up (and vanished) for each one. It now runs fully hidden.

## 🔄 v0.1.3 (2026-07-10)

<p align="center">
  <strong>🌊 If you enjoy Waves, a star on this repo goes a long way, and if you'd like to help me afford to keep developing it, consider donating.</strong>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/iamprivacy"><img src="https://img.shields.io/badge/-Buy%20me%20a%20coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

### 🐛 Fixed

- 🔄 Browse now keeps up with TIDAL. The landing page (New tracks, New albums, Top playlists, and the rest) used to load once per session and then stay frozen, so "new" rows drifted days out of date, and scrolling deep into a row could surface newer tracks below older ones. Every return to the Browse tab now quietly re-checks the editorial pages and repaints only what actually changed, and an open row listing snaps to the fresh ordering too.

## 🩺 v0.1.2 (2026-07-09)

<p align="center">
  <strong>🌊 If you enjoy Waves, a star on this repo goes a long way, and if you'd like to help me afford to keep developing it, consider donating.</strong>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/iamprivacy"><img src="https://img.shields.io/badge/-Buy%20me%20a%20coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

### ✨ Added

- 🩺 A new Diagnostics section in Settings, built around a privacy-guarded logger: every line is scrubbed of identity information (username, file paths, network addresses, account details, tokens) the moment it's written, not filtered afterward, so nothing sensitive is ever on disk to begin with. Turn on "Verbose diagnostics", reproduce the problem, then click "Export report" for a single text file that's safe to attach to a public bug report. An optional switch also hides what you searched for and the names of tracks, albums and artists. Verbose mode also watches for interface freezes and records what the app was doing when one happened. See the [README](README.md#diagnostics) for how the guard works.
- 🩺 Waves now keeps a crash log. If the app ever crashes or freezes, the technical details land in `crash.log` inside the Waves config folder (`~/.config/Waves` on macOS and Linux, `%USERPROFILE%\.config\Waves` on Windows), and the bug report form explains where to find it. The log holds only version numbers and stack traces of the app's own code, never personal data.

### 🔧 Changed

- 🎛️ The FFmpeg card in Settings now mirrors the Updates card: status and actions on the left, and a new "Check for updates automatically" toggle (every launch or once a day) on the right. Like app updates, the automatic check is off by default, only notifies you, and sends none of your data.

### 🐛 Fixed

- 🎨 The Settings section icons now all share the same green. The FFmpeg section's icon still works as a status light (red when missing, yellow for a system copy), but a healthy managed install now reads as the standard accent instead of a slightly minty green that made it stand out.

- 🌊 A settings section with an odd number of on/off tiles no longer leaves a blank spot in the grid; the empty slot is now filled with a calm ASCII-wave tile in the Waves style.

- 🪟 The window can no longer be resized narrow enough to cut off the left side of the top bar. The minimum window width now follows what the top bar actually needs.

- 📥 Adding several artists to "download discography" at once no longer crashes or stalls the app. The release scans now run one after another instead of all at the same time, so you can queue as many artists as you like and they simply line up. Downloads themselves still run in parallel as before.

- 🖼️ Cover art the app has seen before now paints straight from the local cache on launch (the Browse landing page no longer flashes the loading placeholder while every cover is re-checked against the server).

## 🌊 v0.1.1 (2026-07-07)

<p align="center">
  <strong>🌊 If you enjoy Waves, a star on this repo goes a long way, and if you'd like to help me afford to keep developing it, consider donating.</strong>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/iamprivacy"><img src="https://img.shields.io/badge/-Buy%20me%20a%20coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

### ✨ Added

- 🏠 My Tidal opens on a new "Home" tab: a browse-style landing for your own account. A "Recently added" section previews your newest albums and tracks; clicking a card opens that album, and clicking a shelf heading ("Recent albums" or "Recent tracks") jumps to that tab sorted newest-first.
- ↕️ My Tidal can now be sorted (recently added, name, release date, or artist) with an ascending/descending toggle, the same control as the Search page.
- 👤 Opening an artist from inside My Tidal now shows an artist page scoped to your library: only the albums and tracks you have saved, not their whole catalog. A "View full artist page" link opens their complete catalog when you want it.
- 🖼️ The embedded cover art and the separate cover.jpg can now use different sizes. Open "Separate cover.jpg size" under Cover size in Settings, Metadata and artwork.
- 🎵 A separate cover.jpg can now be saved for single-track downloads too, not only full albums. Turn on "Also save for single tracks" under Save cover.jpg in Settings, Metadata and artwork (off by default, so nothing changes unless you ask for it).

### 🔧 Changed

- 🎛️ The FFmpeg download progress (in the setup pop-up and in Settings) now uses the same LED dot-matrix progress bar as the in-app updater.
- 🟩 The LED cells across the app (the popularity meter, the download and playback progress bars, and the FFmpeg and updater bars) now render as sharp squares instead of slightly rounded blocks.
- 🏷️ The "Clean album-artist tag" setting is now "Clean Album Artist", with a shorter description that fits its tile.
- 🗂️ My Tidal shows artists as a compact card grid instead of tall rows, so more fit on screen at once.
- 📁 Waves no longer starts with a default download folder. New installs pick a folder before the first download, with a prompt that links straight to the setting. Anyone who already has a folder set (including the previous default) keeps it. Users still on that old default are asked, before the download runs, whether to keep it or choose a new location: keeping it continues the download and settles the question, while choosing a new location holds the download so they can set a folder they can find, then start it again.

### 🐛 Fixed

- 🔁 A rare server response (an empty but otherwise successful segment) can no longer make a download re-fetch the same track over and over without end. Each part is now downloaded once, and the progress bar still settles at 100%.
- ⚡ A download no longer drives high CPU usage. The animated LED progress fills (on the download button, the queue rows, and the FFmpeg and updater bars) were redrawing the whole window on every screen refresh while they were active, which could push a CPU core to full load for the length of a download. They now animate on a shared lower-rate timer, so they look the same while using a small fraction of the CPU.
- ✅ A download that writes no file (for example on an account without an active TIDAL subscription, where playback is refused) now correctly shows as failed with a retry option, instead of incorrectly showing as downloaded.
- 🎨 The FFmpeg card's "Check for updates" button now uses the standard green button style instead of a gray outline, and "Remove" now uses the red danger style, matching buttons everywhere else in the app.
- 🌊 My Tidal no longer flashes a placeholder when you open it. It keeps the shelves it has already loaded and shows them instantly on return, and while a category is still loading (or is genuinely empty) the pane simply shows the ambient wave background, with no card or glyph that appears for a beat and fades away.
- 🎯 Opening a track's album no longer scrolls the page down to the track; it now lands already positioned on it, with no visible jump.

## 🚀 v0.1.0 (2026-07-06)

<p align="center">
  <strong>🌊 If you enjoy Waves, a star on this repo goes a long way, and if you'd like to help me afford to keep developing it, consider donating.</strong>
</p>

<p align="center">
  <a href="https://www.buymeacoffee.com/iamprivacy"><img src="https://img.shields.io/badge/-Buy%20me%20a%20coffee-ffdd00?style=flat&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

First public release of Waves: a native desktop app for saving music from your own TIDAL account for offline listening, built on the Tidal-DL-NG engine (actively maintained as Tidaler) with a from-scratch Qt Quick interface.

### ✨ Added

- 🖥️ A native dark "console" UI (PySide6 / Qt Quick): no web view, no Electron.
- 🧭 Browse: TIDAL's editorial front page (New Arrivals, TIDAL Rising, genres, moods, decades) rendered art-first, with hover Preview / Download controls and quality badges throughout.
- 🔍 Search-first navigation: one field searches artists, albums, tracks, videos, playlists, and mixes, and resolves pasted tidal.com links directly.
- ▶️ Full seekable track previews streamed from your own account, with a now-playing bar that follows you across views.
- 🎬 A built-in video player with seek, keyboard controls, and a per-video quality picker (up to 1080p) that can switch resolution mid-stream.
- 🎤 Artist pages (bio, discography, EPs and singles, top tracks) with one-click whole-artist saving: per-source toggles, most-complete-edition selection, and features/compilations limited to the artist's own tracks.
- 🧩 "Best of both" album merging: when editions differ in tracks and quality, the download takes each song at its best, matched by ISRC first, otherwise only on an identical title and near-identical length.
- 📚 A Plex-friendly library layout by default (Artist/[Year] Album/...), a clean album-artist tagging mode, and an explicit/clean version preference.
- ❤️ My TIDAL: favorite albums, tracks, artists, videos, playlists, and mixes with smooth virtualized scrolling.
- 📥 A grouped download queue (Completed / Downloading / Queued) with live per-track progress and per-album / per-artist roll-ups.
- 🛠️ One-click managed FFmpeg: Waves downloads a checksum-verified build for your OS and CPU, with a color-coded status light in Settings.
- 🔄 Opt-in in-app updates: signed releases (Ed25519, fail-closed verification) installed from Settings with a one-click restart. Update checks are off by default and send no user data.
- 💾 Persistent page and artwork caches so previously seen pages render instantly, even on a fresh launch.

### 🐛 Fixed

- 🪟 FFmpeg jobs on Windows (FLAC extraction, video conversion, previews) run fully hidden, with no console windows stealing focus mid-download.
- ⚛️ Interrupted downloads can no longer leave a half-written file in the library: finished files are swapped into place atomically.
- 🛑 Downloads stop instantly on cancel or quit instead of waiting on a network read.
