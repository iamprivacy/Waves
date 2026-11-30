"""The shared-profile judge: which releases on one TIDAL profile the library's
artist owns, and when a profile holds enough other artists to set the rest
apart."""

from __future__ import annotations

from waves import release_ties as rt

PID = "100"


def _row(i, title, copy="(C) 2020 Home Label", upc="", artists=None, tracks=1):
    return {
        "id": str(i),
        "title": title,
        "copyright": copy,
        "upc": upc,
        "tracks": tracks,
        "artists": artists if artists is not None else [{"id": PID, "name": "Band"}],
    }


LIB = {"albums": ["First Record", "Second Record"], "tracks": []}


def _shared_rows():
    rows = [
        _row(1, "First Record"),
        _row(2, "Second Record"),
        _row(3, "New Single"),  # tied by copyright
        _row(
            4, "Duet", copy="(C) 2021 Elsewhere", artists=[{"id": PID, "name": "Band"}, {"id": "7", "name": "Friend"}]
        ),
    ]
    rows[1]["artists"] = [{"id": PID, "name": "Band"}, {"id": "7", "name": "Friend"}]
    for i in range(5, 11):
        rows.append(_row(i, f"Stranger {i}", copy=f"2024 Other Label {i}"))
    return rows


def test_copyright_lines_meet_across_marks_and_years():
    assert rt.norm_copyright("(C) 2020 Jim Ward") == rt.norm_copyright("℗ 2022 Jim Ward") == "jim ward"
    assert rt.norm_copyright("") == ""


def test_a_profile_with_many_untied_releases_is_shared():
    v = rt.judge(PID, "Band", _shared_rows(), LIB)
    assert v.shared
    assert v.apart == frozenset(str(i) for i in range(5, 11))


def test_pinned_by_upc_with_leading_zeros():
    rows = _shared_rows()
    rows[0]["title"] = "Unknown Title"
    rows[0]["upc"] = "00012345"
    v = rt.judge(PID, "Band", rows, LIB, upcs=["12345"])
    assert v.shared and "1" not in v.apart


def test_credit_ignores_the_profile_itself_and_various_artists():
    rows = _shared_rows()
    rows[1]["artists"] = [{"id": PID, "name": "Band"}, {"id": "2935", "name": "Various Artists"}]
    rows[3]["artists"] = [{"id": "2935", "name": "Various Artists"}]
    v = rt.judge(PID, "Band", rows, LIB)
    assert "4" in v.apart


def test_a_clean_profile_with_a_few_untied_releases_stays_clean():
    rows = [_row(i, f"Record {i}") for i in range(20)]
    rows += [_row(100 + i, f"Odd {i}", copy=f"x {i}") for i in range(5)]
    lib = {"albums": ["Record 0", "Record 1"], "tracks": []}
    v = rt.judge(PID, "Band", rows, lib)
    assert v.state == "clean" and not v.apart


def test_too_few_untied_releases_is_not_shared():
    rows = _shared_rows()[:7]  # 3 strangers
    assert rt.judge(PID, "Band", rows, LIB).state == "clean"


def test_one_pinned_release_decides_nothing():
    lib = {"albums": ["First Record"], "tracks": []}
    assert rt.judge(PID, "Band", _shared_rows(), lib).state == "unknown"


def test_self_titled_albums_pin_nothing():
    lib = {"albums": ["Band", "First Record"], "tracks": []}
    rows = _shared_rows()
    rows[1]["title"] = "Band"
    assert rt.judge(PID, "Band", rows, lib).state == "unknown"


def test_rows_without_copyright_wait():
    rows = _shared_rows()
    for r in rows[2:5]:
        r["copyright"] = ""
    assert rt.judge(PID, "Band", rows, LIB).state == "unknown"


def test_ties_survive_a_round_trip_and_judge_a_new_release():
    v = rt.judge(PID, "Band", _shared_rows(), LIB)
    ties = rt.Ties.from_json(v.ties.to_json())
    assert ties == v.ties
    assert ties.keeps(_row(50, "Brand New"))
    assert ties.keeps(_row(51, "Collab", copy="zzz", artists=[{"id": "7", "name": "Friend"}]))
    assert not ties.keeps(_row(52, "Unrelated", copy="2026 Someone Else"))
    assert rt.Ties.from_json("not json") is None


