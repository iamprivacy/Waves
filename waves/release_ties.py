"""Which releases on a shared TIDAL profile belong to the library's artist.

Some TIDAL artist profiles hold several unrelated artists with the same name:
every release there carries the same artist id, so the follow alone cannot
tell them apart. The library pins some of the releases (its UPCs and its
album titles); a release is tied to those when it carries the same copyright
line or shares a co-credited artist with one of them. On a profile where many
releases stay untied, the untied ones are set apart: kept, but out of the
feed, notifications and downloads.

Three things keep that honest:

* A copyright line that is only the profile's own name ("2012 Some Band") is
  what a self-released artist signs with, and what every other artist of that
  name signs with too. It ties a release only when the release also shares a
  barcode family, or the way the line is written (with a year or without),
  with an album or EP the library holds there (or a barcode family with a
  held release signed that way). The style is one bit: a namesake writing
  the line the same way as the library's artist still ties.
* A library that holds a few albums of an artist who changed labels pins too
  little to tie the rest, so a profile is judged only while the library holds
  half the albums on it. The releases MusicBrainz lists for the artist vouch
  as well, once MusicBrainz and the library agree on who the artist is
  (never a generic or self-titled one, matched by its title alone).
* The profile's guest spots on other artists' releases carry those artists'
  lines, so a profile is judged shared only when the releases it leads are
  untied too.

Pure: no Qt, no tidalapi, no logging. Rows are stored release rows (``id``,
``title``, ``copyright``, ``upc``, ``tracks``, ``artists`` as ``[{id, name},
...]``).

Measured on 25 live profiles (11-22-2026): on clean profiles the two tie rules
leave at most 10% of releases untied (5 of 52); on a shared profile 60% (21 of
35). Measured again on 26 (11-29-2026), with only three albums of each clean
profile in the library: 49% of them read shared before the albums-held rule,
2.5% with it, 0.2% with what MusicBrainz lists as well. On one full library
(679 follows, 11-29-2026) the margin at MIN_UNTIED_SHARE is under one release
on both sides: two single-artist profiles sit at 28% and 29% untied, the
profile that prompted the name-line rule at 31% (8 of 26).
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field

from .artist_import import library_albums, title_key, weak_title

# A profile counts as shared only with this many pinned releases (the
# library must vouch for it), this many untied ones, and this share untied.
MIN_PINNED = 2
MIN_UNTIED = 4
MIN_UNTIED_SHARE = 0.30
# A profile already judged shared stays shared down to this share, so one new
# release of the library's artist does not bring the others' back. Kept close
# to the entry bar: a profile flagged by mistake hides real releases, so it
# must clear after a few of them, not dozens.
STAY_UNTIED_SHARE = 0.25
# The profile's guest spots on other artists' releases carry those artists'
# lines and credits, so they stay untied on a profile that is only theirs. A
# profile is judged shared only when this share of the releases it leads is
# untied too (single-artist profiles reach 5% on 11-29-2026, shared ones 25%).
LEAD_UNTIED_SHARE = 0.20
# A release with this many tracks counts as an album here. The library's
# albums vouch for how its artist signs and distributes a self-release (its
# singles do only when it holds nothing bigger there), and a profile is judged
# shared only while the library holds this share of the albums on it: a
# library with a few of an artist's albums pins too little for its silence
# about the rest to mean anything.
ALBUM_TRACKS = 4
MIN_ALBUMS_HELD = 0.5
# Rows stored before copyright was kept carry none; the profile is judged
# only once most rows carry one, so an old row never reads as untied.
MIN_COPYRIGHT_SHARE = 0.80
# TIDAL's Various Artists profile ties nothing.
VARIOUS_IDS = frozenset({"2935"})
_VARIOUS_NAMES = frozenset({"various artists", "various"})
_YEAR = re.compile(r"\b(19|20)\d\d\b")


def norm_copyright(line: str) -> str:
    """A copyright line with its marks, years and punctuation dropped, so
    "(C) 2020 Jim Ward" and "℗ 2022 Jim Ward" meet. Letters of every script
    stay (a Cyrillic or Japanese label line ties like a Latin one); accents
    go, so "Beyoncé" and "Beyonce" meet."""
    t = unicodedata.normalize("NFKD", line or "")
    # Kana voicing marks (U+3099/U+309A) are part of the letter, not an accent.
    t = "".join(ch for ch in t if not unicodedata.combining(ch) or ch in "\u3099\u309a")
    t = unicodedata.normalize("NFC", t).lower()
    t = re.sub(r"[℗©]|\(p\)|\(c\)|\bp\b|\bc\b", " ", t)
    t = _YEAR.sub(" ", t)
    t = re.sub(r"[\W_]+", " ", t)
    return " ".join(t.split())


def norm_upc(upc) -> str:
    return str(upc or "").strip().lstrip("0")


def _family(upc) -> str:
    """A barcode's leading digits: releases put out through one label or
    distributor mostly share them."""
    return norm_upc(upc)[:4]


def _dated(line) -> bool:
    """Whether a copyright line is written with a year."""
    return bool(_YEAR.search(str(line or "")))


def _credits(row: dict, profile_id: str) -> set[str]:
    out = set()
    for a in row.get("artists") or []:
        aid = str((a or {}).get("id") or "")
        name = str((a or {}).get("name") or "").strip().lower()
        if aid and aid != profile_id and aid not in VARIOUS_IDS and name not in _VARIOUS_NAMES:
            out.add(aid)
    return out


def _leads(row: dict, profile_id: str) -> bool:
    """Whether the profile is the release's first credited artist (a row
    with no credits counts as its own)."""
    artists = row.get("artists") or []
    return not artists or str((artists[0] or {}).get("id") or "") == profile_id


@dataclass(frozen=True)
class Ties:
    """What ties a release to the library's artist on one profile."""

    profile_id: str
    albums: frozenset = field(default_factory=frozenset)
    upcs: frozenset = field(default_factory=frozenset)
    copies: frozenset = field(default_factory=frozenset)
    credits: frozenset = field(default_factory=frozenset)
    # The profile's own name as a copyright line ("" in ties stored before
    # the rule, or for a name with no letters left: every line ties as it
    # did), and what a release signed with it must share with the library's
    # albums: a barcode family, or a style.
    name_line: str = ""
    families: frozenset = field(default_factory=frozenset)
    styles: frozenset = field(default_factory=frozenset)
    # The releases MusicBrainz lists for the library's artist.
    vouched: frozenset = field(default_factory=frozenset)

    def pins(self, row: dict) -> bool:
        upc = norm_upc(row.get("upc"))
        if bool(upc and upc in self.upcs) or title_key(str(row.get("title") or "")) in self.albums:
            return True
        return str(row.get("id") or "") in self.vouched

    def keeps(self, row: dict) -> bool:
        """Pinned by the library or MusicBrainz, or tied to such a release."""
        if self.pins(row):
            return True
        copy = norm_copyright(str(row.get("copyright") or ""))
        if copy and copy in self.copies and (copy != self.name_line or self._signs_alike(row)):
            return True
        return bool(_credits(row, self.profile_id) & self.credits)

    def _signs_alike(self, row: dict) -> bool:
        return _family(row.get("upc")) in self.families or _dated(row.get("copyright")) in self.styles

    def to_json(self) -> str:
        return json.dumps(
            {
                "profile_id": self.profile_id,
                "albums": sorted(self.albums),
                "upcs": sorted(self.upcs),
                "copies": sorted(self.copies),
                "credits": sorted(self.credits),
                "name_line": self.name_line,
                "families": sorted(self.families),
                "styles": sorted(self.styles),
                "vouched": sorted(self.vouched),
            },
            sort_keys=True,
        )

    @classmethod
    def from_json(cls, text: str) -> Ties | None:
        try:
            d = json.loads(text or "")
        except ValueError:
            return None
        if not isinstance(d, dict) or not d.get("profile_id"):
            return None
        return cls(
            str(d["profile_id"]),
            frozenset(d.get("albums") or ()),
            frozenset(d.get("upcs") or ()),
            frozenset(d.get("copies") or ()),
            frozenset(d.get("credits") or ()),
            str(d.get("name_line") or ""),
            frozenset(d.get("families") or ()),
            frozenset(bool(x) for x in d.get("styles") or ()),
            frozenset(str(x) for x in d.get("vouched") or ()),
        )


