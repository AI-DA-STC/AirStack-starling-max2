import sys, copy, tomllib, numpy as np, torch
from pathlib import Path
sys.path.insert(0, "source")
from svg_training.ste import export, skill_net, exploit
side = sys.argv[1]
src = {"guard": "runs/2026-11-30_ste_ls11r_distil_1p15_guard_b", "strike": "runs/2026-11-30_ste_ls11r_distil_1p15_strike"}[side]
out = f"runs/2026-11-30_ste_ls13r_export_1p15_{side}"
path = Path(f"{src}/skill_net_{side}.pt")
pm = skill_net.read_skill_net_meta(path)
cfg = exploit.load_game_cfg_file(Path(pm["game_file"]))
net, _ = skill_net.load_skill_net(path, team=side, skills=list(pm["skills"]), cfg=cfg, device="cpu")
meta = tomllib.loads(open(f"{out}/interface.toml").read())
sn = meta["skill_net"]; k = int(sn["k"])
obs = np.asarray([r["obs"] for r in meta["skill_net_golden"]], np.float32); g, m = obs.shape[:2]
want = np.asarray([r["commands"] for r in meta["skill_net_golden"]], np.float32).reshape(g*m*k, 4)
rows = np.repeat(obs.reshape(g*m, -1), k, 0); slot = np.repeat(np.tile(np.arange(m), g), k).astype(np.int64)
z = np.tile(np.arange(k), g*m).astype(np.int64)
got = export.run_skill_net(f"{out}/{sn['file']}", rows, slot, z, int(sn["slot_width"]), k)
with torch.no_grad():
    t_fwd = net(torch.from_numpy(rows), torch.from_numpy(slot), torch.from_numpy(z)).numpy()
    n64 = copy.deepcopy(net).double()
    ref = n64(torch.from_numpy(rows).double(), torch.from_numpy(slot), torch.from_numpy(z)).numpy()
    ref_all = skill_net.all_codes(n64, torch.from_numpy(obs).double()).reshape(g*m*k, 4).numpy()
print("float64 forward vs float64 all_codes:", np.abs(ref-ref_all).max())
cands = {"golden (torch all_codes f32)": want, "torch forward f32": t_fwd, **got}
for name, v in cands.items():
    d = np.abs(v.astype(np.float64)-ref)
    print(f"{name:32s} vs float64: max {d.max():.2e}  per code max:", " ".join(f"{d[z==c].max():.1e}" for c in range(k)))
d = np.abs(got["onnxruntime"].astype(np.float64)-want)
print("onnxruntime vs golden per code:", " ".join(f"{d[z==c].max():.1e}" for c in range(k)))
print("skills:", list(net.skills))
print("|pre-clamp| check: max |ref|", np.abs(ref).max())
for name, v in got.items():
    print(f"{name} vs golden: max {np.abs(v.astype(np.float64)-want).max():.2e}")
