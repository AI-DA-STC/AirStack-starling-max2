#!/usr/bin/env python
"""3-D Isaac Lab clips of a list of picked games (a pick file), with the VID-1 look: two cameras (top view, 3-D view),
MP4 and GIF each, the overlay, legend, tag crosses and result banner of ``scripts/ste_l5_clips3d.py``, settings from
``configs/ste_video.toml``. Visual tooling: no gate, no record, no ledger row besides the launcher's GPU-hours.

    unset PYTHONPATH
    # CPU, writes nothing: the checks, the clip names, the strides and the GPU-hour ask
    PYTHONPATH=source <python> scripts/ste_clips3d_picks.py --picks <pick file> --out <folder> --plan-only
    # only some games of a pick file (repeat --only; the stems --plan-only prints):
    ... scripts/ste_clips3d_picks.py --picks <pick file> --out <folder> --only <stem> --only <stem>
    # after nvidia-smi; the script runs scripts/isaac_preflight.sh --approved-headless --allow-siblings itself before
    # each Isaac launch; through the launcher (GPU-h logged), --run-dir = --out:
    scripts/ste_job.py launch --task <task> --name <job> --run-dir <out> --min-s 60 --gpu-h <ask> -- \\
        env PYTHONPATH=source <python> scripts/ste_clips3d_picks.py --picks <pick file> --out <out>

**The pick file** (JSON, as an L2.10 reader writes it): ``what``, ``tick_stride`` (a whole number >= 1) and
``trajectories``, a list of ``{size, outcome, guard, strike, game, npz}``: the size ``<guards>v<strikes>``, the outcome
``hold`` or ``reach``, the two scripts, the game index and a ``viz/replay3d`` trajectory file (``pos_m`` (T+1, n, 3),
``yaw_rad``, ``alive``, ``zone_centre_m``, with its ``.json`` beside it). The npz paths are relative to
``svg_training/`` and resolved against the working folder (run from ``svg_training/``). Every game is checked before
Isaac starts: the file and its ``.json`` exist and load, the drone count is the size's, the outcome is the pick's, and
the trajectory's own size, scripts and game (when it records them) are the pick's. Anything else: refused, exit 2,
nothing written. ``--only <stem>`` (repeatable) keeps the named games of the file (a stem not in it: refused).

**Tick stride.** A hold runs to the game's cap (2,400 ticks = 120 s), so the MP4 of a hold keeps every
``tick_stride``-th tick (the pick file's; ``--stride-holds N`` sets another), the last tick always kept; a reach keeps
every tick. The MP4 plays one kept frame per playback frame, so its speed is ``speed_x`` x the stride (0.5 x 4 = 2x real
time); the caption says so. The GIF is time-compressed further as in ``ste_l5_clips3d.py`` (``gif_ticks`` under
``GIF_FRAME_CAPS`` over the MP4's ticks, its own speed in its caption); the clock shows the game time of the tick.

**Real time** (owner ruling R73(b), 2 Dec 2026; ``configs/ste_video.toml [realtime]``, on by default): per game and
camera also ``<stem>_<camera>_realtime.mp4``, the full game at 1x: every 0.05 s tick one frame at 20 frames/s, from the
first tick to the game's end (a hold runs the full 120 s, 2,401 frames), no time compression; then the last frame (the
result banner) held ``[realtime] end_hold_s`` (2 s, 40 frames) so the result can be read; its caption says "real time
(1x)" and the hold. With it on, Isaac draws every tick of every game (a hold four
times the frames of stride 4: the ask grows), and the MP4 and GIF above are made from the stride's ticks of those
frames, as before. ``[realtime] on = false``: today's clips only, a hold drawn every stride-th tick.

**Cameras** (``--cameras``, default ``top,3d``: today's two cameras, unchanged): ``--cameras top,3d,side`` adds the
side view (owner request, 2 Dec 2026: clips that show height; ``viz/replay3d.side_view_pose``): from the south of the
arena, looking across it about 3 deg below the horizontal (``[cameras] side_elevation_deg``), framed on the game's
height band (0.5-1.8 m) with thin height guide lines (``[cameras] side_guides_m``, 0.5 / 1.0 / 1.5 m) burnt in. Each
camera gets the same files (MP4, GIF, real-time MP4); the ask grows with the cameras.

**Drawn** with ``scripts/make_ste_3d.py``'s ``render`` in an Isaac child process (headless, cameras on; through
``ste_l5_clips3d.render_stage``), one Isaac launch per arena (the renderer draws one arena per launch: games of
different sizes are separate launches). The drawn frames of each game are written first as a trajectory under
``<out>/work/frames/<stem>.npz`` (every tick with real time on, else every stride-th tick; its ``end_step`` counts drawn
frames, ``meta.end_tick`` and ``meta.tick_stride`` give the game's ticks). Clips:
``<out>/<size>_<outcome>_<guard>_v_<strike>_g<game>_{top,3d}.{mp4,gif}`` and ``..._{top,3d}_realtime.mp4``, a
``README.md`` listing them and ``clips3d_picks.json`` (the picks, the strides, the files; ``complete:
true`` written last). Nothing is written outside ``--out`` (no bytecode cache beside the scripts either).

Exit codes: 0 done (a clip that failed to encode is listed in ``clips3d_picks.json``); 2 refused (a bad pick file, a
missing or mismatched game, a finished ``--out``); 3 the render failed or no clip at all was encoded; 11 the GPU is busy
(the preflight's code). Observed in the training simulator; not a flight."""
from __future__ import annotations

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True           # nothing beside the scripts: no __pycache__ (the render child: env below)

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