@dataclass(frozen=True)
class Verdict:
    """``state`` is ``shared``, ``clean`` or ``unknown`` (too little to judge
    yet). ``apart`` is the release ids set apart (empty unless shared)."""

    state: str
    apart: frozenset
    ties: Ties | None
    sig: str

    @property
    def shared(self) -> bool:
        return self.state == "shared"


def _sig(state: str, apart, ties: Ties | None) -> str:
    h = hashlib.blake2b(digest_size=8)
    h.update(state.encode())
    h.update(json.dumps(sorted(apart)).encode())
    h.update((ties.to_json() if ties else "").encode())
    return h.hexdigest()


def judge(
    profile_id: str, name: str, rows: list[dict], library: dict, upcs=(), mb_ids=(), was_shared: bool = False
) -> Verdict:
    """Judge one followed profile from its stored rows and what the library
    holds under ``name`` (``{"albums": [...], "tracks": [...]}``, as
    ``artist_import.library_albums`` reads it) and the library's UPCs under
    that name. ``mb_ids`` is the rows MusicBrainz lists for the follow's
    artist; ``was_shared`` whether the profile stands judged shared."""
    pid = str(profile_id)
    albums, _songs, weak = library_albums(name, library or {})
    base = Ties(pid, frozenset(k for k in albums if k not in weak), frozenset(norm_upc(u) for u in upcs if norm_upc(u)))
    rows = [r for r in rows if str(r.get("id") or "")]
    if not rows:
        return Verdict("unknown", frozenset(), None, _sig("unknown", (), None))
    pinned = [r for r in rows if base.pins(r)]
    # One album in two editions (standard and deluxe) is one voucher.
    pinned_albums = {title_key(str(r.get("title") or "")) for r in pinned}
    pinned_albums.discard("")  # a pin with no title names no album
    # A line with nothing left once its marks and years go ("℗ 2020") can
    # tie nothing, so it counts as no line.
    with_copy = sum(1 for r in rows if norm_copyright(str(r.get("copyright") or "")))
    if len(pinned_albums) < MIN_PINNED or with_copy < MIN_COPYRIGHT_SHARE * len(rows):
        return Verdict("unknown", frozenset(), None, _sig("unknown", (), None))
    there = [r for r in rows if int(r.get("tracks") or 0) >= ALBUM_TRACKS]
    held = [r for r in there if base.pins(r)]
    # A standing verdict is not dropped for the albums the others put out.
    if not was_shared and len(held) < MIN_ALBUMS_HELD * len(there):
        return Verdict("unknown", frozenset(), None, _sig("unknown", (), None))
    name_line = norm_copyright(name)
    vouchers = held or pinned
    signed = [r for r in pinned if norm_copyright(str(r.get("copyright") or "")) == name_line]
    # A held single signed with the name vouches for its barcode family even
    # beside label albums (an artist who left a label to self-release), but
    # not for its style: two styles are too few to take from a single.
    families = frozenset(_family(r.get("upc")) for r in [*vouchers, *signed]) - {""}
    styles = frozenset(_dated(r.get("copyright")) for r in signed if r in vouchers)
    # MusicBrainz vouches only once it lists the library's own albums too:
    # on a shared profile it may have resolved the follow to another artist.
    listed = {str(i) for i in mb_ids}
    agreed = {title_key(str(r.get("title") or "")) for r in pinned if str(r["id"]) in listed} - {""}
    # A generic or self-titled release is matched by its title alone, so it
    # may be a namesake's: it vouches for nothing, as on the library's side.
    vouched = frozenset(
        str(r["id"])
        for r in rows
        if str(r["id"]) in listed and not base.pins(r) and not weak_title(str(r.get("title") or ""), name)
    )
    if len(agreed) < MIN_PINNED:
        vouched = frozenset()
    sources = [r for r in rows if base.pins(r) or str(r["id"]) in vouched]
    copies = {norm_copyright(str(r.get("copyright") or "")) for r in sources} - {""}
    cocredits: set[str] = set()
    for r in sources:
        cocredits |= _credits(r, pid)
    ties = Ties(
        pid, base.albums, base.upcs, frozenset(copies), frozenset(cocredits), name_line, families, styles, vouched
    )
    untied = frozenset(str(r["id"]) for r in rows if not ties.keeps(r))
    bar = STAY_UNTIED_SHARE if was_shared else MIN_UNTIED_SHARE
    lead = [str(r["id"]) for r in rows if _leads(r, pid)]
    lead_untied = sum(1 for i in lead if i in untied)
    if (
        len(untied) >= MIN_UNTIED
        and len(untied) >= bar * len(rows)
        and lead_untied
        and lead_untied >= LEAD_UNTIED_SHARE * len(lead)
    ):
        return Verdict("shared", untied, ties, _sig("shared", untied, ties))
    return Verdict("clean", frozenset(), None, _sig("clean", (), None))
