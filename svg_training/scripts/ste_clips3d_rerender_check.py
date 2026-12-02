#!/usr/bin/env python
"""HG-I B-V2: the V-rerender check (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 6 and 7 step 2b). A
re-render of the 2 Dec 3-D clips (task HG-I.7: ``scripts/ste_clips3d_picks.py`` with ``[realtime] on``, every tick
drawn) is checked game by game against the committed record of the same games, before any re-rendered clip is
committed. CPU only; no Isaac, no game played.

    unset PYTHONPATH
    PYTHONPATH=source <python> scripts/ste_clips3d_rerender_check.py --rerender <the re-render's --out folder> \\
        --committed records/evidence/2026-12-02_ste_l210/clips3d/clips3d_picks.json \\
        [--committed <another committed record>] [--only <stem> ...] [--settings configs/ste_video.toml]

Per game of the re-render's ``clips3d_picks.json`` (or each ``--only`` stem), against the committed entry of the same
stem (the committed records' ``entries``):
- the same stem (a stem with no committed entry fails), ``outcome``, ``end_tick`` and ``result`` line; no ``error``;
- the game's real-time record (``realtime``) and, per camera (top, 3-D), the real-time file's record
  (``files.<camera>.realtime``; a ``realtime_error`` fails with its text): ``game_frames`` = end tick + 1 (2,401 for a
  hold), ``end_hold_frames`` = the settings' ``[realtime]`` end hold (2 s = 40 frames), ``fps`` = 20 (one frame per
  0.05 s tick; ``ste_l5_clips3d.realtime_settings``);
- the file itself: on disk in the re-render folder (missing fails), decoded frame by frame: end tick + 1 + 40 frames, at
  20 frames/s.

Writes ``<rerender>/rerender_check.json``: per game PASS or FAIL with its reasons and, for a PASS, ``commit_files``
(the game's MP4s, GIFs and real-time MP4s in the folder: the files that may be committed); ``pass``, ``fail``,
``freeze_note`` (each of the four games of the lead's freeze note (b): PASS, FAIL or "not in this re-render"; the check
does not require all four, as HG-I.7 renders them in two jobs, one per committed record), ``complete`` last. A FAIL game's files are not listed: that clip is not committed and the record says why (spec
section 6). Exit codes: 0 every game checked passes; 6 a game failed (the control's known answer was not met; the
other games are judged on their own); 2 refused (no re-render folder or an unfinished one, a committed record missing
or unreadable, one stem with two different committed records, an ``--only`` stem the re-render does not hold, no game
to check): nothing written."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import ste_l5_clips3d as l5  # noqa: E402  (the real-time settings and names of B-V1)

EXIT_DONE, EXIT_REFUSED, EXIT_CONTROL_FAILED = 0, 2, 6
MANIFEST, REPORT = "clips3d_picks.json", "rerender_check.json"
CAMERAS = ("top", "3d")                    # make_ste_3d.CAMERAS (the picks tool's two cameras)
SAME = (("outcome", "outcome"), ("end_tick", "end tick"), ("result", "result line"))
SETTINGS = ROOT / "configs" / "ste_video.toml"
# Lead's freeze note (b), 2 Dec 2026: the four 3-D clips R73 (b) names, re-rendered by HG-I.7.
FREEZE_NOTE_STEMS = ["2v1_hold_guard_mirror_z_v_strike_late_low_g0", "4v3_hold_guard_field_z_v_strike_straight_g1",
                     "4v3_hold_guard_mark_edge_z_v_strike_straight_g7",
                     "4v3_reach_guard_mark_edge_z_v_strike_straight_g0"]
NOT_CHECKED = "not in this re-render"      # a freeze-note game this check did not see (HG-I.7 renders them in two jobs)


class Refused(Exception):
    pass


def say(text: str) -> None:
    print(f"[rerender check] {text}", flush=True)


def parse(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="ste_clips3d_rerender_check.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--rerender", type=Path, required=True, help="the re-render's --out folder (clips3d_picks.json)")
    ap.add_argument("--committed", type=Path, action="append", required=True,
                    help="a committed clips3d_picks.json of the same games (repeatable)")
    ap.add_argument("--only", action="append", default=[], help="check only this stem (repeatable)")
    ap.add_argument("--settings", type=Path, default=SETTINGS, help="the video settings the re-render used")
    return ap.parse_args(argv)


def expected(settings: Path) -> dict:
    """The real-time MP4's frame rate and end-hold frames of the video settings (``[realtime]``)."""
    rt = l5.realtime_settings(settings)
    return {"fps": int(rt["fps"]), "end_hold_frames": int(rt["end_hold_frames"])}


def _load(path: Path) -> dict:
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as err:
        raise Refused(f"{path}: {err!r}") from err
    if not isinstance(doc, dict) or not isinstance(doc.get("entries"), list):
        raise Refused(f"{path}: not a clips3d_picks.json (no entries list)")
    return doc


def committed_entries(paths: list[Path]) -> dict:
    """{stem: entry} over the committed records; one stem in two records with different outcome, end tick or result:
    refused."""
    out: dict = {}
    for p in paths:
        for e in _load(p)["entries"]:
            stem = e.get("stem")
            if stem in out and any(out[stem].get(k) != e.get(k) for k, _ in SAME):
                raise Refused(f"{stem} has two different committed records ({p} and an earlier --committed file)")
            out.setdefault(stem, e)
    return out


def decoded(path: Path) -> tuple[int, float]:
    """(frames, frames per second) of an MP4, every frame decoded."""
    import imageio.v2 as imageio

    reader = imageio.get_reader(str(path))
    try:
        fps = float(reader.get_meta_data()["fps"])
        return sum(1 for _ in reader), fps
    finally:
        reader.close()