import make_ste_3d as m3  # noqa: E402
import ste_l5_clips3d as l5  # noqa: E402
from ste_l5_clips3d import (EXIT_DONE, EXIT_GPU_BUSY, EXIT_REFUSED, EXIT_RENDER, GIF_FRAME_CAPS,  # noqa: E402
                            Refused, fit_gif, gif_ticks, stream_mp4)
from svg_training.core.game_config import TICK_S  # noqa: E402
from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN  # noqa: E402
from svg_training.viz import replay3d as r3  # noqa: E402

render_stage = l5.render_stage               # preflight + Isaac child (make_ste_3d.render); tests replace it
MANIFEST = "clips3d_picks.json"
OUTCOMES = {"hold": GUARD_WIN, "reach": STRIKE_WIN}
SIZE_RE = re.compile(r"^(\d+)v(\d+)$")
ROW_KEYS = ("size", "outcome", "guard", "strike", "game", "npz")
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")   # script names go into file names
CAMERAS = 2                                  # the default cameras' count (m3.CAMERAS: top, 3d)


def say(text: str) -> None:
    print(f"[clips3d picks] {text}", flush=True)


# ============================================================================================ the pick file
def load_picks(pick_file: Path, cwd: Path) -> dict:
    """The pick file and every game it names, checked (Refused names the first problem). npz paths resolve against
    ``cwd`` (svg_training/). Returns {"what", "tick_stride", "file", "rows": [row + {"path", "traj", "stem"}]}."""
    try:
        d = json.loads(Path(pick_file).read_text())
    except (OSError, ValueError) as err:
        raise Refused(f"pick file {pick_file}: {err}") from err
    if not isinstance(d, dict):
        raise Refused(f"pick file {pick_file}: not a JSON object")
    stride = d.get("tick_stride")
    if isinstance(stride, bool) or not isinstance(stride, int) or stride < 1:
        raise Refused(f"pick file {pick_file}: tick_stride {stride!r} is not a whole number >= 1")
    rows_in = d.get("trajectories")
    if not isinstance(rows_in, list) or not rows_in:
        raise Refused(f"pick file {pick_file}: no trajectories")
    rows, stems = [], set()
    for i, row in enumerate(rows_in):
        where = f"pick {i}"
        if not isinstance(row, dict) or any(k not in row for k in ROW_KEYS):
            raise Refused(f"{where}: needs the keys {list(ROW_KEYS)}, has {row!r}")
        size, outcome, guard, strike, game, npz = (row[k] for k in ROW_KEYS)
        m = SIZE_RE.match(str(size))
        if m is None:
            raise Refused(f"{where}: size {size!r} is not <guards>v<strikes>")
        if outcome not in OUTCOMES:
            raise Refused(f"{where}: outcome {outcome!r} is not one of {list(OUTCOMES)}")
        if isinstance(game, bool) or not isinstance(game, int) or game < 0:
            raise Refused(f"{where}: game {game!r} is not a game index")
        if not all(isinstance(x, str) and NAME_RE.match(x) for x in (guard, strike)):
            raise Refused(f"{where}: script names {guard!r}, {strike!r} (letters, digits, . _ - only)")
        path = Path(cwd) / str(npz)
        if path.suffix != ".npz" or not path.is_file():
            raise Refused(f"{where}: no trajectory file {npz} (resolved against {cwd})")
        if not path.with_suffix(".json").is_file():
            raise Refused(f"{where}: {npz} has no {path.with_suffix('.json').name} beside it")
        try:
            t = r3.load_trajectory(path)
        except (OSError, ValueError, KeyError, TypeError) as err:
            raise Refused(f"{where}: {npz} does not load: {err!r}") from err
        guards, strikes = int(m.group(1)), int(m.group(2))
        if (t.guards, t.strikes, t.pos_m.shape[1]) != (guards, strikes, guards + strikes):
            raise Refused(f"{where}: size {size} is {guards + strikes} drones; {npz} holds {t.pos_m.shape[1]} "
                          f"({t.guards} Guard, {t.strikes} Strike)")
        if t.outcome != OUTCOMES[outcome]:
            raise Refused(f"{where}: outcome {outcome}; {npz} ended with code {t.outcome}")
        meta = t.meta or {}
        for key, want in (("size", size), ("guard", guard), ("strike", strike), ("game", game)):
            if key in meta and meta[key] != want:
                raise Refused(f"{where}: {key} {want!r}; {npz} records {meta[key]!r}")
        stem = f"{size}_{outcome}_{guard}_v_{strike}_g{game}"
        if stem in stems:
            raise Refused(f"{where}: {stem} is picked twice")
        stems.add(stem)
        rows.append({**{k: row[k] for k in ROW_KEYS}, "path": path, "traj": t, "stem": stem})
    return {"what": d.get("what", ""), "tick_stride": stride, "file": str(pick_file), "rows": rows}


