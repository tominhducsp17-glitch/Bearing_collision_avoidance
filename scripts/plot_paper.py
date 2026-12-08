"""Hình của bài từ kết quả của scripts/run_paper.py (CLAUDE.md, nguyên tắc 6). Nhãn tiếng Anh (hình vào bài).

Mỗi hình = một (case, kịch bản):
  - mỗi phương pháp một hàng bản đồ trong hệ trục của kênh (gốc c(0), trục x theo v_c): chụp đội hình mỗi
    `--every` giây, cạnh bearing nối các tàu, tàu là mũi tên theo hướng mũi (leader đỏ, follower xanh),
    chấm đỏ = tàu thật vi phạm d_safe;
  - hàng dưới: khoảng cách tới bờ/vật cản (ngưỡng d_safe), khoảng cách giữa tàu (ngưỡng d_min),
    s/s_nom (ngưỡng s_min), κ(t), sai số bám ε(t) (ngang: ε giả định).
Chạy: .venv/bin/python scripts/plot_paper.py main --case case1 --scen S1 --methods fixed_cbf brake_exact_bv2 [--ctrl IRL]
Ra:   results/paper/<thí nghiệm>/fig_<case>_<scen>_<ctrl>.png và .pdf
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import matplotlib                                            # noqa: E402
matplotlib.use("Agg")
import matplotlib.patches as mp                              # noqa: E402
import matplotlib.pyplot as plt                              # noqa: E402
from matplotlib.lines import Line2D                          # noqa: E402

from src.config import load_case                             # noqa: E402
from src.experiments import D_SAFE, T0, load_methods         # noqa: E402
from src.scenarios import scenario                           # noqa: E402
from src.sim.runner import Formation                         # noqa: E402

LEAD_C, FOL_C, EDGE_C = "#d62728", "#1f77b4", "#555555"
# one fixed colour per method (categorical order of the dataviz reference palette; colour follows the method,
# never its position in --methods)
METH_COLOR = {"brake_exact_bv2_nofilter": "#2a78d6", "brake_exact_def": "#eb6834", "fixed_cbf": "#1baf7a",
              "percbf": "#eda100", "qp_b13": "#e87ba4", "brake_b13": "#008300", "brake_bff_bv2": "#6250d6"}
METH_C = ["#7f7f7f", "#8c564b", "#17becf"]                     # fallback for methods outside the final list
mcol = lambda m, i: METH_COLOR.get(m, METH_C[i % len(METH_C)])
REP_SEED = {"case1": 6, "case2": 5}
XLIM = {"S1": (-5, 200), "S2": (20, 150), "S2b": (20, 150)}
SCEN_NAME = {"S1": "S1: narrow channel", "S2": "S2: obstacle on a leader's path",
             "S2b": "S2b: obstacle on a follower's path"}


def frame(F, cfg):
    p_l = np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float)
    c0 = F.C @ p_l.ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    return c0, u, np.array([-u[1], u[0]])


def to_frame(X, c0, u, n):
    X = np.asarray(X) - c0
    return np.stack([X @ u, X @ n], axis=-1)


def vessel(ax, xy, yaw, color, L=1.8):
    c, s = np.cos(yaw), np.sin(yaw)
    tri = np.array([[L, 0], [-0.6 * L, 0.5 * L], [-0.6 * L, -0.5 * L]]) @ np.array([[c, -s], [s, c]]).T + xy
    ax.fill(tri[:, 0], tri[:, 1], color=color, ec="k", lw=0.4, zorder=5)


def draw_map(ax, d, scen, item, F, c0, u, n, title, every):
    xlim = XLIM[scen]
    yaw0 = np.arctan2(u[1], u[0])
    if scen == "S1":
        xi = np.linspace(*xlim, 400)
        w = item.w(xi)[0]
        ax.fill_between(xi, w, 80, color="#c8b88a", zorder=1)
        ax.fill_between(xi, -80, -w, color="#c8b88a", zorder=1)
        ax.plot(xi, w - D_SAFE, ":", color="#8a7a4a", lw=0.8)
        ax.plot(xi, -w + D_SAFE, ":", color="#8a7a4a", lw=0.8)
        ylim = (-item.W0 - 2, item.W0 + 2)
    else:
        oc = to_frame(item.o, c0, u, n)
        ax.add_patch(mp.Circle(oc, item.R, color="#4d4d4d", zorder=4))
        ax.add_patch(mp.Circle(oc, item.R + D_SAFE, fill=False, ls=":", ec="#4d4d4d", zorder=4))
        ylim = (-20, 20)
    ax.set_facecolor("#dbe9f6")
    P = to_frame(d["p"], c0, u, n)
    t = d["t"]
    for q in range(P.shape[1]):
        ax.plot(P[:, q, 0], P[:, q, 1], color=LEAD_C if q < F.nl else FOL_C, lw=0.6, alpha=0.5, zorder=2)
    last_x = -np.inf
    for ts in np.arange(0, t[-1] + 1e-9, every):
        k = int(np.argmin(np.abs(t - ts)))
        Pk = P[k]
        if not (xlim[0] - 5 <= Pk[:, 0].mean() <= xlim[1] + 5):
            continue
        for (i, j) in F.bearings:
            ax.plot(*Pk[[i - 1, j - 1]].T, color=EDGE_C, lw=0.8, zorder=3)
        for q in range(P.shape[1]):
            vessel(ax, Pk[q], d["psi"][k, q] - yaw0, LEAD_C if q < F.nl else FOL_C)
        if Pk[:, 0].mean() - last_x > 9:
            ax.text(Pk[:, 0].mean(), ylim[1] - 2.5, f"{ts:.0f} s", ha="center", fontsize=7, color="#333")
            last_x = Pk[:, 0].mean()
    clr = d["clr"]
    bad = clr < D_SAFE - 1e-6
    if bad.any():
        ax.scatter(P[bad][:, 0], P[bad][:, 1], s=10, color="red", zorder=6)
        kq = np.unravel_index(np.argmin(clr), clr.shape)
        ax.annotate(f"violation\n(clearance {clr[kq]:.2f} m)", P[kq], xytext=(P[kq][0] - 25, ylim[0] + 3),
                    fontsize=8, color="red", arrowprops=dict(arrowstyle="->", color="red"), zorder=7)
    ax.set_xlim(*xlim), ax.set_ylim(*ylim), ax.set_aspect("equal")
    ax.set_title(title, fontsize=10), ax.set_xlabel("along the channel (m)"), ax.set_ylabel("lateral (m)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp")
    ap.add_argument("--case", default="case1")
    ap.add_argument("--scen", default="S1")
    ap.add_argument("--methods", nargs="+", required=True)
    ap.add_argument("--ctrl", default="IRL")
    ap.add_argument("--every", type=float, default=3.0)
    ap.add_argument("--out", default=None, help="output folder (default: results/paper/<exp>)")
    a = ap.parse_args()
    out = ROOT / "results" / "paper" / a.exp
    M = load_methods()
    cfg = load_case(ROOT / "config" / f"{a.case}.yaml")
    F = Formation(cfg)
    _, item = scenario(F, cfg, a.scen)
    c0, u, n = frame(F, cfg)
    suf = f"_s{REP_SEED[a.case]}" if a.ctrl == "IRL" else ""
    data, met = {}, {}
    for m in a.methods:
        tag = f"{a.case}_{a.scen}_{m}_{a.ctrl}{suf}"
        data[m] = np.load(out / "npz" / f"{tag}.npz")
        met[m] = json.loads((out / "runs" / f"{tag}.json").read_text())
    k = len(a.methods)
    fig = plt.figure(figsize=(15, 3.6 * k + 3.4))
    gs = fig.add_gridspec(k + 1, 5, height_ratios=[1.15] * k + [1.0], hspace=0.5, wspace=0.35)
    for r, m in enumerate(a.methods):
        mt = met[m]
        ok = "safe" if mt["clear_ok_T0"] and mt["pair_ok_T0"] else "VIOLATED"
        draw_map(fig.add_subplot(gs[r, :]), data[m], a.scen, item, F, c0, u, n,
                 f"{M[m]['label']} | clearance ≥ {mt['clear_min_T0']:.2f} m, inter-vessel ≥ {mt['pair_min_T0']:.1f} m "
                 f"(t ≥ {T0:.0f} s): {ok}", a.every)
    s_min = 0.35
    panels = [("clearance to hazard (m)", D_SAFE), ("min inter-vessel distance (m)", cfg["safety"]["d_min"]),
              ("formation size s/s_nom", s_min), ("forward-speed factor κ", None), ("tracking error ε(t) (m)", None)]
    for c, (ttl, thr) in enumerate(panels):
        ax = fig.add_subplot(gs[k, c])
        for i, m in enumerate(a.methods):
            d, col = data[m], mcol(m, i)
            if c == 0:
                ax.plot(d["t"], d["clr"].min(axis=1), color=col, lw=1.2)
            elif c == 1:
                ax.plot(d["t"], d["dpair"], color=col, lw=1.2)
            elif c == 2:
                ax.plot(d["law_t"], d["s"] / d["s"][0], color=col, lw=1.2)
            elif c == 3:
                ax.plot(d["law_t"], d["kappa"], color=col, lw=1.2)
            else:
                ax.plot(d["t"], d["eps"], color=col, lw=1.2)
                ax.axhline(met[m]["eps_assumed"], color=col, lw=0.7, ls="--")
        if thr is not None:
            ax.axhline(thr, color="r", lw=0.9, ls=":")
        if c == 4:
            ax.axvline(T0, color="k", lw=0.6, ls=":")
        if c == 0 and a.scen == "S1":
            ax.set_ylim(-3, 12)
        ax.set_title(ttl, fontsize=9), ax.set_xlabel("t (s)"), ax.grid(alpha=0.3)
    handles = [Line2D([], [], color=mcol(m, i), lw=1.5, label=M[m]["label"]) for i, m in enumerate(a.methods)]
    handles += [Line2D([], [], color="r", ls=":", label="threshold"),
                Line2D([], [], marker=">", color="w", markerfacecolor=LEAD_C, markersize=9, label="leader"),
                Line2D([], [], marker=">", color="w", markerfacecolor=FOL_C, markersize=9, label="follower"),
                Line2D([], [], marker="o", color="w", markerfacecolor="red", markersize=6, label="violation")]
    fig.legend(handles=handles, loc="lower center", ncol=min(len(handles), 7), fontsize=9, frameon=False)
    fig.suptitle(f"{a.case.replace('case', 'Case ')} ({F.n} vessels), {SCEN_NAME[a.scen]}, low level {a.ctrl}", fontsize=13)
    od = Path(a.out) if a.out else out
    od.mkdir(parents=True, exist_ok=True)
    base = od / f"fig_{a.case}_{a.scen}_{a.ctrl}"
    fig.savefig(f"{base}.png", dpi=130, bbox_inches="tight")
    fig.savefig(f"{base}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"{base}.png")


if __name__ == "__main__":
    main()
