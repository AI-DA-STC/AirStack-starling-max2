"""3-D Isaac Lab clips of picked games (``scripts/ste_clips3d_picks.py``) on a fake pick file with tiny synthetic
trajectories (the viz/replay3d format, as an L2.10 reader writes them). The Isaac render is the VID-1 renderer with the
stand-in Isaac of ``tests/test_make_ste_3d.py``; the encode is real (ffmpeg), on a small frame.

Checked: the clip names, the tick stride of the holds (the pick file's, or --stride-holds), the captions (size, Guard
script v Strike script, outcome, game, "observed in the training simulator", the playback speed), one render launch per
arena, MP4 + GIF per camera and the README, the refusals before Isaac starts (exit 2), --plan-only writes nothing, and
nothing is written outside --out. Owner ruling R73(b): per camera a real-time MP4 of the full game (every tick one
distinct frame at 20 frames/s, then the result's last frame held [realtime] end_hold_s, the caption says "real time
(1x)" and the hold), listed by --plan-only, its frames in the ask; [realtime] on = false leaves today's clips. --only
draws named games of a pick file. The ask of scripts/ste_l29_clips.py counts the real-time MP4s. The side camera (owner
request, 2 Dec 2026: clips that show height): the default cameras and files are unchanged (top and 3d, the render
called as before); ``--cameras top,3d,side`` adds the side view's MP4, GIF and real-time MP4 per game (height guides
burnt in), --plan-only lists them, the ask grows by a third; an unknown camera is refused. CPU only."""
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


def _realtime_off(text: str) -> str:
    assert text.count("\non = true ") == 1
    return text.replace("\non = true ", "\non = false ")


@pytest.fixture(scope="module")
def off_settings(tmp_path_factory, small_settings):
    """small_settings with [realtime] on = false (today's clips only)."""
    p = tmp_path_factory.mktemp("video_off") / "ste_video.toml"
    p.write_text(_realtime_off(open(small_settings).read()))
    return str(p)


class _Calls(list):
    """The render calls (lists of trajectories); ``.render.kwargs``: the keyword arguments of each call."""


@pytest.fixture
def fake_render(monkeypatch):
    """The render stage on the VID-1 renderer with the stand-in Isaac (no preflight, no child process)."""
    calls = _Calls()

    def render(out, work, trajectories, settings, **kw):
        calls.append([str(p) for p in trajectories])
        cams = kw.get("cameras")
        a = argparse.Namespace(work=str(work), settings=settings, stills=False, replay=[str(p) for p in trajectories],
                               arena_frame=None, encode=False, smoke=False,
                               **({"cameras": ",".join(cams)} if cams is not None else {}))
        render.kwargs.append(kw)
        return m3.render(a, FakeIsaac())
    render.kwargs = []
    calls.render = render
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


def test_estimate_scales_with_frames_and_launches(tmp_path, off_settings):
    """[realtime] off: today's ask (every stride-th tick of a hold drawn, no real-time encode)."""
    pick = _picks(tmp_path)
    p = cli.plan(cli.load_picks(pick, tmp_path), None, off_settings)
    e = p["estimate"]
    frames = sum(x["frames"] for x in p["entries"])
    hold = r3.hold_frames(2.0, r3.playback_fps(0.5))
    want = (l5.FIXED_S * 2 + 2 * (l5.RENDER_S_PER_TICK_CAMERA * frames + l5.RENDER_S_PER_GAME_CAMERA * 3)
            + 2 * l5.ENCODE_S_PER_FRAME * (frames + hold * 3))
    assert e["frames_to_render"] == frames and e["render_launches"] == 2
    assert e["expected_s"] == pytest.approx(want, abs=0.1)
    assert e["ask_gpu_h"] == float(np.ceil(l5.ASK_MARGIN * want / 3600 * 100) / 100)
    assert e["realtime_frames_to_encode"] == 0 and all("realtime" not in x for x in p["entries"])
    longer = cli.plan(cli.load_picks(_picks(tmp_path, hold_end=400), tmp_path), None, off_settings)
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
    assert hold["frames"] == 11 and hold["render_frames"] == 41                # the 2x MP4 keeps every 4th tick
    assert t.end_step == 40 and t.meta["tick_stride"] == 1 and t.meta["end_tick"] == 40   # Isaac draws every tick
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