# ============================================================================================ the plan
def frame_ticks(end_tick: int, stride: int) -> list[int]:
    """The game ticks drawn: every stride-th from 0, the last tick always kept (the result shows)."""
    ticks = list(range(0, end_tick + 1, stride))
    if ticks[-1] != end_tick:
        ticks.append(end_tick)
    return ticks


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def caption_for(size: str, guard: str, strike: str, outcome: str, game: int, tier, speed_x: float, stride: int,
                realtime: dict | None = None) -> str:
    """The burnt-in caption (<= 400 characters); ``realtime`` (the ``[realtime]`` settings): the real-time MP4's
    (``ste_l5_clips3d.realtime_speed_text``: "real time (1x), every 0.05 s tick drawn, last frame held 2 s"; speed_x
    and stride not used)."""
    where = f" (tier {tier})" if tier is not None else ""
    every = f" (every {_ordinal(stride)} tick drawn)" if stride > 1 else ""
    speed = l5.realtime_speed_text(realtime) if realtime is not None else f"{speed_x:g}x real time{every}"
    return (f"{size}, {guard} v {strike}, {outcome}, game {game}: observed in the training simulator{where}, drawn in "
            f"Isaac Lab for viewing only, drones drawn level; {speed}; not a flight")


def arena_key(t: r3.Trajectory) -> tuple:
    """What make_ste_3d.render needs equal within one launch."""
    return (t.half_m, t.zone_radius_m, tuple(float(v) for v in t.zone_centre_m), t.guards, t.strikes)


def frame_plan(end_tick: int, stride: int, rt: dict) -> dict:
    """A game's frames: today's MP4 (every ``stride``-th tick, ``frames``), the ticks Isaac draws (``render_stride``,
    ``render_frames``: every tick with real time on) and, real time on, the real-time MP4's
    (``ste_l5_clips3d.realtime_frames``: every tick, then the end hold). What :func:`estimate` counts."""
    render_stride = 1 if rt["on"] else stride
    f = {"stride": stride, "frames": len(frame_ticks(end_tick, stride)), "render_stride": render_stride,
         "render_frames": len(frame_ticks(end_tick, render_stride))}
    if rt["on"]:
        f["realtime"] = l5.realtime_frames(end_tick + 1, rt)
    return f


def plan(picks: dict, stride_holds: int | None, settings_file: str, cameras: tuple[str, ...] = m3.CAMERAS) -> dict:
    """Per game: its stem, the MP4's stride, frames, speed and caption, the ticks Isaac draws (``render_stride``,
    ``render_frames``: every tick with real time on) and the real-time MP4s (``realtime``: files per camera of
    ``cameras``, frames, fps, duration, caption); the Isaac launches (one per arena); the ask (per camera)."""
    from svg_training.viz.starling_look import load_video_settings

    try:
        pb = load_video_settings(settings_file)["playback"]
        speed = float(pb["speed_x"])
        hold = r3.hold_frames(float(pb["hold_s"]), r3.playback_fps(speed))
        rt = l5.realtime_settings(settings_file)
    except (OSError, ValueError, KeyError) as err:
        raise Refused(f"settings {settings_file}: {err!r}") from err
    hold_stride = picks["tick_stride"] if stride_holds is None else int(stride_holds)
    if hold_stride < 1:
        raise Refused(f"--stride-holds {stride_holds}: must be >= 1")
    entries, groups = [], {}
    for row in picks["rows"]:
        t = row["traj"]
        stride = hold_stride if row["outcome"] == "hold" else 1
        fp = frame_plan(int(t.end_step), stride, rt)
        tier = (t.meta or {}).get("tier")
        e = {"stem": row["stem"], **{k: row[k] for k in ROW_KEYS}, "tier": tier, "end_tick": int(t.end_step),
             "end_s": round(t.end_step * TICK_S, 2), "stride": stride, "frames": fp["frames"],
             "speed_x": speed * stride,
             "caption": caption_for(row["size"], row["guard"], row["strike"], row["outcome"], row["game"], tier,
                                    speed * stride, stride),
             "render_stride": fp["render_stride"], "render_frames": fp["render_frames"]}
        if rt["on"]:
            e["realtime"] = {"files": {cam: l5.realtime_name(row["stem"], cam) for cam in cameras},
                             **fp["realtime"],
                             "caption": caption_for(row["size"], row["guard"], row["strike"], row["outcome"],
                                                    row["game"], tier, 1.0, 1, realtime=rt)}
        if len(e["caption"]) > 400 or len(e.get("realtime", {}).get("caption", "")) > 400:
            raise Refused(f"{row['stem']}: caption over 400 characters")
        entries.append(e)
        groups.setdefault(arena_key(t), []).append(row["stem"])
    groups = [{"size": next(e["size"] for e in entries if e["stem"] == stems[0]), "stems": stems}
              for stems in groups.values()]
    return {"entries": entries, "groups": groups, "hold_stride": hold_stride, "playback_speed_x": speed,
            "hold_frames": hold, "realtime": rt, "cameras": list(cameras),
            "estimate": estimate(entries, len(groups), hold, len(cameras))}