def _files_of(e: dict) -> list[str]:
    names = []
    for f in (e.get("files") or {}).values():
        names += [f[k] for k in ("mp4",) if isinstance(f.get(k), str)]
        if isinstance(f.get("gif"), dict) and isinstance(f["gif"].get("file"), str):
            names.append(f["gif"]["file"])
        if isinstance(f.get("realtime"), dict) and isinstance(f["realtime"].get("file"), str):
            names.append(f["realtime"]["file"])
    return names


def check_game(e: dict, ref: dict | None, folder: Path, want: dict) -> dict:
    """One game: {stem, status, reasons, realtime: {camera: counts}, commit_files}."""
    stem = e.get("stem")
    reasons, counts = [], {}
    if ref is None:
        reasons.append(f"no committed record of {stem!r}")
    else:
        for key, word in SAME:
            if e.get(key) != ref.get(key):
                reasons.append(f"{word} {e.get(key)!r}, committed {ref.get(key)!r}")
    if "error" in e:
        reasons.append(f"the re-render recorded an error: {e['error']}")
    end = e.get("end_tick")
    game_frames = end + 1 if isinstance(end, int) and not isinstance(end, bool) else None
    total = None if game_frames is None else game_frames + want["end_hold_frames"]
    rt = e.get("realtime")
    if not isinstance(rt, dict):
        reasons.append("no real-time record (realtime) for the game")
    elif rt.get("game_frames") != game_frames or rt.get("end_hold_frames") != want["end_hold_frames"]:
        reasons.append(f"the game's real-time record: game_frames {rt.get('game_frames')!r}, end_hold_frames "
                       f"{rt.get('end_hold_frames')!r}; expected {game_frames}, {want['end_hold_frames']}")
    for cam in CAMERAS:
        f = (e.get("files") or {}).get(cam) or {}
        r = f.get("realtime")
        if not isinstance(r, dict):
            reasons.append(f"{cam}: no real-time MP4" + (f" ({f['realtime_error']})" if "realtime_error" in f else ""))
            continue
        for key, value in (("game_frames", game_frames), ("end_hold_frames", want["end_hold_frames"]),
                           ("fps", want["fps"])):
            if r.get(key) != value:
                reasons.append(f"{cam}: real-time record {key} {r.get(key)!r}, expected {value}")
        path = folder / str(r.get("file"))
        if not path.is_file():
            reasons.append(f"{cam}: real-time MP4 {r.get('file')!r} missing in {folder}")
            continue
        try:
            n, fps = decoded(path)
        except Exception as err:                  # noqa: BLE001  (a broken file fails the game)
            reasons.append(f"{cam}: {path.name} does not decode: {err!r}")
            continue
        counts[cam] = {"game_frames": r.get("game_frames"), "end_hold_frames": r.get("end_hold_frames"),
                       "fps": round(fps, 3), "decoded_frames": n}
        if n != total:
            reasons.append(f"{cam}: {path.name} decoded {n} frames, expected {total} (end tick + 1 = {game_frames} "
                           f"game frames, then {want['end_hold_frames']} held)")
        if abs(fps - want["fps"]) > 1e-6:
            reasons.append(f"{cam}: {path.name} plays at fps {fps:g}, expected {want['fps']}")
    ok = not reasons
    files = [n for n in _files_of(e) if (folder / n).is_file()] if ok else []
    return {"stem": stem, "status": "PASS" if ok else "FAIL", "reasons": reasons, "realtime": counts,
            "commit_files": files}


def main(argv: list[str] | None = None) -> int:
    args = parse(list(sys.argv[1:] if argv is None else argv))
    try:
        manifest = args.rerender / MANIFEST
        if not manifest.is_file():
            raise Refused(f"no {MANIFEST} in {args.rerender}")
        doc = _load(manifest)
        if doc.get("complete") is not True:
            raise Refused(f"{manifest} is not complete (the re-render did not finish)")
        ref = committed_entries(list(args.committed))
        want = expected(args.settings)
        entries = doc["entries"]
        have = [e.get("stem") for e in entries]
        missing = [s for s in args.only if s not in have]
        if missing:
            raise Refused(f"--only {missing}: not in the re-render ({have})")
        if args.only:
            entries = [e for e in entries if e.get("stem") in args.only]
        if not entries:
            raise Refused("no game to check")
    except (Refused, OSError, ValueError, KeyError) as err:
        print(f"refused: {err}", file=sys.stderr, flush=True)
        return EXIT_REFUSED
    games = [check_game(e, ref.get(e.get("stem")), args.rerender, want) for e in entries]
    out = {"what": ("HG-I V-rerender (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md section 6): each re-rendered "
                    "game against its committed record; a FAIL game's clips are not committed"),
           "rerender": str(args.rerender), "committed": [str(p) for p in args.committed], "expected": want,
           "games": games, "pass": [g["stem"] for g in games if g["status"] == "PASS"],
           "fail": [g["stem"] for g in games if g["status"] == "FAIL"]}
    seen = {g["stem"]: g["status"] for g in games}
    out["freeze_note"] = {s: seen.get(s, NOT_CHECKED) for s in FREEZE_NOTE_STEMS}
    out["complete"] = True                        # written last
    (args.rerender / REPORT).write_text(json.dumps(out, indent=1) + "\n")
    for g in games:
        say(f"{g['stem']}: {g['status']}" + (f" ({'; '.join(g['reasons'])})" if g["reasons"] else ""))
    code = EXIT_CONTROL_FAILED if out["fail"] else EXIT_DONE
    say(f"freeze note (b): {', '.join(f'{s} {v}' for s, v in out['freeze_note'].items())}")
    say(f"{len(out['pass'])} PASS, {len(out['fail'])} FAIL; {args.rerender / REPORT}; exit {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