# ========================================================================================= real time (R73(b))
def _meta(path):
    import imageio.v2 as imageio
    r = imageio.get_reader(str(path))
    try:
        return r.get_meta_data(), sum(1 for _ in r)
    finally:
        r.close()


def _spy_realtime(monkeypatch):
    """Wrap l5.encode_realtime: per file the frame indices it is fed and whether each frame differs from the one
    before (before the encode: no codec noise)."""
    seen, real = {}, l5.encode_realtime

    def spy(frames_fn, path, rt, ticks, caption):
        ks, new, prev = [], [], None
        for k, img in frames_fn():
            ks.append(k)
            new.append(prev is None or not np.array_equal(img, prev))
            prev = img
        seen[path.name] = {"ticks": ks, "new": new}
        return real(frames_fn, path, rt, ticks, caption)
    monkeypatch.setattr(l5, "encode_realtime", spy)
    return seen


def _held_result(path, game_frames, hold):
    """The decoded file: the game's frames, then the last one (the result banner) held ``hold`` frames."""
    import imageio.v2 as imageio
    r = imageio.get_reader(str(path))
    try:
        f = [np.asarray(x, np.float32) for x in r]
    finally:
        r.close()
    assert len(f) == game_frames + hold
    last = f[game_frames - 1]
    assert np.abs(last - f[game_frames - 2]).mean() > 1.0                    # the banner arrives on the last tick
    assert max(np.abs(x - last).mean() for x in f[game_frames:]) < 1.0       # and stays for the hold


def test_plan_lists_the_realtime_files_and_draws_every_tick(tmp_path, monkeypatch, capsys, fake_render):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    before = _tree(tmp_path)
    assert cli.main(["--picks", str(pick), "--out", "clips", "--plan-only"]) == 0
    assert _tree(tmp_path) == before and fake_render == []
    text = capsys.readouterr().out
    p = cli.plan(cli.load_picks(pick, tmp_path), None, str(SETTINGS_FILE))
    assert p["realtime"] == {"on": True, "fps": 20, "max_mb": 45.0, "speed_x": 1.0, "end_hold_s": 2.0,
                             "end_hold_frames": 40}
    for e in p["entries"]:
        rt = e["realtime"]
        assert rt["files"] == {cam: f"{e['stem']}_{cam}_realtime.mp4" for cam in ("top", "3d")}
        for name in rt["files"].values():
            assert name in text
        assert rt["game_frames"] == e["end_tick"] + 1 == e["render_frames"] and e["render_stride"] == 1
        assert rt["end_hold_frames"] == 40 and rt["frames"] == rt["game_frames"] + 40
        assert rt["fps"] == 20 and abs(rt["game_s"] - e["end_tick"] * 0.05) <= 1 / 20
        assert rt["duration_s"] == pytest.approx(rt["game_s"] + 2.0)
        assert "real time (1x)" in rt["caption"] and "not a flight" in rt["caption"] and len(rt["caption"]) <= 400
        assert "last frame held 2 s" in rt["caption"]
        assert "observed in the training simulator" in rt["caption"]
        assert "real time (1x)" not in e["caption"]                       # today's MP4 keeps its own speed
    hold = p["entries"][0]
    assert (hold["stride"], hold["frames"], hold["speed_x"]) == (4, 11, 2.0)  # today's 2x MP4 unchanged
    assert "real time (1x)" in text and "20 frames/s" in text


def test_the_ask_grows_by_the_extra_ticks_and_the_realtime_encode(tmp_path, off_settings):
    from svg_training.viz.starling_look import SETTINGS_FILE as S
    picks = cli.load_picks(_picks(tmp_path, hold_end=400), tmp_path)
    on, off = cli.plan(picks, None, str(S)), cli.plan(picks, None, off_settings)
    eo, ef = on["estimate"], off["estimate"]
    ticks = sum(x["end_tick"] + 1 for x in on["entries"])
    assert eo["frames_to_render"] == ticks > ef["frames_to_render"] == sum(x["frames"] for x in off["entries"])
    rt_frames = ticks + 40 * len(on["entries"])                             # every tick, then the 2 s end hold
    assert eo["realtime_frames_to_encode"] == rt_frames and ef["realtime_frames_to_encode"] == 0
    extra = 2 * (l5.RENDER_S_PER_TICK_CAMERA * (ticks - ef["frames_to_render"]) + l5.ENCODE_S_PER_FRAME * rt_frames)
    assert eo["expected_s"] == pytest.approx(ef["expected_s"] + extra, abs=0.2)
    assert eo["ask_gpu_h"] > ef["ask_gpu_h"]
    assert [x["caption"] for x in on["entries"]] == [x["caption"] for x in off["entries"]]
    assert [(x["stride"], x["frames"], x["speed_x"]) for x in on["entries"]] == \
        [(x["stride"], x["frames"], x["speed_x"]) for x in off["entries"]]