def estimate(entries: list[dict], launches: int, hold_frames: int, cameras: int = CAMERAS) -> dict:
    """Expected wall time and GPU-hour ask from ``ste_l5_clips3d``'s measured costs: per Isaac launch its fixed start
    (preflight, Isaac, loading), per drawn frame and camera the render (``render_frames``: every tick with real time
    on), per game and camera the warm renders, per frame and camera the encode (MP4 and GIF, and the real-time MP4's
    every tick and end hold); no replay batch (the games are files). x ASK_MARGIN, rounded up to 0.01 h."""
    frames = sum(e["frames"] for e in entries)
    drawn = sum(e.get("render_frames", e["frames"]) for e in entries)
    rt_frames = sum(e["realtime"]["frames"] for e in entries if "realtime" in e)
    games = len(entries)
    seconds = (l5.FIXED_S * launches
               + cameras * (l5.RENDER_S_PER_TICK_CAMERA * drawn + l5.RENDER_S_PER_GAME_CAMERA * games)
               + cameras * l5.ENCODE_S_PER_FRAME * (frames + hold_frames * games)
               + cameras * l5.ENCODE_S_PER_FRAME * rt_frames)
    ask = float(np.ceil(l5.ASK_MARGIN * seconds / 3600 * 100) / 100)
    return {"frames_to_render": drawn, "realtime_frames_to_encode": rt_frames, "games": games,
            "render_launches": launches, "expected_s": round(seconds, 1),
            "ask_gpu_h": ask, "costs": {"fixed_s_per_launch": l5.FIXED_S,
                                        "render_s_per_frame_camera": l5.RENDER_S_PER_TICK_CAMERA,
                                        "render_s_per_game_camera": l5.RENDER_S_PER_GAME_CAMERA,
                                        "encode_s_per_frame": l5.ENCODE_S_PER_FRAME, "margin": l5.ASK_MARGIN}}


# ============================================================================================ frames, render, encode
def write_frames(row: dict, entry: dict, dest: Path) -> Path:
    """The ticks Isaac draws of one game (every ``render_stride``-th) as a trajectory the renderer plays frame by frame:
    ``<dest>/<stem>.npz``."""
    t = row["traj"]
    ticks = frame_ticks(int(t.end_step), entry["render_stride"])
    meta = {**(t.meta or {}), "kind": "picked", "stem": entry["stem"], "pick": {k: row[k] for k in ROW_KEYS},
            "tick_stride": entry["render_stride"], "end_tick": int(t.end_step), "outcome_name": row["outcome"],
            "caption": entry["caption"]}
    f = r3.Trajectory(t.pos_m[ticks], t.yaw_rad[ticks], t.alive[ticks], t.guards, t.strikes, t.half_m,
                      t.wall_margin_m, tuple(t.height_band_m), t.zone_centre_m, t.zone_radius_m, t.tag_radius_m,
                      t.outcome, len(ticks) - 1, meta)
    return r3.save_trajectory(dest / entry["stem"], f)


def result_text(t: r3.Trajectory) -> str:
    """The banner on the last frame; ``t`` = the drawn frames (meta.end_tick = the game's last tick)."""
    end = int(t.meta["end_tick"])
    guards_left = int(t.alive[-1, :t.guards].sum())
    if t.outcome == GUARD_WIN and "tags" not in t.meta:      # the tags are not recorded: say who is out
        strikes_out = int(t.strikes - t.alive[-1, t.guards:].sum())
        return f"Guard team holds: {strikes_out} Strike and {t.guards - guards_left} Guard drones out"
    return r3.outcome_text(t.outcome, end, int(t.meta.get("tags", 0)), guards_left)


def _overlaid(raw: Path, t: r3.Trajectory, view: dict, res: tuple, caption: str, result: str, info: str, keep=None,
              guides_m=None):
    """(frame, image with the overlay and tag crosses) for every drawn frame, or only those in ``keep``; streamed. The
    clock shows the game time of the drawn tick. ``guides_m`` (the side camera): height guide lines at these heights
    (``viz/replay3d.draw_height_guides``), under the crosses and the overlay."""
    from svg_training.bench.overlay import draw_overlay

    ticks = frame_ticks(int(t.meta["end_tick"]), int(t.meta["tick_stride"]))
    keep = None if keep is None else set(keep)
    for k, img in enumerate(l5._raw_frames(raw)):
        if keep is not None and k not in keep:
            continue
        if guides_m:
            img = r3.draw_height_guides(img, t.half_m, guides_m, view["eye"], view["lookat"], res, t.wall_margin_m)
        img = m3.draw_tag_crosses(img, t, k, view["eye"], view["lookat"], res)
        yield k, draw_overlay(img, caption, m3.LEGEND_3D, 0.0, result if k == t.end_step else None, info,
                              clock=f"t = {ticks[k] * TICK_S:4.2f} s")


