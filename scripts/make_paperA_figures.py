"""Bộ hình đánh số theo Paper A, để thầy so trực tiếp với bài (báo cáo lần 1).

Chạy:  .venv/bin/python scripts/make_paperA_figures.py [--no-learning]
Cần:   trọng số IRL của Mốc 5 (results/moc5_irl/<case>_seed<s>_W.npz) và seed đại diện
       (results/moc6/metrics.json). Hình 10/11, 18/19 học lại một seed (vài phút mỗi case).
Kết quả: results/paperA_figs/figNN_*.png, cùng số hình và cùng kiểu trục với Paper A:
  Case 1: 3 quỹ đạo, 4 ảnh chụp, 5 sai số bearing (trục tuyến tính, có ô phóng to 0–5 s),
          6 góc hướng, 7 tổng lực, 8 sai số vận tốc, 9 lực điều khiển, 10 ‖W‖, 11 sai số Bellman,
          12 kích thước đội hình (cả hai case)
  Case 2: 14, 15, 16, 17, 18, 19, 20 tương ứng
Chỉ có M1 (Method 1 của bài) và IRL (phương pháp của bài); Method 2–4 không tái tạo.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                          # noqa: E402
import numpy as np                                                       # noqa: E402
from matplotlib.patches import Polygon                                   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from src import plots                                                    # noqa: E402
from src.baselines.m1_model_based import M1Controller                    # noqa: E402
from src.config import load_case                                         # noqa: E402
from src.high_level.leaders import formation_scale                       # noqa: E402
from src.metrics import bearing_error                                    # noqa: E402
from src.sim.runner import run_closed_loop                               # noqa: E402
from make_report_figures import irl_controller                           # noqa: E402

OUT = ROOT / "results" / "paperA_figs"
METHODS = (("M1", "Method 1 (M1)", "#d62728"), ("IRL", "Our method (IRL, Paper A)", "#1a9e3f"))
SNAP_T = (10, 21, 32, 40)
SV_COL = ["#d62728", "#111111", "#1a9e3f", "#1f4fd6", "#f28e2b", "#8e44ad"]   # màu tàu như Hình 3/14
FIG_NO = {"case1": dict(traj=3, snap=4, yaw=6, vel=8, tau=9, W=10, bell=11),
          "case2": dict(traj=14, snap=15, yaw=16, vel=17, tau=20, W=18, bell=19)}
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.color": "#e4e3de"})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)
    print("  ", name, flush=True)


def vessel(ax, p, psi, col, size=2.2):
    """Tàu vẽ thành mũi tên tam giác theo hướng mũi."""
    c, s = np.cos(psi), np.sin(psi)
    pts = np.array([[1.0, 0], [-0.7, 0.55], [-0.4, 0], [-0.7, -0.55]]) * size
    R = np.array([[c, -s], [s, c]])
    ax.add_patch(Polygon(pts @ R.T + p, closed=True, fc=col, ec="white", lw=0.5, zorder=4))


def formation(ax, F, P, psi, size=2.2, edge_col="#111111"):
    for (i, j) in F.bearings:
        ax.plot(*P[[i - 1, j - 1]].T, "-", color=edge_col, lw=1.0, zorder=2)
    for k in range(F.n):
        vessel(ax, P[k], psi[k], SV_COL[k], size)


def inset(ax, t, curves, t1, ylim=None, loc=(0.35, 0.38, 0.45, 0.5)):
    ins = ax.inset_axes(list(loc))
    m = t <= t1
    for y, col in curves:
        ins.plot(t[m], y[m], color=col, lw=1.2)
    if ylim:
        ins.set_ylim(*ylim)
    ins.tick_params(labelsize=7)
    ax.indicate_inset_zoom(ins, edgecolor="#555555")
    return ins


def fig_traj(name, F, L, no):
    fig, ax = plt.subplots(figsize=(7, 6))
    t = L["t"]
    for k in range(F.n):
        ax.plot(*L["p"][:, k].T, "--" if k < F.nl else ":", color=SV_COL[k], lw=0.9, alpha=0.8,
                label=f"SV {k + 1}{' (leader)' if k < F.nl else ''}")
    for ts, lab in zip((0, 10, 21, 32, 40), ("Initial position t = 0 s", "Scale up t = 10 s",
                                              "Formation maintenance t = 21 s", "Scale down t = 32 s",
                                              "Final position t = 40 s")):
        kk = int(np.argmin(np.abs(t - ts)))
        formation(ax, F, L["p"][kk], L["psi"][kk], size=3.0)
        ax.annotate(lab, L["p"][kk].mean(0), xytext=(18, -18), textcoords="offset points", fontsize=8,
                    arrowprops=dict(arrowstyle="-", color="#777777", lw=0.6))
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title(f"Hình {no} ({name}): quỹ đạo đội hình, IRL", fontsize=11)
    save(fig, f"fig{no:02d}_{name}_trajectories.png")


def fig_snap(name, F, runs, no):
    fig, axs = plt.subplots(len(SNAP_T), len(runs), figsize=(3.2 * len(runs) + 0.6, 2.9 * len(SNAP_T)))
    for r, ts in enumerate(SNAP_T):
        span = None
        for c, (key, lab, _) in enumerate(METHODS):
            L = runs[key]
            kk = int(np.argmin(np.abs(L["t"] - ts)))
            ax = axs[r, c]
            formation(ax, F, L["p_star"][kk], L["psi"][kk], size=0, edge_col="#bbbbbb")
            formation(ax, F, L["p"][kk], L["psi"][kk], size=2.0)
            if span is None:
                ctr, half = L["p_star"][kk].mean(0), np.ptp(L["p_star"][kk], axis=0).max() / 2 + 6
                span = (ctr, half)
            ax.set_xlim(span[0][0] - span[1], span[0][0] + span[1])
            ax.set_ylim(span[0][1] - span[1], span[0][1] + span[1])
            ax.set_aspect("equal")
            ax.set_title(f"{lab.split(' (')[0]}, t = {ts} s", fontsize=9)
            ax.tick_params(labelsize=7)
    fig.suptitle(f"Hình {no} ({name}): ảnh chụp đội hình (xám: đội hình đích p*)", fontsize=11)
    save(fig, f"fig{no:02d}_{name}_snapshots.png")


def fig_bearing(all_runs):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    for ax, (name, (F, runs)) in zip(axs, all_runs.items()):
        curves = []
        for key, lab, col in METHODS:
            L = runs[key]
            e = np.array([bearing_error(p, F.bearings) for p in L["p"]])
            ax.plot(L["t"], e, color=col, lw=1.4, label=lab)
            curves.append((e, col))
        t = runs["IRL"]["t"]
        ax.set_ylim(0, 1.15 * max(c[0].max() for c in curves))
        inset(ax, t, curves, 5.0)
        ax.set_xlabel("Time (Seconds)")
        ax.set_ylabel("Bearing error ||g − g*||")
        ax.legend(fontsize=8, loc="upper right")
        ax.set_title(f"({'a' if name == 'case1' else 'b'}) {name}", fontsize=10)
    fig.suptitle("Hình 5: sai số bearing (trục tuyến tính, ô phóng to 0–5 s)", fontsize=11)
    save(fig, "fig05_bearing_error.png")


def fig_yaw(name, F, runs, no):
    fol = F.followers
    nc = 2
    nr = int(np.ceil(len(fol) / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(11, 3.6 * nr), squeeze=False)
    for a, k in enumerate(fol):
        ax = axs[a // nc, a % nc]
        curves = []
        for key, lab, col in METHODS:
            L = runs[key]
            ax.plot(L["t"], L["psi"][:, k - 1], color=col, lw=1.4, label=lab)
            curves.append((L["psi"][:, k - 1], col))
        ax.axhline(F.psi0, ls=":", color="#555555", lw=1.0, label="ψ₀ = π/4")
        inset(ax, runs["IRL"]["t"], curves, 5.0)
        ax.set_xlabel("Time (Seconds)")
        ax.set_ylabel(f"ψ{k} (rad)")
        ax.set_title(f"Yaw angle of SV {k}", fontsize=10)
        ax.legend(fontsize=7, loc="lower right")
    for a in range(len(fol), nr * nc):
        axs[a // nc, a % nc].axis("off")
    fig.suptitle(f"Hình {no} ({name}): góc hướng của follower", fontsize=11)
    save(fig, f"fig{no:02d}_{name}_yaw.png")


def effort(L):
    dt = L["t"][1] - L["t"][0]
    return float(np.abs(L["tau"]).sum() * dt)


def fig_effort(all_runs):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, (name, (F, runs)) in zip(axs, all_runs.items()):
        vals = [effort(runs[k]) for k, _, _ in METHODS]
        ax.bar(range(1, len(METHODS) + 1), vals, color=[c for _, _, c in METHODS])
        ax.set_xticks(range(1, len(METHODS) + 1), [lab.split(" (")[0] for _, lab, _ in METHODS], fontsize=8)
        ax.set_ylabel("Applied torque to every agent")
        ax.set_title(f"({'a' if name == 'case1' else 'b'}) {name}", fontsize=10)
        for x, v in enumerate(vals, 1):
            ax.text(x, v, f"{v:.3g}", ha="center", va="bottom", fontsize=8)
    fig.suptitle("Hình 7: tổng lực Σ_i Σ_{u,v,r} ∫|τ| dt của cả đội", fontsize=11)
    save(fig, "fig07_control_effort.png")


def fig_vel(name, F, runs, no):
    axes = ("x-axis (m/s)", "y-axis (m/s)", "Yaw angle (rad/s)")
    fig, axs = plt.subplots(len(METHODS), 3, figsize=(14, 3.3 * len(METHODS)), squeeze=False)
    for r, (key, lab, _) in enumerate(METHODS):
        L = runs[key]
        for c in range(3):
            ax = axs[r, c]
            curves = []
            for a, k in enumerate(F.followers):
                y = L["z_ups"][:, a, c]
                ax.plot(L["t"], y, color=SV_COL[k - 1], lw=1.1, label=f"z_υ,{k}")
                curves.append((y, SV_COL[k - 1]))
            inset(ax, L["t"], curves, 1.0)
            ax.set_xlabel("Time (Seconds)")
            ax.set_ylabel(axes[c])
            ax.set_title(f"{lab.split(' (')[0]}: ({'abc'[c]}) {axes[c].split(' (')[0]}", fontsize=9)
            ax.legend(fontsize=7, loc="lower right")
    fig.suptitle(f"Hình {no} ({name}): sai số bám vận tốc của follower", fontsize=11)
    save(fig, f"fig{no:02d}_{name}_velocity_error.png")


def fig_tau(name, F, runs, no):
    axes = ("τ_u (N)", "τ_v (N)", "τ_r (N·m)")
    fig, axs = plt.subplots(len(METHODS), 3, figsize=(14, 3.3 * len(METHODS)), squeeze=False)
    for r, (key, lab, _) in enumerate(METHODS):
        L = runs[key]
        for c in range(3):
            ax = axs[r, c]
            for a, k in enumerate(F.followers):
                ax.plot(L["t"], L["tau"][:, a, c], color=SV_COL[k - 1], lw=1.0, label=f"SV {k}")
            y = L["tau"][L["t"] >= 1.0, :, c]
            pad = 0.15 * (y.max() - y.min() + 1e-9)
            ax.set_ylim(y.min() - pad, y.max() + pad)           # bỏ đỉnh t < 1 s để thấy dạng xác lập như Hình 9
            ax.set_xlabel("Time (Seconds)")
            ax.set_ylabel(axes[c])
            ax.set_title(f"{lab.split(' (')[0]}: ({'abc'[c]}) {['x-axis', 'y-axis', 'Yaw angles'][c]}", fontsize=9)
            ax.legend(fontsize=7)
    fig.suptitle(f"Hình {no} ({name}): lực điều khiển của follower (trục y cắt bỏ quá độ t < 1 s)", fontsize=11)
    save(fig, f"fig{no:02d}_{name}_control_input.png")


def fig_scale(all_runs):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    for ax, (name, (F, runs)) in zip(axs, all_runs.items()):
        L = runs["IRL"]
        s = np.array([formation_scale(p, False) for p in L["p"]])
        ss = np.array([formation_scale(p, False) for p in L["p_star"]])
        ax.plot(L["t"], ss, "--", color="#111111", lw=1.4, label="s(η*)")
        ax.plot(L["t"], s, color="#d62728", lw=1.4, label="s(η)")
        inset(ax, L["t"], [(ss, "#111111"), (s, "#d62728")], 1.5, loc=(0.4, 0.07, 0.28, 0.4))
        ax.set_xlabel("Time (Seconds)")
        ax.set_ylabel("Formation scale")
        ax.legend(fontsize=8, loc="upper right")
        ax.set_title(f"({'a' if name == 'case1' else 'b'}) {name}, IRL", fontsize=10)
    fig.suptitle("Hình 12: kích thước đội hình mong muốn và thực tế", fontsize=11)
    save(fig, "fig12_formation_scale.png")


def fig_learning(name, seed, no_W, no_bell):
    from run_irl import train
    cfg = load_case(ROOT / "config" / f"{name}.yaml")
    followers = list(range(cfg["graph"]["n_leaders"] + 1, cfg["n"] + 1))
    _, hist, _, _ = train(cfg, {}, followers, seed=seed)
    for no, key, yl, fname in ((no_W, "norm_W", "||Ŵ||", "weights"),
                               (no_bell, "bellman_val", "||δ|| (Bellman error)", "bellman")):
        nc = 2
        nr = int(np.ceil(len(hist) / nc))
        fig, axs = plt.subplots(nr, nc, figsize=(10, 3.4 * nr), squeeze=False)
        for a, (i, h) in enumerate(hist.items()):
            ax = axs[a // nc, a % nc]
            y = np.asarray(h[key], float)
            ax.plot(np.arange(1, len(y) + 1), y, "-o", color="#1f4fd6", ms=4)
            ax.plot(h["picked_iter"], y[h["picked_iter"] - 1], "*", ms=13, color="#d62728",
                    label=f"vòng được chọn ({h['batches']} lô dữ liệu)")
            ax.set_xlabel("Step of iteration")
            ax.set_ylabel(yl)
            ax.set_title(f"SV {i}", fontsize=10)
            ax.legend(fontsize=7)
        for a in range(len(hist), nr * nc):
            axs[a // nc, a % nc].axis("off")
        what = "hội tụ của trọng số" if key == "norm_W" else "sai số Bellman (dữ liệu giữ lại)"
        fig.suptitle(f"Hình {no} ({name}, seed {seed}): {what} theo vòng lặp", fontsize=11)
        save(fig, f"fig{no:02d}_{name}_{fname}.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads((ROOT / "results" / "moc6" / "metrics.json").read_text())
    all_runs = {}
    for name in ("case1", "case2"):
        cfg = load_case(ROOT / "config" / f"{name}.yaml")
        seed = rep[name]["representative_seed"]
        runs = {"M1": run_closed_loop(cfg, M1Controller()),
                "IRL": run_closed_loop(cfg, irl_controller(name, seed, cfg))}
        F = runs["IRL"]["formation"]
        all_runs[name] = (F, runs)
        e0 = bearing_error(runs["IRL"]["p"][0], F.bearings)
        print(f"{name}: seed {seed}, e(0) = {e0:.3f}", flush=True)
        n = FIG_NO[name]
        fig_traj(name, F, runs["IRL"], n["traj"])
        fig_snap(name, F, runs, n["snap"])
        fig_yaw(name, F, runs, n["yaw"])
        fig_vel(name, F, runs, n["vel"])
        fig_tau(name, F, runs, n["tau"])
    fig_bearing(all_runs)
    fig_effort(all_runs)
    fig_scale(all_runs)
    if "--no-learning" not in sys.argv:
        for name in ("case1", "case2"):
            n = FIG_NO[name]
            fig_learning(name, rep[name]["representative_seed"], n["W"], n["bell"])


if __name__ == "__main__":
    main()
