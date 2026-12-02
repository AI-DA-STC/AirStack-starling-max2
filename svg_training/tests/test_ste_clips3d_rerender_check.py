"""HG-I build step 2b, B-V2 (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 6 "V-rerender" and 7 step 2b,
FROZEN at 344907a6): the check of a re-render of the 2 Dec 3-D clips against their committed record. Per game the
re-render's ``clips3d_picks.json`` entry against the committed one: the same stem, outcome, end tick and result line;
each real-time MP4 (one per camera) recorded and on disk, with end tick + 1 game frames and the 40 end-hold frames at
20 frames/s, in its record and in the decoded file. A game that fails is not committed (its files are not listed);
exit 6 when any game fails, 2 for a refused input. CPU only: tiny MP4s written by the merged encoder (B-V1)."""
import json
import sys

import numpy as np
import pytest

from _ste_tools import ROOT, SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_clips3d_rerender_check as chk  # noqa: E402
import ste_l5_clips3d as l5  # noqa: E402

CAMS = ("top", "3d")
L210 = ROOT / "records" / "evidence" / "2026-12-02_ste_l210" / "clips3d" / "clips3d_picks.json"
L29 = ROOT / "records" / "evidence" / "2026-12-02_ste_l29" / "clips3d" / "clips3d_picks.json"
REACH = {"stem": "4v3_reach_guard_x_v_strike_y_g0", "size": "4v3", "outcome": "reach", "guard": "guard_x",
         "strike": "strike_y", "game": 0, "end_tick": 9, "result": "Strike team reaches the zone at 0.5 s"}
HOLD2 = {"stem": "2v1_reach_guard_x_v_strike_y_g3", "size": "2v1", "outcome": "reach", "guard": "guard_x",
         "strike": "strike_y", "game": 3, "end_tick": 5, "result": "Strike team reaches the zone at 0.2 s"}


def _mp4(path, game_frames: int, hold: int = 40, fps: int = 20):
    """A 16 x 16 MP4 through the merged encoder (``stream_mp4``): ``game_frames`` distinct frames, the last held."""
    def frames():
        for k in range(game_frames):
            yield k, np.full((16, 16, 3), (7 * k) % 256, dtype=np.uint8)
    l5.stream_mp4(frames, path, fps, hold, 45.0)
    return path


def committed(tmp_path, entries=(REACH, HOLD2), name="committed.json"):
    doc = {"what": "a committed 3-D clip record (test)", "complete": True,
           "entries": [{**e, "files": {c: {"mp4": f"{e['stem']}_{c}.mp4"} for c in CAMS}} for e in entries]}
    path = tmp_path / name
    path.write_text(json.dumps(doc))
    return path


def rerender(tmp_path, entries=(REACH, HOLD2), change=None, frames=None, hold=40, fps=20, make=True):
    """A re-render folder as ``ste_clips3d_picks.py`` writes it with [realtime] on: per entry the real-time record and
    per camera the real-time file's record and the file (``frames``: the file's game frames, default end tick + 1)."""
    out = tmp_path / "rerender"
    out.mkdir(exist_ok=True)
    rt = {"on": True, "fps": 20, "max_mb": 45.0, "speed_x": 1.0, "end_hold_s": 2.0, "end_hold_frames": 40}
    es = []
    for e in entries:
        ticks = e["end_tick"] + 1
        rec = l5.realtime_frames(ticks, rt)
        files = {}
        for c in CAMS:
            name = l5.realtime_name(e["stem"], c)
            if make:
                _mp4(out / name, ticks if frames is None else frames, hold, fps)
                (out / f"{e['stem']}_{c}.mp4").write_bytes(b"2x clip (not checked)")
            files[c] = {"mp4": f"{e['stem']}_{c}.mp4", "realtime": {"file": name, "mb": 0.01, "crf": 23, **rec,
                                                                    "speed_x": 1.0, "caption": "x"}}
        es.append({**e, "realtime": {"files": {c: l5.realtime_name(e["stem"], c) for c in CAMS}, **rec},
                   "files": files})
    doc = {"what": "a re-render (test)", "realtime": rt, "entries": es, "complete": True}
    if change:
        change(doc)
    (out / "clips3d_picks.json").write_text(json.dumps(doc))
    return out


def run(out, *committed_files, extra=()):
    argv = ["--rerender", str(out)]
    for c in committed_files:
        argv += ["--committed", str(c)]
    return chk.main([*argv, *extra])