def mp4_frames_of(entry: dict) -> list[int]:
    """The raw (drawn) frame indices of the MP4's ticks: every ``stride``-th tick of the ``render_stride`` drawing."""
    drawn = {tick: k for k, tick in enumerate(frame_ticks(int(entry["end_tick"]), int(entry["render_stride"])))}
    return [drawn[tick] for tick in frame_ticks(int(entry["end_tick"]), int(entry["stride"]))]


def encode_group(out: Path, work: Path, settings_file: str, entries: dict, cameras: tuple[str, ...] = m3.CAMERAS
                 ) -> dict:
    """From ``<work>/render_meta.json`` and the raw frames: per game and camera an MP4 of the stride's ticks (streamed)
    and a GIF under the frame caps (time-compressed further, its speed in its caption), and with real time on the
    real-time MP4 of every tick (``ste_l5_clips3d.encode_realtime``), into ``<out>``. A clip that fails is recorded
    (``mp4_error`` / ``gif_error`` / ``realtime_error``) and the rest go on. Returns {stem: {"files", "result", ...}}."""
    from svg_training.viz.starling_look import load_video_settings

    vs = load_video_settings(settings_file)
    pb = vs["playback"]
    guides = [float(z) for z in vs["cameras"]["side_guides_m"]]
    rt = l5.realtime_settings(settings_file)
    meta = json.loads((work / "render_meta.json").read_text())
    res = tuple(meta["resolution"])
    speed = float(pb["speed_x"])
    fps = r3.playback_fps(speed)
    hold = r3.hold_frames(float(pb["hold_s"]), fps)
    done = {}
    for rec in meta["replays"]:
        stem_dir = work / "render" / rec["stem"]
        e = entries[rec["stem"]]
        got = {"files": {}}
        try:
            t = r3.load_trajectory(rec["trajectory_path"])
            result = result_text(t)
            got["result"] = result
        except Exception as err:                 # noqa: BLE001  (recorded; the other games go on)
            got["error"] = repr(err)
            done[rec["stem"]] = got
            continue
        sub = mp4_frames_of(e)                  # the MP4's ticks among the drawn frames (all of them, real time off)
        for cam in cameras:
            info = (r3.info_line(e["size"], t.guards, t.strikes, e["guard"], e["strike"], int(e["game"]),
                                 2 * t.half_m) + f" | {m3.CAMERA_NAMES[cam]}")
            gm = guides if cam == "side" else None
            view, raw = rec["cameras"][cam], stem_dir / f"raw_{cam}.mp4"
            files = got["files"].setdefault(cam, {})
            stem = f"{rec['stem']}_{cam}"
            try:
                n_raw = sum(1 for _ in l5._raw_frames(raw))
                if n_raw != rec["frames"]:
                    raise RuntimeError(f"{n_raw} raw frames, expected {rec['frames']}")
                mp4 = out / f"{stem}.mp4"
                crf = stream_mp4(lambda: _overlaid(raw, t, view, res, e["caption"], result, info, sub, gm), mp4, fps,
                                 hold, float(pb["mp4_max_mb"]))
                files.update({"mp4": mp4.name, "mp4_mb": round(mp4.stat().st_size / 1e6, 2), "crf": crf,
                              "mp4_speed_x": e["speed_x"], "mp4_frames": len(sub) + hold})
            except Exception as err:             # noqa: BLE001  (recorded; the GIF and the other clips go on)
                traceback.print_exc()
                files["mp4_error"] = repr(err)
                say(f"{stem}.mp4 FAILED: {err!r}")
            try:
                gif, tried = out / f"{stem}.gif", []
                for cap in GIF_FRAME_CAPS:
                    step, keep = gif_ticks(len(sub), hold, cap)
                    keep = [sub[i] for i in keep]
                    gcap = caption_for(e["size"], e["guard"], e["strike"], e["outcome"], e["game"], e["tier"],
                                       e["speed_x"] * step, e["stride"] * step)
                    frames = [f for _, f in _overlaid(raw, t, view, res, gcap, result, info, keep, gm)]
                    if len(frames) != len(keep):
                        raise RuntimeError(f"{len(frames)} GIF frames, expected {len(keep)}")
                    frames += [frames[-1]] * hold
                    gi = fit_gif(frames, gif, fps, float(pb["gif_max_mb"]))
                    tried.append({"frame_cap": cap, "step": step, "fits": gi is not None})
                    if gi is not None:
                        files["gif"] = gi | {"file": gif.name, "mb": round(gif.stat().st_size / 1e6, 2),
                                             "frames": len(frames), "frame_step": step,
                                             "speed_x": e["speed_x"] * step, "caption": gcap}
                        break
                else:
                    raise RuntimeError(f"no GIF fits {pb['gif_max_mb']} MB at {fps} frames/s: {tried}")
            except Exception as err:             # noqa: BLE001  (recorded; the MP4 and the other clips stay)
                files["gif_error"] = repr(err)
                say(f"{stem}.gif FAILED: {err!r}")
            if "realtime" in e:
                try:
                    if not rt["on"] or int(e["render_stride"]) != 1:
                        raise RuntimeError("real time needs every tick drawn: plan and settings disagree")
                    rcap = e["realtime"]["caption"]
                    files["realtime"] = l5.encode_realtime(
                        lambda: _overlaid(raw, t, view, res, rcap, result, info, None, gm),
                        out / e["realtime"]["files"][cam],
                        rt, int(e["realtime"]["game_frames"]), rcap)
                except Exception as err:         # noqa: BLE001  (recorded; the other clips stay)
                    traceback.print_exc()
                    files["realtime_error"] = repr(err)
                    say(f"{e['realtime']['files'][cam]} FAILED: {err!r}")
        done[rec["stem"]] = got
        say(f"encoded {rec['stem']}: " + ", ".join(
            f"{c} mp4 {f.get('mp4_mb', 'FAILED')} MB, gif {f['gif']['mb'] if 'gif' in f else 'FAILED'} MB"
            + (f" at {f['gif']['speed_x']:g}x" if "gif" in f else "")
            + (f", real time {f['realtime']['mb'] if 'realtime' in f else 'FAILED'} MB" if "realtime" in e else "")
            for c, f in got["files"].items()))
    return done