def test_realtime_mp4_every_tick_at_real_time_beside_todays_clips(tmp_path, monkeypatch, fake_render, small_settings):
    import imageio.v2 as imageio
    _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    seen = _spy_realtime(monkeypatch)
    out = tmp_path / "clips"
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", small_settings]) == 0
    rep = json.loads((out / cli.MANIFEST).read_text())
    assert rep["complete"] and rep["clip_failures"] == [] and rep["clips_made"] == 12 and rep["realtime_made"] == 6
    readme = (out / "README.md").read_text()
    hold_frames = r3.hold_frames(2.0, r3.playback_fps(0.5))
    for e in rep["entries"]:
        for cam in ("top", "3d"):
            f = e["files"][cam]
            rt = f["realtime"]
            assert rt["file"] == f"{e['stem']}_{cam}_realtime.mp4" and rt["file"] in readme
            meta, n = _meta(out / rt["file"])
            assert rt["game_frames"] == e["end_tick"] + 1 and rt["end_hold_frames"] == 40   # every tick, then 2 s
            assert n == rt["frames"] == e["end_tick"] + 1 + 40
            assert meta["fps"] == 20 == rt["fps"]
            assert abs(meta["duration"] - (e["end_tick"] * 0.05 + 2.0)) <= 1 / 20 + 1e-6
            assert rt["speed_x"] == 1.0 and "real time (1x)" in rt["caption"] and rt["mb"] <= 45.0
            fed = seen[rt["file"]]                                            # every tick once, in order, each new
            assert fed["ticks"] == list(range(e["end_tick"] + 1)) and all(fed["new"])
            _held_result(out / rt["file"], e["end_tick"] + 1, 40)
            # today's MP4 and GIF: the same frames and speeds as before
            assert sum(1 for _ in imageio.get_reader(str(out / f["mp4"]))) == e["frames"] + hold_frames
            assert f["mp4_speed_x"] == e["speed_x"] and f["mp4_frames"] == e["frames"] + hold_frames
    hold = rep["entries"][0]
    assert hold["files"]["top"]["gif"]["speed_x"] == 2.0                      # the 2x MP4's ticks, all in the GIF
    assert "real time (1x)" in readme and rep["realtime"]["on"] is True


def test_realtime_off_draws_and_encodes_todays_clips_only(tmp_path, monkeypatch, fake_render, off_settings):
    _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "clips"
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", off_settings]) == 0
    rep = json.loads((out / cli.MANIFEST).read_text())
    assert rep["complete"] and rep["clips_made"] == 12 and rep["realtime_made"] == 0
    assert not list(out.glob("*_realtime.mp4")) and "realtime" not in (out / "README.md").read_text()
    hold = rep["entries"][0]
    t = r3.load_trajectory(out / hold["frames_file"])
    assert t.end_step == hold["frames"] - 1 == 10 and t.meta["tick_stride"] == 4      # every 4th tick drawn, as today
    raws = json.loads((out / "work" / "launch0" / "render_meta.json").read_text())["replays"]
    assert [r["frames"] for r in raws] == [11, 10]
    for e in rep["entries"]:
        assert all("realtime" not in f for f in e["files"].values())