def report(out):
    return json.loads((out / chk.REPORT).read_text())


# ================================================================================================ pass
def test_equal_records_pass_and_list_the_files_to_commit(tmp_path):
    out = rerender(tmp_path)
    assert run(out, committed(tmp_path)) == 0
    r = report(out)
    assert r["complete"] and r["pass"] == [REACH["stem"], HOLD2["stem"]] and r["fail"] == []
    g = r["games"][0]
    assert g["status"] == "PASS" and g["reasons"] == []
    assert f"{REACH['stem']}_top_realtime.mp4" in g["commit_files"] and f"{REACH['stem']}_3d.mp4" in g["commit_files"]
    assert g["realtime"]["top"] == {"game_frames": 10, "end_hold_frames": 40, "fps": 20, "decoded_frames": 50}


def test_a_full_hold_passes_2401_game_frames_and_40_held(tmp_path):
    hold = {**REACH, "stem": "4v3_hold_guard_x_v_strike_y_g7", "outcome": "hold", "end_tick": 2400,
            "result": "Guard team holds: 0-for-0 tags, 4 Guards left"}
    out = rerender(tmp_path, entries=(hold,))
    assert run(out, committed(tmp_path, entries=(hold,))) == 0
    assert report(out)["games"][0]["realtime"]["3d"]["decoded_frames"] == 2441


def test_the_expected_frames_come_from_the_video_settings():
    """20 frames/s (one per 0.05 s tick) and the 2 s end hold (40 frames), configs/ste_video.toml [realtime]."""
    assert chk.expected(ROOT / "configs" / "ste_video.toml") == {"fps": 20, "end_hold_frames": 40}


# ================================================================================================ fail
@pytest.mark.parametrize("field, value, word", [
    ("outcome", "hold", "outcome"), ("end_tick", 10, "end tick"), ("result", "Strike team reaches the zone at 9.9 s",
                                                                    "result"),
    ("stem", "4v3_reach_guard_x_v_strike_y_g1", "no committed record")])
def test_each_field_changed_alone_fails(tmp_path, field, value, word):
    def change(doc):
        doc["entries"][0][field] = value
    out = rerender(tmp_path, change=change)
    assert run(out, committed(tmp_path)) == 6
    r = report(out)
    g = r["games"][0]
    assert g["status"] == "FAIL" and any(word in x for x in g["reasons"]), g["reasons"]
    assert g["commit_files"] == []
    assert r["pass"] == [HOLD2["stem"]]                       # the other game is judged on its own


def test_a_missing_real_time_file_fails(tmp_path):
    out = rerender(tmp_path)
    (out / l5.realtime_name(REACH["stem"], "3d")).unlink()
    assert run(out, committed(tmp_path)) == 6
    assert any("missing" in x for x in report(out)["games"][0]["reasons"])


def test_a_real_time_error_or_no_real_time_record_fails(tmp_path):
    def err(doc):
        f = doc["entries"][0]["files"]["top"]
        del f["realtime"]
        f["realtime_error"] = "RuntimeError('over the cap')"
    out = rerender(tmp_path, change=err)
    assert run(out, committed(tmp_path)) == 6
    assert any("over the cap" in x for x in report(out)["games"][0]["reasons"])

    def none(doc):
        del doc["entries"][1]["realtime"]
    out = rerender(tmp_path, change=none)
    assert run(out, committed(tmp_path)) == 6
    assert any("real-time" in x for x in report(out)["games"][1]["reasons"])


@pytest.mark.parametrize("kw, word", [({"frames": 9}, "decoded"), ({"hold": 39}, "decoded"), ({"fps": 10}, "fps")])
def test_a_file_with_other_frames_or_rate_fails_though_its_record_says_right(tmp_path, kw, word):
    out = rerender(tmp_path, **kw)
    assert run(out, committed(tmp_path)) == 6
    assert any(word in x for x in report(out)["games"][0]["reasons"]), report(out)["games"][0]["reasons"]


@pytest.mark.parametrize("key, value", [("game_frames", 9), ("end_hold_frames", 0), ("fps", 30)])
def test_a_record_with_other_frame_counts_fails(tmp_path, key, value):
    def change(doc):
        doc["entries"][0]["files"]["top"]["realtime"][key] = value
    out = rerender(tmp_path, change=change)
    assert run(out, committed(tmp_path)) == 6
    assert any(key in x for x in report(out)["games"][0]["reasons"])