def _count_words(n: int) -> str:
    return {2: "two", 3: "three"}.get(n, str(n))


def write_readme(out: Path, report: dict) -> None:
    cams = tuple(report.get("cameras", m3.CAMERAS))
    lines = ["# 3-D clips of picked games", "",
             f"{report['what']}".strip() or "Picked games.", "",
             "Observed in the training simulator: each game is a recorded trajectory (positions, yaw and who is in the "
             "game at every 0.05 s tick) drawn in Isaac Lab with the Starling asset of the AirStack simulator, from "
             + ("two cameras. Drawing only: no physics runs in the drawing" if cams == m3.CAMERAS else
                f"{_count_words(len(cams))} cameras ({', '.join(m3.CAMERA_NAMES[c] for c in cams)}). Drawing only: "
                "no physics runs in the drawing")
             + ", the drones are drawn level (the file has no "
             "roll or pitch), a tagged drone disappears and a cross stays where it went out. Not a flight.", "",
             f"A hold runs to the game's cap, so its MP4 keeps every {_ordinal(report['hold_stride'])} tick (the last "
             f"tick kept); a reach keeps every tick. MP4s play at {report['playback_speed_x']:g}x real time times "
             "the stride; GIFs keep at most "
             f"{GIF_FRAME_CAPS[0]} frames and are time-compressed further; each clip states its own speed.", "",
             *([f"Each game also has a real-time MP4 per camera (`*_realtime.mp4`): the full game at real time (1x), "
                f"every 0.05 s tick drawn at {report['realtime']['fps']} frames/s, from the first tick to the end (a "
                f"hold runs the full 120 s), no time compression, then the last frame (the result) held "
                f"{report['realtime']['end_hold_s']:g} s.", ""] if report["realtime"]["on"] else []),
             *([f"The side view looks across the arena from the south, framed on the height band; the thin lines are "
                f"heights {', '.join(f'{z:g}' for z in report['side_guides_m'])} m along the far and side walls.", ""]
               if "side" in cams else []),
             "| Size | Guard v Strike | Outcome | Game | " + " | ".join(
                 m3.CAMERA_NAMES[c][0].upper() + m3.CAMERA_NAMES[c][1:] for c in cams) + " | Caption |",
             "|" + "---|" * (5 + len(cams))]
    for e in report["entries"]:
        cells = []
        for cam in cams:
            f = e.get("files", {}).get(cam, {})
            gif = f"![]({f['gif']['file']}) " if "gif" in f else "(GIF failed) "
            mp4 = f"[MP4]({f['mp4']})" if "mp4" in f else "(MP4 failed)"
            if "realtime" in e:
                mp4 += (f" [real-time MP4]({f['realtime']['file']})" if "realtime" in f
                        else " (real-time MP4 failed)")
            cells.append(gif + mp4 + (f" (GIF {f['gif']['speed_x']:g}x)" if "gif" in f else ""))
        lines.append(f"| {e['size']} | {e['guard']} v {e['strike']} | {e['outcome']} | {e['game']} | "
                     + "".join(f"{c} | " for c in cells) + f"{e['caption']} |")
    lines += ["", "Files:", ""]
    for e in report["entries"]:
        for cam in cams:
            f = e.get("files", {}).get(cam, {})
            for kind in ("mp4", "gif"):
                name = f"{e['stem']}_{cam}.{kind}"
                lines.append(f"- `{name}`" + ("" if (kind == "mp4" and "mp4" in f) or (kind == "gif" and "gif" in f)
                                                 else " (not made: see clips3d_picks.json)"))
            if "realtime" in e:
                lines.append(f"- `{e['realtime']['files'][cam]}`" + (
                    f" (real time (1x), {e['realtime']['game_frames']} ticks = {e['realtime']['game_s']:g} s, then "
                    f"the result held {e['realtime']['end_hold_frames']} frames: {e['realtime']['duration_s']:g} s)"
                    if "realtime" in f else " (not made: see clips3d_picks.json)"))
    lines += ["", "Sources (relative to svg_training/): " + ", ".join(f"`{e['npz']}`" for e in report["entries"]) + ".",
              "", f"Made by `scripts/ste_clips3d_picks.py` at commit {report['commit']} from the pick file "
              f"`{report['picks']}`.", ""]
    (out / "README.md").write_text("\n".join(lines))