def test_the_signature_changes_with_the_verdict():
    a = rt.judge(PID, "Band", _shared_rows(), LIB)
    b = rt.judge(PID, "Band", _shared_rows()[:9], LIB)
    assert a.sig != b.sig
    assert a.sig == rt.judge(PID, "Band", _shared_rows(), LIB).sig


def test_copyright_lines_in_any_script_keep_their_letters():
    assert rt.norm_copyright("℗ 2020 Студия Союз") == "студия союз"
    assert rt.norm_copyright("(P) 2019 ソニー・ミュージック") == rt.norm_copyright("℗ 2021 ソニー・ミュージック") != ""
    assert rt.norm_copyright("© 2021 Beyoncé Music") == rt.norm_copyright("(C) 2021 Beyonce Music")
    assert rt.norm_copyright("℗ 2020") == ""
    # Kana voicing marks are letters: two labels apart by one never tie.
    assert rt.norm_copyright("℗ 2020 ガレージ") != rt.norm_copyright("℗ 2020 カレージ")
    assert rt.norm_copyright("℗ 2020 ガレージ") == rt.norm_copyright("(P) 2021 ガレージ")


def test_a_profile_on_one_non_latin_label_is_clean():
    copy = "℗ 2020 Студия Союз"
    lib = {"albums": ["Первый", "Второй"], "tracks": []}
    rows = [_row(1, "Первый", copy=copy), _row(2, "Второй", copy=copy)]
    rows += [_row(i, f"Песня {i}", copy=f"℗ {2020 + i} Студия Союз") for i in range(3, 7)]
    v = rt.judge(PID, "Группа", rows, lib)
    assert v.state == "clean" and not v.apart


def test_lines_with_only_marks_and_years_count_as_no_line():
    rows = _shared_rows()
    for r in rows[2:]:
        r["copyright"] = "℗ 2024"
    v = rt.judge(PID, "Band", rows, LIB)
    assert v.state == "unknown" and not v.apart


def test_one_album_in_two_editions_pins_once():
    lib = {"albums": ["First Record"], "tracks": []}
    rows = [_row(1, "First Record"), _row(2, "First Record (Deluxe Edition)")]
    rows += [_row(i, f"Stranger {i}", copy=f"2024 Other Label {i}") for i in range(3, 9)]
    v = rt.judge(PID, "Band", rows, lib)
    assert v.state == "unknown" and not v.apart


def test_a_pin_with_no_title_counts_as_no_album():
    rows = _shared_rows()
    rows[1]["title"] = ""
    rows[1]["upc"] = "555"
    v = rt.judge(PID, "Band", rows, {"albums": ["First Record"], "tracks": []}, upcs=["555"])
    assert v.state == "unknown" and not v.apart


# ----- a copyright line that is only the profile's own name -----------------
#
# Self-released artists sign their releases with their own name, and so does
# every other artist of that name on the profile.


def _own_rows(single_copy="2022 Band", single_upc="859700000003"):
    rows = [
        _row(1, "First Record", copy="2015 Home Label", upc="859700000001", tracks=9),
        _row(2, "Second Record", copy="2012 Band", upc="859700000002", tracks=6),
        _row(3, "Own Single", copy=single_copy, upc=single_upc),
    ]
    rows += [_row(10 + i, f"Namesake {i}", copy="Band", upc=f"88819300000{i}") for i in range(4)]
    return rows


def test_a_namesake_signing_with_the_shared_name_is_set_apart():
    v = rt.judge(PID, "Band", _own_rows(), LIB)
    assert v.shared and v.apart == frozenset({"10", "11", "12", "13"})
    # Judged the same on arrival, from the stored ties.
    ties = rt.Ties.from_json(v.ties.to_json())
    assert ties == v.ties
    assert not ties.keeps(_row(60, "Namesake Next", copy="Band", upc="711200000009"))
    assert ties.keeps(_row(61, "Own Next", copy="2027 Band", upc="199900000009"))