def test_only_draws_the_named_games_and_refuses_an_unknown_one(tmp_path, monkeypatch, capsys, fake_render,
                                                               small_settings):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["--picks", str(pick), "--out", "clips", "--plan-only", "--only", STEMS[2],
                     "--only", STEMS[0]]) == 0
    text = capsys.readouterr().out
    assert STEMS[0] in text and STEMS[2] in text and STEMS[1] not in text and "2 games" in text
    assert cli.main(["--picks", str(pick), "--out", "clips", "--only", "2v1_hold_nobody_g9"]) == cli.EXIT_REFUSED
    assert not (tmp_path / "clips").exists() and fake_render == []
    assert cli.main(["--picks", str(pick), "--out", "clips", "--only", STEMS[1], "--settings", small_settings]) == 0
    rep = json.loads((tmp_path / "clips" / cli.MANIFEST).read_text())
    assert [e["stem"] for e in rep["entries"]] == [STEMS[1]] and rep["only"] == [STEMS[1]]
    assert len(fake_render) == 1


def test_a_realtime_mp4_that_fails_keeps_todays_clips(tmp_path, monkeypatch, fake_render, small_settings):
    _picks(tmp_path)
    monkeypatch.chdir(tmp_path)

    def boom(*a, **k):
        raise RuntimeError("encoder down")
    monkeypatch.setattr(l5, "encode_realtime", boom)
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", small_settings]) == 0
    rep = json.loads((tmp_path / "clips" / cli.MANIFEST).read_text())
    assert rep["clips_made"] == 12 and rep["realtime_made"] == 0 and len(rep["clip_failures"]) == 6
    assert all("realtime_error" in f for e in rep["entries"] for f in e["files"].values())


def test_the_l29_ask_counts_the_realtime_mp4s():
    """scripts/ste_l29_clips.py prints the 3-D job's ask by this tool's cost model: with [realtime] on, every tick of a
    hold drawn (not every 4th) and the real-time MP4s encoded, as this tool's own plan counts them."""
    import ste_l29_clips as l29
    sizes = [{"picks": [{"end_step": 2400, "outcome": "hold"}, {"end_step": 300, "outcome": "reach"}]},
             {"picks": []}, {"picks": [{"end_step": 2400, "outcome": "hold"}]}]
    est = l29.render_estimate(sizes)
    assert est["frames_to_render"] == 2401 + 301 + 2401 and est["render_launches"] == 2
    assert est["realtime_frames_to_encode"] == 2401 + 301 + 2401 + 3 * 40
    ents = [cli.frame_plan(2400, 4, l5.realtime_settings(str(SETTINGS_FILE))),
            cli.frame_plan(300, 1, l5.realtime_settings(str(SETTINGS_FILE))),
            cli.frame_plan(2400, 4, l5.realtime_settings(str(SETTINGS_FILE)))]
    assert [x["frames"] for x in ents] == [601, 301, 601]                      # today's MP4 strides
    hold = r3.hold_frames(2.0, r3.playback_fps(0.5))
    assert est == cli.estimate(ents, 2, hold)


# ========================================================================================= the side camera (2 Dec 2026)
def test_default_cameras_are_unchanged_and_the_render_is_called_as_before(tmp_path, monkeypatch, fake_render,
                                                                          off_settings):
    _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "clips"
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", off_settings,
                     "--only", STEMS[1]]) == 0
    assert fake_render.render.kwargs == [{}]                       # no cameras argument: the child's command as today
    assert sorted(p.name for p in out.glob("*.mp4")) == [f"{STEMS[1]}_3d.mp4", f"{STEMS[1]}_top.mp4"]
    rep = json.loads((out / cli.MANIFEST).read_text())
    assert "cameras" not in rep and sorted(rep["entries"][0]["files"]) == ["3d", "top"]
    meta = json.loads((out / "work" / "launch0" / "render_meta.json").read_text())
    assert "camera_names" not in meta and sorted(meta["replays"][0]["cameras"]) == ["3d", "top"]
    readme = (out / "README.md").read_text()
    assert "from two cameras. Drawing only" in readme and "| Top view | 3-D view | Caption |" in readme
    assert "side" not in readme
    p = cli.plan(cli.load_picks(tmp_path / "runs/read/pick3d.json", tmp_path), None, off_settings)
    assert p["cameras"] == ["top", "3d"]
    assert p["estimate"] == cli.estimate(p["entries"], len(p["groups"]), p["hold_frames"])     # 2 cameras, as before