# ============================================================================================ main
def parse(argv):
    ap = argparse.ArgumentParser(prog="ste_clips3d_picks.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--picks", type=Path, required=True, help="the pick file (JSON)")
    ap.add_argument("--out", type=Path, required=True, help="the clips' folder (nothing is written outside it)")
    ap.add_argument("--settings", default=None, help="the video settings (default configs/ste_video.toml)")
    ap.add_argument("--plan-only", action="store_true", help="the checks, the names and the ask only; writes nothing")
    ap.add_argument("--stride-holds", type=int, default=None,
                    help="a hold's MP4 keeps every N-th tick (default: the pick file's tick_stride)")
    ap.add_argument("--cameras", default=None,
                    help=f"the cameras, comma-separated, of {', '.join(m3.ALL_CAMERAS)} (default "
                         f"{','.join(m3.CAMERAS)}: today's two; 'top,3d,side' adds the side view)")
    ap.add_argument("--only", action="append", default=None, metavar="STEM",
                    help="draw only this game of the pick file (repeatable; the stems --plan-only prints)")
    return ap.parse_args(argv)


def write_manifest(out: Path, report: dict) -> None:
    from svg_training.ste import atomic
    atomic.write_text(out / MANIFEST, json.dumps(report, indent=1))


def _guides(settings: str) -> list[float]:
    from svg_training.viz.starling_look import load_video_settings
    return [float(z) for z in load_video_settings(settings)["cameras"]["side_guides_m"]]


def _shown(path: Path, cwd: Path) -> str:
    try:
        return str(path.resolve().relative_to(cwd))
    except ValueError:
        return str(path)


