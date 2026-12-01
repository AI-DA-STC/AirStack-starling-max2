"""3-D Isaac Lab clips of picked games (``scripts/ste_clips3d_picks.py``) on a fake pick file with tiny synthetic
trajectories (the viz/replay3d format, as an L2.10 reader writes them). The Isaac render is the VID-1 renderer with the
stand-in Isaac of ``tests/test_make_ste_3d.py``; the encode is real (ffmpeg), on a small frame.

Checked: the clip names, the tick stride of the holds (the pick file's, or --stride-holds), the captions (size, Guard
script v Strike script, outcome, game, "observed in the training simulator", the playback speed), one render launch per
arena, MP4 + GIF per camera and the README, the refusals before Isaac starts (exit 2), --plan-only writes nothing, and
nothing is written outside --out. CPU only."""
import argparse
import hashlib
import json
import sys

import numpy as np
import pytest

from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN
from svg_training.viz import replay3d as r3
from svg_training.viz.starling_look import SETTINGS_FILE

from _ste_tools import SCRIPTS
from test_make_ste_3d import FakeIsaac, m3

sys.path.insert(0, str(SCRIPTS))
import ste_clips3d_picks as cli  # noqa: E402
import ste_l5_clips3d as l5  # noqa: E402


@pytest.fixture(scope="module")
def small_settings(tmp_path_factory):
    """configs/ste_video.toml at 320 x 180 (the encode's speed in tests; every other value as it is)."""
    p = tmp_path_factory.mktemp("video") / "ste_video.toml"
    text = SETTINGS_FILE.read_text()
    assert "resolution = [1280, 720]" in text
    p.write_text(text.replace("resolution = [1280, 720]", "resolution = [320, 180]"))
    return str(p)


@pytest.fixture
def fake_render(monkeypatch):
    """The render stage on the VID-1 renderer with the stand-in Isaac (no preflight, no child process)."""
    calls = []

    def render(out, work, trajectories, settings):
        calls.append([str(p) for p in trajectories])
        a = argparse.Namespace(work=str(work), settings=settings, stills=False, replay=[str(p) for p in trajectories],
                               arena_frame=None, encode=False, smoke=False)
        return m3.render(a, FakeIsaac())
    monkeypatch.setattr(cli, "render_stage", render)
    return calls