def test_the_artists_own_name_line_is_kept_by_its_style_or_its_barcode_family():
    by_style = rt.judge(PID, "Band", _own_rows("2027 Band", "199900000003"), LIB)
    by_family = rt.judge(PID, "Band", _own_rows("Band", "859700000003"), LIB)
    neither = rt.judge(PID, "Band", _own_rows("Band", "199900000003"), LIB)
    assert "3" not in by_style.apart and "3" not in by_family.apart
    assert "3" in neither.apart


def test_singles_vouch_for_the_name_line_when_the_library_holds_no_album():
    rows = _own_rows()
    for r in rows[:2]:
        r["tracks"] = 1
    v = rt.judge(PID, "Band", rows, LIB)
    assert v.shared and "3" not in v.apart and "10" in v.apart
    # With an album there, a single's own style stops vouching.
    rows[0]["tracks"] = 9
    rows[1]["copyright"] = "Band"  # the pinned single is undated, like the namesakes
    rows[1]["upc"] = "506300000002"
    v = rt.judge(PID, "Band", rows, LIB)
    assert {"10", "11", "12", "13"} <= v.apart


def test_a_self_titled_album_the_library_cannot_pin_vouches_for_no_name_line():
    # The known limit: nothing pinned carries the name line, so it ties nothing.
    lib = {"albums": ["Band", "First Record", "Second Record"], "tracks": []}
    rows = [
        _row(1, "First Record", copy="2015 Home Label", upc="859700000001", tracks=9),
        _row(2, "Second Record", copy="2016 Home Label", upc="859700000002", tracks=8),
        _row(3, "Band", copy="2012 Band", upc="859700000003", tracks=6),
        _row(4, "Own Single", copy="2027 Band", upc="859700000004"),
    ]
    rows += [_row(10 + i, f"Namesake {i}", copy="Band", upc=f"88819300000{i}") for i in range(3)]
    v = rt.judge(PID, "Band", rows, lib)
    assert v.shared and "4" in v.apart


def test_ties_stored_before_the_name_line_rule_still_load():
    old = '{"profile_id": "100", "albums": ["first record"], "upcs": [], "copies": ["band"], "credits": []}'
    ties = rt.Ties.from_json(old)
    assert ties.name_line == "" and ties.vouched == frozenset()
    assert ties.keeps(_row(70, "Anything", copy="Band", upc="711200000001"))


# ----- what MusicBrainz lists for the artist ---------------------------------


def _three_label_rows():
    rows = [_row(i, f"Album {i}", copy=f"2010 Label {i}", tracks=10) for i in (1, 2, 3)]
    rows += [_row(i, f"Later {i}", copy=f"2020 Label {i}") for i in range(4, 12)]
    return rows


THREE = {"albums": ["Album 1", "Album 2", "Album 3"], "tracks": []}


def test_a_few_albums_of_an_artist_on_many_labels_read_shared_without_more_evidence():
    assert rt.judge(PID, "Band", _three_label_rows(), THREE).shared


def test_musicbrainz_vouches_once_it_agrees_with_the_library():
    rows = _three_label_rows()
    everything = [r["id"] for r in rows]
    v = rt.judge(PID, "Band", rows, THREE, mb_ids=everything)
    assert v.state == "clean" and not v.apart
    # It lists the later releases but none of the library's albums: another
    # artist of the name, for all the judge can tell.
    assert rt.judge(PID, "Band", rows, THREE, mb_ids=everything[3:]).shared
    assert rt.judge(PID, "Band", rows, THREE, mb_ids=["1", *everything[3:]]).shared


def test_a_release_musicbrainz_vouches_for_ties_others_and_stays_kept():
    rows = _three_label_rows() + [_row(20 + i, f"Stranger {i}", copy=f"2024 Far {i}") for i in range(8)]
    rows.append(_row(40, "Unlisted", copy="2021 Label 4"))  # on a vouched release's label
    v = rt.judge(PID, "Band", rows, THREE, mb_ids=[r["id"] for r in rows[:11]])
    assert v.shared and v.apart == frozenset(str(20 + i) for i in range(8))
    ties = rt.Ties.from_json(v.ties.to_json())
    assert ties.keeps(rows[5]) and ties.keeps(_row(41, "Next", copy="2027 Label 9"))
    assert not ties.keeps(_row(42, "Other", copy="2027 Far 3x"))