def main(argv=None) -> int:
    a = parse(argv)
    from svg_training.viz.starling_look import SETTINGS_FILE

    settings = a.settings or str(SETTINGS_FILE)
    cwd = Path.cwd().resolve()
    out = (cwd / a.out).resolve()
    pick_file = (cwd / a.picks).resolve()
    try:
        if a.stride_holds is not None and a.stride_holds < 1:
            raise Refused(f"--stride-holds {a.stride_holds}: must be >= 1")
        if out == cwd or out in cwd.parents:
            raise Refused(f"--out {out} is the working folder or holds it: give a folder of its own")
        try:
            cameras = m3.parse_cameras(a.cameras)
        except ValueError as err:
            raise Refused(f"--cameras: {err}") from err
        picks = load_picks(pick_file, cwd)
        if a.only:
            unknown = sorted(set(a.only) - {r["stem"] for r in picks["rows"]})
            if unknown:
                raise Refused(f"--only {unknown}: not in {pick_file.name} ({[r['stem'] for r in picks['rows']]})")
            picks["rows"] = [r for r in picks["rows"] if r["stem"] in set(a.only)]
        p = plan(picks, a.stride_holds, settings, cameras)
    except Refused as err:
        say(f"refused: {err}")
        return EXIT_REFUSED
    say(f"{_shown(pick_file, cwd)}: {len(p['entries'])} games, holds every {_ordinal(p['hold_stride'])} tick, "
        f"settings {Path(settings).name} ({p['playback_speed_x']:g}x real time per drawn tick)")
    for e in p["entries"]:
        say(f"  {e['stem']}: end tick {e['end_tick']} ({e['end_s']:.1f} s), stride {e['stride']}, {e['frames']} "
            f"frames, MP4 {e['speed_x']:g}x real time; Isaac draws {e['render_frames']} ticks; {e['npz']}")
        say(f"    caption: {e['caption']}")
        if "realtime" in e:
            r = e["realtime"]
            say(f"    real time (1x): {', '.join(r['files'].values())}: {r['game_frames']} ticks at {r['fps']} "
                f"frames/s = {r['game_s']:.2f} s, every tick drawn, then the result held {r['end_hold_frames']} "
                f"frames: {r['frames']} frames, {r['duration_s']:.2f} s")
    for i, g in enumerate(p["groups"]):
        say(f"  Isaac launch {i} ({g['size']} arena): {', '.join(g['stems'])}")
    est = p["estimate"]
    say(f"cameras: {', '.join(cameras)}; clips per game and camera: <stem>_<camera>.mp4, .gif"
        + (", _realtime.mp4" if p["realtime"]["on"] else ""))
    say(f"to render: {est['frames_to_render']} frames x {len(cameras)} cameras in {est['render_launches']} Isaac "
        f"launches; real-time MP4s: {est['realtime_frames_to_encode']} frames x {len(cameras)} cameras; expected "
        f"{est['expected_s']:.0f} s; ask --gpu-h {est['ask_gpu_h']:.2f}")
    say("clips -> " + _shown(out, cwd))
    if a.plan_only:
        return EXIT_DONE
    if (out / MANIFEST).is_file():
        try:
            finished = json.loads((out / MANIFEST).read_text()).get("complete") is True
        except ValueError:
            finished = False
        if finished:
            say(f"refused: {out / MANIFEST} is complete already: new clips need a new folder")
            return EXIT_REFUSED
    out.mkdir(parents=True, exist_ok=True)
    (out / MANIFEST).unlink(missing_ok=True)
    rows = {r["stem"]: r for r in picks["rows"]}
    entries = {e["stem"]: e for e in p["entries"]}
    report = {"what": picks["what"], "picks": _shown(pick_file, cwd), "commit": l5.git_commit(),
              "settings": Path(settings).name, "hold_stride": p["hold_stride"],
              "playback_speed_x": p["playback_speed_x"], "realtime": p["realtime"], "only": a.only,
              **({"cameras": list(cameras)} if cameras != m3.CAMERAS else {}),
              **({"side_guides_m": _guides(settings)} if "side" in cameras else {}),
              "estimate": p["estimate"], "groups": p["groups"], "entries": p["entries"], "render": [],
              "complete": False}
    frames_dir = out / "work" / "frames"
    for stale in list(frames_dir.glob("*")) if frames_dir.is_dir() else []:
        stale.unlink()                           # never draw an earlier launch's frames
    for e in p["entries"]:
        e["frames_file"] = str(write_frames(rows[e["stem"]], e, frames_dir).relative_to(out))
    write_manifest(out, report)                  # complete: false until the clips are made
    started = time.time()
    for i, g in enumerate(p["groups"]):
        work = out / "work" / f"launch{i}"
        t0 = time.time()
        frames_files = [out / entries[s]["frames_file"] for s in g["stems"]]
        rc = (render_stage(out, work, frames_files, settings) if cameras == m3.CAMERAS     # the default call, as before
              else render_stage(out, work, frames_files, settings, cameras=cameras))
        report["render"].append({"launch": i, "stems": g["stems"], "exit": rc, "seconds": round(time.time() - t0, 1)})
        if rc != 0:
            say(f"render launch {i} failed (exit {rc}); stopping")
            write_manifest(out, report)
            return EXIT_GPU_BUSY if rc == EXIT_GPU_BUSY else EXIT_RENDER
        try:
            enc = encode_group(out, work, settings, entries, cameras)
        except Exception as err:                 # noqa: BLE001  (recorded, exit 3)
            traceback.print_exc()
            report["encode_error"] = repr(err)
            write_manifest(out, report)
            return EXIT_RENDER
        for s, got in enc.items():
            entries[s].update(got)
        rm = json.loads((work / "render_meta.json").read_text())
        report["render"][-1].update({k: rm.get(k) for k in ("isaac", "starling_usd", "starling_usd_sha256",
                                                            "settings_sha256", "working_tree", "resolution")})
        write_manifest(out, report)
    failures, made, rt_made = [], 0, 0
    for e in p["entries"]:
        if "error" in e:
            failures.append(f"{e['stem']}: {e['error']}")
        for cam, f in e.get("files", {}).items():
            made += ("mp4" in f) + ("gif" in f)
            rt_made += "realtime" in f
            failures += [f"{e['stem']} {cam} {kind}: {f[kind]}" for kind in ("mp4_error", "gif_error", "realtime_error")
                         if kind in f]
    report.update({"clip_failures": failures, "clips_made": made, "realtime_made": rt_made,
                   "wall_s": round(time.time() - started, 1)})
    write_readme(out, report)
    code = EXIT_DONE
    if made + rt_made == 0:
        code = EXIT_RENDER
        say("no clip at all was encoded")
    report["complete"] = True                    # written last
    write_manifest(out, report)
    say(f"{MANIFEST} written ({len(p['entries'])} games, {made} clips, {rt_made} real-time MP4s, {len(failures)} "
        f"failed); exit {code}")
    return code


if __name__ == "__main__":
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")    # the render child (ste_l5_clips3d --render-child)
    sys.exit(main())