def test_cameras_side_adds_the_side_clips_with_height_guides(tmp_path, monkeypatch, fake_render, small_settings):
    import imageio.v2 as imageio
    _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "clips"
    guides = []
    real = r3.draw_height_guides

    def spy(img, half_m, heights_m, *a, **k):
        guides.append(list(heights_m))
        return real(img, half_m, heights_m, *a, **k)
    monkeypatch.setattr(r3, "draw_height_guides", spy)
    assert cli.main(["--picks", "runs/read/pick3d.json", "--out", "clips", "--settings", small_settings,
                     "--only", STEMS[1], "--cameras", "top,3d,side"]) == 0
    assert fake_render.render.kwargs == [{"cameras": ("top", "3d", "side")}]
    stem = STEMS[1]
    for cam in ("top", "3d", "side"):
        for name in (f"{stem}_{cam}.mp4", f"{stem}_{cam}.gif", f"{stem}_{cam}_realtime.mp4"):
            assert (out / name).is_file(), name
    rep = json.loads((out / cli.MANIFEST).read_text())
    e = rep["entries"][0]
    assert rep["cameras"] == ["top", "3d", "side"] and rep["side_guides_m"] == [0.5, 1.0, 1.5]
    assert rep["clips_made"] == 6 and rep["realtime_made"] == 3 and rep["clip_failures"] == []
    hold_frames = r3.hold_frames(2.0, r3.playback_fps(0.5))
    assert sum(1 for _ in imageio.get_reader(str(out / e["files"]["side"]["mp4"]))) == e["frames"] + hold_frames
    meta = json.loads((out / "work" / "launch0" / "render_meta.json").read_text())
    side = meta["replays"][0]["cameras"]["side"]
    t = r3.load_trajectory(out / e["frames_file"])
    assert (tuple(side["eye"]), tuple(side["lookat"])) == r3.side_view_pose(t.half_m, t.height_band_m, 3.0,
                                                                             t.wall_margin_m)
    assert meta["camera_names"] == ["top", "3d", "side"]
    assert guides and all(g == [0.5, 1.0, 1.5] for g in guides)  # the side clips only: MP4, GIF and real time frames
    assert len(guides) >= 2 * (e["end_tick"] + 1)
    readme = (out / "README.md").read_text()
    assert "| Top view | 3-D view | Side view | Caption |" in readme and f"{stem}_side_realtime.mp4" in readme
    assert "three cameras (top view, 3-D view, side view)" in readme and "0.5, 1, 1.5 m" in readme


def test_plan_only_lists_the_side_files_and_the_ask_grows(tmp_path, monkeypatch, capsys, fake_render):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    before = _tree(tmp_path)
    assert cli.main(["--picks", str(pick), "--out", "clips", "--plan-only", "--cameras", "top,3d,side"]) == 0
    assert _tree(tmp_path) == before and fake_render == []
    text = capsys.readouterr().out
    for stem in STEMS:
        assert f"{stem}_side_realtime.mp4" in text
    assert "cameras: top, 3d, side" in text and "x 3 cameras" in text
    picks = cli.load_picks(pick, tmp_path)
    two, three = cli.plan(picks, None, str(SETTINGS_FILE)), cli.plan(picks, None, str(SETTINGS_FILE),
                                                                     ("top", "3d", "side"))
    assert [x["realtime"]["files"] for x in three["entries"]] == [
        {**x["realtime"]["files"], "side": f"{x['stem']}_side_realtime.mp4"} for x in two["entries"]]
    e2, e3 = two["estimate"], three["estimate"]
    per_camera = e2["expected_s"] - l5.FIXED_S * e2["render_launches"]
    assert e3["expected_s"] == pytest.approx(e2["expected_s"] + per_camera / 2, abs=0.2)   # a third camera: +50 %
    assert e3["ask_gpu_h"] > e2["ask_gpu_h"]
    assert e3 == cli.estimate(three["entries"], len(three["groups"]), three["hold_frames"], 3)


@pytest.mark.parametrize("bad", ["top,front", "side,side", ","])
def test_an_unknown_or_repeated_camera_is_refused_before_isaac(tmp_path, monkeypatch, fake_render, bad):
    pick = _picks(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["--picks", str(pick), "--out", "clips", "--cameras", bad]) == cli.EXIT_REFUSED
    assert not (tmp_path / "clips").exists() and fake_render == []