# ----- how many untied releases it takes --------------------------------------


def _mixed(total):
    rows = [_row(1, "First Record", tracks=9), _row(2, "Second Record", tracks=9)]
    rows += [_row(100 + i, f"Stranger {i}", copy=f"2024 Other Label {i}") for i in range(4)]
    rows += [_row(200 + i, f"Single {i}") for i in range(total - len(rows))]
    return rows


def test_a_shared_profile_stays_shared_below_the_share_it_took_to_become_one():
    assert rt.judge(PID, "Band", _mixed(13), LIB).shared  # 31%
    assert rt.judge(PID, "Band", _mixed(16), LIB).state == "clean"  # 25%
    assert rt.judge(PID, "Band", _mixed(16), LIB, was_shared=True).shared
    assert rt.judge(PID, "Band", _mixed(17), LIB, was_shared=True).state == "clean"  # under 25%


def test_a_library_with_a_few_of_the_albums_decides_nothing():
    rows = _three_label_rows() + [
        _row(50 + i, f"Unowned Album {i}", copy=f"2005 Label {50 + i}", tracks=12) for i in range(4)
    ]
    assert rt.judge(PID, "Band", rows, THREE).state == "unknown"  # 3 of 7 albums
    # Half of them is enough, MusicBrainz does not count toward it, and a
    # standing verdict is not dropped for it.
    assert rt.judge(PID, "Band", rows[:-1], THREE).shared
    assert rt.judge(PID, "Band", rows, THREE, mb_ids=[r["id"] for r in rows]).state == "unknown"
    assert rt.judge(PID, "Band", rows, THREE, was_shared=True).shared


def test_guest_spots_on_other_artists_releases_do_not_make_a_profile_shared():
    # A single-artist profile full of features: each carries its lead's line.
    rows = [_row(1, "First Record", tracks=9), _row(2, "Second Record", tracks=9), _row(3, "Own Single")]
    rows += [
        _row(
            10 + i, f"Feature {i}", copy=f"2024 Lead Label {i}", artists=[{"id": f"9{i}", "name": "Lead"}, {"id": PID}]
        )
        for i in range(6)
    ]
    assert rt.judge(PID, "Band", rows, LIB).state == "clean"
    assert rt.judge(PID, "Band", rows, LIB, was_shared=True).state == "clean"
    # A namesake's own releases lead with the profile, so they still count.
    rows += [_row(30 + i, f"Stranger {i}", copy=f"2023 Far {i}") for i in range(2)]
    v = rt.judge(PID, "Band", rows, LIB)
    assert v.shared and {"10", "30", "31"} <= v.apart


def test_a_held_self_released_single_vouches_for_its_barcode_family_beside_label_albums():
    # An artist who left a label to self-release: the library holds the label
    # albums and one of the self-released singles, by barcode.
    lib = {"albums": ["Album 1", "Album 2", "Album 3"], "tracks": []}
    rows = [_row(i, f"Album {i}", copy=f"{2014 + i} Home Label", upc=f"060250000000{i}", tracks=10) for i in (1, 2, 3)]
    rows.append(_row(4, "Own Single", copy="2022 Band", upc="195000000004"))
    rows += [_row(10 + i, f"Own Later {i}", copy="2023 Band", upc=f"19500000001{i}") for i in range(5)]
    assert rt.judge(PID, "Band", rows, lib, upcs=["195000000004"]).state == "clean"


def test_a_generic_or_self_titled_release_musicbrainz_lists_vouches_for_nothing():
    rows = _three_label_rows()
    # A stranger's "Live" album matched to the artist's undated "Live" group,
    # signed with the stranger's label, which signs five more of its releases.
    rows += [_row(60, "Live", copy="2003 Far Records", tracks=10), _row(61, "Band", copy="2004 Far Records", tracks=10)]
    rows += [_row(70 + i, f"Far {i}", copy="2003 Far Records") for i in range(5)]
    v = rt.judge(PID, "Band", rows, THREE, mb_ids=["1", "2", "3", "60", "61", *(str(i) for i in range(4, 12))])
    assert v.shared and {"60", "61", "70"} <= v.apart