def _tree(folder):
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def _save(root, rel, guards, strikes, outcome, end, guard, strike, game, tier=2):
    """A tiny game in the viz/replay3d format at <root>/<rel>.npz (+ .json), meta as an L2.10 reader writes it."""
    m, t = guards + strikes, end + 1
    pos = np.zeros((t, m, 3), np.float32)
    pos[:, :, 2] = 1.2
    pos[:, :, 0] = np.linspace(-2, 2, m)[None]
    pos[:, guards:, 1] = np.linspace(2.5, 0.0, t)[:, None]
    alive = np.ones((t, m), bool)
    if outcome == GUARD_WIN:
        alive[t // 2:, 0] = False                       # one trade: a Guard and a Strike drone out
        alive[t // 2:, guards] = False
    tr = r3.Trajectory(pos, np.zeros((t, m), np.float32), alive, guards, strikes, 3.25, 0.25, (0.5, 1.8),
                       np.zeros(2), 1.6, 1.15, outcome, end,
                       {"size": f"{guards}v{strikes}", "guard": guard, "strike": strike, "game": game, "tier": tier,
                        "batch": f"main_{guards}v{strikes}"})
    return r3.save_trajectory(root / rel, tr)


def _picks(root, stride=4, hold_end=40):
    """Three picks in two arenas (2v1 and 3v2), relative npz paths as in the L2.10 pick file."""
    rows = [("2v1", "hold", "guard_mirror_z", "strike_late_low", 0, "runs/t2_2v1/trajectories/c03/g0000", 2, 1,
             GUARD_WIN, hold_end),
            ("2v1", "reach", "guard_mirror", "strike_high", 0, "runs/t2_2v1/trajectories/c06/g0000", 2, 1,
             STRIKE_WIN, 9),
            ("3v2", "reach", "guard_field_z", "strike_straight", 3, "runs/t2_3v2/trajectories/c00/g0003", 3, 2,
             STRIKE_WIN, 13)]
    trajs = []
    for size, outcome, guard, strike, game, rel, g, s, code, end in rows:
        _save(root, rel, g, s, code, end, guard, strike, game)
        trajs.append({"size": size, "outcome": outcome, "guard": guard, "strike": strike, "game": game,
                      "npz": rel + ".npz"})
    pick = root / "runs" / "read" / "pick3d.json"
    pick.parent.mkdir(parents=True, exist_ok=True)
    pick.write_text(json.dumps({"what": "test picks", "tick_stride": stride, "trajectories": trajs}, indent=1))
    return pick


STEMS = ["2v1_hold_guard_mirror_z_v_strike_late_low_g0", "2v1_reach_guard_mirror_v_strike_high_g0",
         "3v2_reach_guard_field_z_v_strike_straight_g3"]


def test_frame_ticks_keep_the_first_and_last_tick():
    assert cli.frame_ticks(40, 4) == list(range(0, 41, 4))
    assert cli.frame_ticks(10, 4) == [0, 4, 8, 10]
    assert cli.frame_ticks(5, 1) == [0, 1, 2, 3, 4, 5]
    assert len(cli.frame_ticks(2400, 4)) == 601


def test_plan_only_names_strides_captions_and_writes_nothing(tmp_path, monkeypatch, capsys, fake_render):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    before = _tree(tmp_path)
    out = tmp_path / "clips"
    assert cli.main(["--picks", str(pick), "--out", str(out), "--plan-only"]) == 0
    assert _tree(tmp_path) == before and not out.exists() and fake_render == []
    text = capsys.readouterr().out
    for stem in STEMS:
        assert stem in text
    assert "ask --gpu-h" in text
    p = cli.plan(cli.load_picks(pick, tmp_path), None, str(SETTINGS_FILE))
    hold, reach, reach3 = p["entries"]
    assert [e["stem"] for e in p["entries"]] == STEMS
    assert (hold["stride"], hold["frames"], hold["end_tick"]) == (4, 11, 40)
    assert (reach["stride"], reach["frames"]) == (1, 10)
    assert hold["speed_x"] == 2.0 and reach["speed_x"] == 0.5          # settings speed 0.5 x the stride
    for e, size, guard, strike, outcome, game in ((hold, "2v1", "guard_mirror_z", "strike_late_low", "hold", 0),
                                                  (reach3, "3v2", "guard_field_z", "strike_straight", "reach", 3)):
        c = e["caption"]
        assert c.startswith(f"{size}, {guard} v {strike}, {outcome}, game {game}:") and len(c) <= 400
        assert "observed in the training simulator" in c
    assert "2x real time" in hold["caption"] and "every 4th tick" in hold["caption"]
    assert "0.5x real time" in reach["caption"] and "every" not in reach["caption"]
    assert len(p["groups"]) == 2                                       # 2v1 and 3v2: two arenas, two Isaac launches
    p2 = cli.plan(cli.load_picks(pick, tmp_path), 2, str(SETTINGS_FILE))
    assert p2["entries"][0]["stride"] == 2 and "1x real time" in p2["entries"][0]["caption"]
    assert p2["entries"][1]["stride"] == 1                             # --stride-holds leaves the reaches alone


def test_estimate_scales_with_frames_and_launches(tmp_path):
    pick = _picks(tmp_path)
    p = cli.plan(cli.load_picks(pick, tmp_path), None, str(SETTINGS_FILE))
    e = p["estimate"]
    frames = sum(x["frames"] for x in p["entries"])
    hold = r3.hold_frames(2.0, r3.playback_fps(0.5))
    want = (l5.FIXED_S * 2 + 2 * (l5.RENDER_S_PER_TICK_CAMERA * frames + l5.RENDER_S_PER_GAME_CAMERA * 3)
            + 2 * l5.ENCODE_S_PER_FRAME * (frames + hold * 3))
    assert e["frames_to_render"] == frames and e["render_launches"] == 2
    assert e["expected_s"] == pytest.approx(want, abs=0.1)
    assert e["ask_gpu_h"] == float(np.ceil(l5.ASK_MARGIN * want / 3600 * 100) / 100)
    longer = cli.plan(cli.load_picks(_picks(tmp_path, hold_end=400), tmp_path), None, str(SETTINGS_FILE))
    assert longer["estimate"]["frames_to_render"] > frames and longer["estimate"]["ask_gpu_h"] >= e["ask_gpu_h"]


def _edit(pick, fn):
    d = json.loads(pick.read_text())
    fn(d)
    pick.write_text(json.dumps(d))


@pytest.mark.parametrize("case", ["missing_npz", "missing_json", "drone_count", "outcome", "game", "no_stride",
                                  "bad_json", "no_trajectories", "duplicate"])
def test_refusals_exit_2_before_isaac_and_write_nothing(tmp_path, monkeypatch, fake_render, case):
    pick = _picks(tmp_path)
    if case == "missing_npz":
        _edit(pick, lambda d: d["trajectories"][1].update(npz="runs/t2_2v1/trajectories/c06/g0009.npz"))
    elif case == "missing_json":
        (tmp_path / "runs/t2_3v2/trajectories/c00/g0003.json").unlink()
    elif case == "drone_count":                       # the pick says 3v2, the file holds a 2v1 game
        _edit(pick, lambda d: d["trajectories"][0].update(size="3v2"))
    elif case == "outcome":
        _edit(pick, lambda d: d["trajectories"][0].update(outcome="reach"))
    elif case == "game":
        _edit(pick, lambda d: d["trajectories"][2].update(game=4))
    elif case == "no_stride":
        _edit(pick, lambda d: d.pop("tick_stride"))
    elif case == "bad_json":
        pick.write_text("{not json")
    elif case == "no_trajectories":
        _edit(pick, lambda d: d.update(trajectories=[]))
    elif case == "duplicate":
        _edit(pick, lambda d: d["trajectories"].append(dict(d["trajectories"][0])))
    monkeypatch.chdir(tmp_path)
    before = _tree(tmp_path)
    out = tmp_path / "clips"
    for extra in (["--plan-only"], []):
        assert cli.main(["--picks", str(pick), "--out", str(out), *extra]) == cli.EXIT_REFUSED
    assert fake_render == [] and not out.exists() and _tree(tmp_path) == before


def test_bad_stride_holds_is_refused(tmp_path, monkeypatch, fake_render):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["--picks", str(pick), "--out", "clips", "--stride-holds", "0"]) == cli.EXIT_REFUSED
    assert fake_render == [] and not (tmp_path / "clips").exists()


def test_clips_named_encoded_and_listed_inside_out_only(tmp_path, monkeypatch, fake_render, small_settings):
    import imageio.v2 as imageio
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    before = _tree(tmp_path)
    out = tmp_path / "clips"
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", small_settings]) == 0
    after = _tree(tmp_path)
    assert {k: v for k, v in after.items() if not k.startswith("clips/")} == before   # nothing outside --out
    assert len(fake_render) == 2 and sorted(len(c) for c in fake_render) == [1, 2]   # one launch per arena
    rep = json.loads((out / cli.MANIFEST).read_text())
    assert rep["complete"] is True and rep["clips_made"] == 12 and rep["clip_failures"] == []
    readme = (out / "README.md").read_text()
    hold_frames = r3.hold_frames(2.0, r3.playback_fps(0.5))
    for e in rep["entries"]:
        for cam in ("top", "3d"):
            for ext in ("mp4", "gif"):
                name = f"{e['stem']}_{cam}.{ext}"
                assert (out / name).is_file() and name in readme
            f = e["files"][cam]
            assert sum(1 for _ in imageio.get_reader(str(out / f["mp4"]))) == e["frames"] + hold_frames
            assert f["mp4_speed_x"] == e["speed_x"]
            assert f"{f['gif']['speed_x']:g}x real time" in f["gif"]["caption"]
    hold = rep["entries"][0]
    t = r3.load_trajectory(out / hold["frames_file"])
    assert t.end_step == hold["frames"] - 1 == 10 and t.meta["tick_stride"] == 4 and t.meta["end_tick"] == 40
    assert "observed in the training simulator" in readme and "2x real time" in readme
    # a finished --out is not drawn over
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", small_settings]) == 2
    assert len(fake_render) == 2


def test_a_failed_render_stops_with_its_code_and_leaves_the_manifest_incomplete(tmp_path, monkeypatch, small_settings):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "render_stage", lambda out, work, trajectories, settings: cli.EXIT_GPU_BUSY)
    assert cli.main(["--picks", str(pick), "--out", "clips", "--settings", small_settings]) == cli.EXIT_GPU_BUSY
    rep = json.loads((tmp_path / "clips" / cli.MANIFEST).read_text())
    assert rep["complete"] is False and rep["render"][0]["exit"] == cli.EXIT_GPU_BUSY
