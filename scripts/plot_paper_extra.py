"""Hình (3)–(5) của bài (B3, docs/PLAN_phase3.md) từ kết quả `final` của scripts/run_paper.py. Nhãn tiếng Anh.

  (3) leader:     s/s_nom (ngưỡng s_min), κ(t), β(t) (ngưỡng ±β_max), tốc độ đổi |κ̇|/κ̇_max, |β̇|/β̇_max (ngưỡng 1),
                  cho mode (a) và mode (b), seed đại diện, mọi kịch bản của một case.
  (4) tracking:   ‖p − p_d‖(t) của mọi seed IRL, so với ε_cal (biên đã dùng) và ε_UUB (chặn lý thuyết, miền riêng); trục log.
  (5) Monte Carlo: box plot khoảng cách nhỏ nhất tới bờ/vật cản (ngưỡng d_safe) và thời gian qua, theo phương pháp × kịch bản.
Chạy: .venv/bin/python scripts/plot_paper_extra.py [final]     -> results/paper/figs/*.png, *.pdf
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import matplotlib                                            # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402

from src.config import load_case                             # noqa: E402
from src.experiments import D_SAFE, LAWS, T0, load_methods   # noqa: E402
from src.sim.runner import Formation                         # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from plot_paper import METH_COLOR, REP_SEED                  # noqa: E402

SHORT = {"brake_exact_bv2_nofilter": "Ours (b)", "brake_exact_def": "Ours (a)", "fixed_cbf": "Fixed+CBF",
         "percbf": "Per-leader CBF", "qp_b13": "QP+Eq.(13)", "brake_b13": "Ours leader+Eq.(13)",
         "brake_bff_bv2": "Ours (b), distr."}
CASES = {"case1": ["S1", "S2", "S2b"], "case2": ["S1", "S2", "S2b"]}
INK, MUTED, THR = "#222222", "#888888", "#c0392b"
plt.rcParams.update({"axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.png", dpi=150, bbox_inches="tight")
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(out / f"{name}.png")


def law_params(case, method, M):
    cfg = load_case(ROOT / "config" / f"{case}.yaml")
    F = Formation(cfg)
    law = LAWS["brake"](F, [], [D_SAFE] * F.n, **(M[method].get("leader_params") or {}))
    return law.rate_kappa, law.rate_beta, law.p["beta_max"], law.p["s_min_frac"]


def fig_leader(exp, out, M, case):
    meths = ["brake_exact_bv2_nofilter", "brake_exact_def"]
    scens = CASES[case]
    fig, ax = plt.subplots(len(scens), 4, figsize=(14, 2.6 * len(scens)), squeeze=False)
    for r, scen in enumerate(scens):
        for m in meths:
            f = ROOT / "results" / "paper" / exp / "npz" / f"{case}_{scen}_{m}_IRL_s{REP_SEED[case]}.npz"
            if not f.exists():
                continue
            d = np.load(f)
            rk, rb, bmax, smin = law_params(case, m, M)
            t, c = d["law_t"], METH_COLOR[m]
            ax[r, 0].plot(t, d["s"] / d["s"][0], color=c, lw=1.5, label=SHORT[m])
            ax[r, 0].axhline(smin, color=THR, ls=":", lw=0.9)
            ax[r, 1].plot(t, d["kappa"], color=c, lw=1.5)
            ax[r, 2].plot(t, d["beta"], color=c, lw=1.5)
            for sgn in (-1, 1):
                ax[r, 2].axhline(sgn * bmax, color=c, ls=":", lw=0.9)
            dt = np.diff(t)
            ax[r, 3].plot(t[1:], np.abs(np.diff(d["kappa"])) / dt / rk, color=c, lw=1.2)
            ax[r, 3].plot(t[1:], np.abs(np.diff(d["beta"])) / dt / rb, color=c, lw=1.2, ls="--")
        ax[r, 3].axhline(1.0, color=THR, ls=":", lw=0.9)
        ax[r, 0].set_ylabel(f"{scen}\ns / s_nom")
        for k, ttl in enumerate(["formation size s/s_nom (dotted: s_min)", "forward-speed factor κ",
                                 "scaling rate β (dotted: ±β_max)", "rate of change / limit (solid κ, dashed β)"]):
            if r == 0:
                ax[r, k].set_title(ttl, fontsize=9)
            ax[r, k].grid(alpha=0.25)
            if r == len(scens) - 1:
                ax[r, k].set_xlabel("t (s)")
    ax[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle(f"{case.replace('case', 'Case ')}: leader law (representative IRL seed)", fontsize=11)
    fig.tight_layout()
    save(fig, out, f"fig3_leader_{case}")


def fig_tracking(exp, out, M):
    U = json.loads((ROOT / "results" / "eps_uub.json").read_text())["summary"]
    eps = json.loads((ROOT / "results" / "paper" / "calib" / "eps.json").read_text())
    m = "brake_exact_bv2_nofilter"
    fig, ax = plt.subplots(2, 3, figsize=(13, 6.2), sharey=True)
    for r, case in enumerate(CASES):
        for k, scen in enumerate(CASES[case]):
            a = ax[r, k]
            for f in sorted((ROOT / "results" / "paper" / exp / "npz").glob(f"{case}_{scen}_{m}_IRL_s*.npz")):
                d = np.load(f)
                a.plot(d["t"], np.maximum(d["eps"], 1e-3), color=METH_COLOR[m], lw=0.7, alpha=0.6)
            ec = eps[f"{case}|{scen}|IRL|{m}"]
            eu = U[case]["own"]["b_pos_H1"][1]
            a.axhline(ec, color=INK, ls="--", lw=1.0)
            a.axhline(eu, color=THR, ls=":", lw=1.2)
            a.axvline(T0, color=MUTED, lw=0.6)
            a.text(39.5, ec * 1.12, f"ε_cal = {ec:.2f} m (margin used)", ha="right", fontsize=8, color=INK)
            a.text(39.5, eu * 1.12, f"ε_UUB = {eu:.1f} m (theory)", ha="right", fontsize=8, color=THR)
            a.set_yscale("log"), a.set_ylim(1e-2, 40), a.grid(alpha=0.25, which="both")
            a.set_title(f"{case.replace('case', 'Case ')}, {scen}", fontsize=9)
            if k == 0:
                a.set_ylabel("‖p − p_d‖ (m), all 10 IRL seeds")
            if r == 1:
                a.set_xlabel("t (s)")
    fig.suptitle("Ours, mode (b): tracking error of the real vessels vs the calibrated and the theoretical radius", fontsize=11)
    fig.tight_layout()
    save(fig, out, "fig4_tracking_eps")


def fig_mc(exp, out, M, methods):
    runs = [json.loads(f.read_text()) for f in (ROOT / "results" / "paper" / exp / "runs").glob("*_IRL_s*.json")]
    runs = [r for r in runs if "diverged" not in r]
    cols = [(c, s) for c in CASES for s in CASES[c]]
    fig, ax = plt.subplots(2, len(cols), figsize=(2.6 * len(cols), 7.2), squeeze=False)
    for k, (case, scen) in enumerate(cols):
        for row, key in enumerate(("clear_min_T0", "t_pass")):
            a = ax[row, k]
            for i, m in enumerate(methods):
                v = [r[key] for r in runs if r["case"] == case and r["scen"] == scen and r["method"] == m]
                stuck = sum(x is None for x in v)
                v = [x for x in v if x is not None]
                if v:
                    bp = a.boxplot([v], positions=[i], widths=0.6, patch_artist=True, showfliers=True,
                                   medianprops={"color": INK, "lw": 1.2}, flierprops={"ms": 3})
                    bp["boxes"][0].set(facecolor=METH_COLOR[m], alpha=0.85, edgecolor=INK, lw=0.6)
                if stuck and row == 1:                     # x in data, y in axes coordinates (does not move the limits)
                    a.text(i, 0.02, f"{stuck}/{stuck + len(v)} stuck", transform=a.get_xaxis_transform(),
                           ha="center", va="bottom", fontsize=7, rotation=90, color=THR)
            if row == 0:
                a.axhline(D_SAFE, color=THR, ls=":", lw=1.0)
                a.set_title(f"{case.replace('case', 'Case ')}, {scen}", fontsize=9)
            a.set_xticks(range(len(methods)))
            a.set_xticklabels([SHORT[m] for m in methods], rotation=60, ha="right", fontsize=7)
            a.grid(alpha=0.25, axis="y")
        ax[0, 0].set_ylabel("min clearance to hazard (m), t ≥ 8 s\n(dotted: d_safe)")
        ax[1, 0].set_ylabel("time to pass (s)")
    fig.suptitle("Monte Carlo over 10 IRL seeds", fontsize=11)
    fig.tight_layout()
    save(fig, out, "fig5_montecarlo")


def main():
    exp = sys.argv[1] if len(sys.argv) > 1 else "final"
    out = ROOT / "results" / "paper" / "figs"
    M = load_methods()
    methods = ["brake_exact_bv2_nofilter", "brake_exact_def", "brake_bff_bv2", "brake_b13", "qp_b13", "fixed_cbf", "percbf"]
    for case in CASES:
        fig_leader(exp, out, M, case)
    fig_tracking(exp, out, M)
    fig_mc(exp, out, M, methods)


if __name__ == "__main__":
    main()