def test_an_entry_error_fails(tmp_path):
    def change(doc):
        doc["entries"][0]["error"] = "ValueError('no trajectory')"
    out = rerender(tmp_path, change=change)
    assert run(out, committed(tmp_path)) == 6


# ================================================================================================ refusals and --only
def test_refusals_write_nothing(tmp_path, capsys):
    c = committed(tmp_path)
    assert run(tmp_path / "none", c) == 2                                     # no re-render folder
    out = rerender(tmp_path, change=lambda d: d.update(complete=False))
    assert run(out, c) == 2                                                   # an unfinished re-render
    assert not (out / chk.REPORT).exists()
    out = rerender(tmp_path)
    assert run(out, tmp_path / "missing.json") == 2                           # no committed record
    assert run(out, c, extra=["--only", "4v3_hold_nothing_g9"]) == 2         # a stem the re-render does not hold
    assert not (out / chk.REPORT).exists()
    assert "refused" in capsys.readouterr().err


def test_only_checks_the_named_games(tmp_path):
    def change(doc):
        doc["entries"][1]["result"] = "other"
    out = rerender(tmp_path, change=change)
    assert run(out, committed(tmp_path), extra=["--only", REACH["stem"]]) == 0
    assert report(out)["pass"] == [REACH["stem"]] and len(report(out)["games"]) == 1


def test_two_committed_records_and_a_conflicting_stem(tmp_path):
    a = committed(tmp_path, entries=(REACH,), name="a.json")
    b = committed(tmp_path, entries=(HOLD2,), name="b.json")
    out = rerender(tmp_path)
    assert run(out, a, b) == 0
    bad = committed(tmp_path, entries=({**REACH, "end_tick": 11},), name="c.json")
    assert run(out, a, bad) == 2                                              # one stem, two different records


# ================================================================================================ the 2 Dec records
def test_the_four_games_of_the_freeze_note_are_in_the_committed_records():
    """Lead's freeze note (b): the four 3-D clips R73 (b) names; their committed outcome, end tick and expected
    real-time game frames (end tick + 1)."""
    rec = chk.committed_entries([L210, L29])
    want = {"2v1_hold_guard_mirror_z_v_strike_late_low_g0": ("hold", 2400),
            "4v3_hold_guard_field_z_v_strike_straight_g1": ("hold", 2400),
            "4v3_hold_guard_mark_edge_z_v_strike_straight_g7": ("hold", 2400),
            "4v3_reach_guard_mark_edge_z_v_strike_straight_g0": ("reach", 59)}
    for stem, (outcome, end) in want.items():
        assert (rec[stem]["outcome"], rec[stem]["end_tick"]) == (outcome, end)
        assert rec[stem]["result"]
    assert [rec[s]["end_tick"] + 1 for s in want] == [2401, 2401, 2401, 60]
    assert chk.FREEZE_NOTE_STEMS == list(want)


def test_the_report_says_which_freeze_note_games_were_checked(tmp_path):
    """QC (minor): the check does not require all four games of the freeze note (HG-I.7 renders them in two jobs), so
    its report states, per freeze-note stem, PASS, FAIL or not in this re-render."""
    named = {**REACH, "stem": chk.FREEZE_NOTE_STEMS[3]}
    failed = {**HOLD2, "stem": chk.FREEZE_NOTE_STEMS[0]}

    def change(doc):
        doc["entries"][1]["result"] = "other"
    out = rerender(tmp_path, entries=(named, failed), change=change)
    assert run(out, committed(tmp_path, entries=(named, failed))) == 6
    assert report(out)["freeze_note"] == {chk.FREEZE_NOTE_STEMS[0]: "FAIL", chk.FREEZE_NOTE_STEMS[1]: chk.NOT_CHECKED,
                                          chk.FREEZE_NOTE_STEMS[2]: chk.NOT_CHECKED, chk.FREEZE_NOTE_STEMS[3]: "PASS"}
    other = tmp_path / "other"
    other.mkdir()
    out2 = rerender(other, entries=(REACH,))                                 # no freeze-note game in it
    assert run(out2, committed(other, entries=(REACH,))) == 0
    assert set(report(out2)["freeze_note"].values()) == {chk.NOT_CHECKED}
