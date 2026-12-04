"""M1 khi mô hình danh định sai (phụ lục của báo cáo tái tạo, docs/phase1_replication/report_paperA.md).

Chạy:  .venv/bin/python scripts/run_m1_mismatch.py     (khoảng 3 phút)
Kết quả: results/m1_mismatch/{table.md, metrics.json, <case>_mismatch.png}

Plant giữ nguyên. M1 tính lực từ mô hình danh định M_n = (1+e_M)M, C_n = (1+e_M)C, D_n = (1+e_D)D.
IRL không dùng mô hình (học từ dữ liệu của plant thật, Mốc 5), nên chạy một lần cho mỗi seed
và dùng làm đường so sánh: trung vị [min, max] trên 10 seed.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from src import plots                                                    # noqa: E402
from src.baselines.m1_model_based import M1Controller, K_L21                    # noqa: E402
from src.config import load_case                                         # noqa: E402
from src.metrics import bearing_error, rmse                              # noqa: E402
from src.sim.runner import run_closed_loop                               # noqa: E402

OUT = ROOT / "results" / "m1_mismatch"
LEVELS = [(-0.3, -0.3), (-0.2, -0.2), (-0.1, -0.1), (0.0, 0.0), (0.1, 0.1), (0.2, 0.2), (0.3, 0.3),
          (0.3, -0.3), (-0.3, 0.3)]
N_SEEDS = 10


def _run(name, ctrl, arg):
    from make_report_figures import irl_controller
    cfg = load_case(ROOT / "config" / f"{name}.yaml")
    if ctrl == "IRL":
        c = irl_controller(name, arg, cfg)
    else:                                   # "M1" = gains of [L21]; "M1x10" = 10x those gains
        c = M1Controller(k=np.array(K_L21) * (10.0 if ctrl == "M1x10" else 1.0), model_error=arg)
    try:
        L = run_closed_loop(cfg, c)
    except FloatingPointError as ex:
        return {"diverged": str(ex)}
    F, t = L["formation"], L["t"]
    fol = np.asarray(F.followers) - 1
    e = np.array([bearing_error(p, F.bearings) for p in L["p"]])
    eps = np.linalg.norm(L["p"][:, fol] - L["p_d"], axis=-1).max(axis=1)
    late = t > 30
    return {"RMSE": rmse(t, e), "eps_max_t>=5": float(eps[t >= 5].max()),
            "z_u_late": float(np.abs(L["z_ups"][late, :, 0]).mean()),
            "z_r_late": float(np.abs(L["z_ups"][late, :, 2]).mean()),
            "psi_end": float(np.abs(L["psi"][-1, fol] - F.psi0).max()),
            "max_tau": float(np.abs(L["tau"]).max()),
            "effort": float(np.trapezoid(np.abs(L["tau"]).sum(axis=(1, 2)), t))}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(n, m, lv) for n in ("case1", "case2") for m in ("M1", "M1x10") for lv in LEVELS] + \
           [(n, "IRL", s) for n in ("case1", "case2") for s in range(N_SEEDS)]
    with ProcessPoolExecutor(12) as ex:
        res = dict(zip(jobs, ex.map(_run, *zip(*jobs))))
    (OUT / "metrics.json").write_text(json.dumps({str(k): v for k, v in res.items()}, indent=2))
    keys = ["RMSE", "eps_max_t>=5", "z_u_late", "z_r_late", "psi_end", "max_tau"]
    head = "| case | bộ điều khiển | sai số mô hình (M, D) | RMSE bearing | ε_max t≥5 (m) | \\|z_u\\| xác lập (m/s) | \\|z_r\\| xác lập (rad/s) | \\|ψ − ψ₀\\| cuối (rad) | max\\|τ\\| |"
    lines = [head, "|---|---|---|---|---|---|---|---|---|"]
    for n in ("case1", "case2"):
        irl = [res[(n, "IRL", s)] for s in range(N_SEEDS)]
        good = [r for r in irl if "diverged" not in r]
        med = lambda k: f"{np.median([r[k] for r in good]):.3g} [{min(r[k] for r in good):.3g}, {max(r[k] for r in good):.3g}]"
        lines.append(f"| {n} | IRL ({len(good)}/{N_SEEDS} seed) | không dùng mô hình | " + " | ".join(med(k) for k in keys) + " |")
        for m, mlab in (("M1", "M1, k của [L21]"), ("M1x10", "M1, k × 10")):
            for lv in LEVELS:
                r = res[(n, m, lv)]
                lab = f"{lv[0]:+.0%}, {lv[1]:+.0%}"
                if "diverged" in r:
                    lines.append(f"| {n} | {mlab} | {lab} | **phân kỳ** ({r['diverged']}) | | | | | |")
                else:
                    lines.append(f"| {n} | {mlab} | {lab} | " + " | ".join(f"{r[k]:.3g}" for k in keys) + " |")
    (OUT / "table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    # figure: metric vs uniform model error, IRL band
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    uni = [lv for lv in LEVELS if lv[0] == lv[1]]
    x = [100 * lv[0] for lv in uni]
    for n in ("case1", "case2"):
        good = [res[(n, "IRL", s)] for s in range(N_SEEDS) if "diverged" not in res[(n, "IRL", s)]]
        fig, axs = plt.subplots(1, 3, figsize=(14, 3.6))
        for ax, k, yl in zip(axs, ("eps_max_t>=5", "z_u_late", "psi_end"),
                             ("ε_max khi t ≥ 5 s (m)", "|z_u| xác lập (m/s)", "|ψ − ψ₀| lúc 40 s (rad)")):
            for m, col, lab in (("M1", plots.SV_COLORS[1], "M1, k của [L21]"), ("M1x10", plots.SV_COLORS[3], "M1, k × 10")):
                y = [res[(n, m, lv)].get(k, np.nan) for lv in uni]
                ax.plot(x, y, "-o", color=col, label=lab)
            v = np.array([r[k] for r in good])
            ax.axhspan(v.min(), v.max(), color=plots.SV_COLORS[0], alpha=0.18, label="IRL, min–max 10 seed")
            ax.axhline(np.median(v), color=plots.SV_COLORS[0], lw=1.5, label="IRL, trung vị")
            ax.set_yscale("log")
            plots._style(ax, "sai số mô hình của M1, x (%) (M, C, D cùng nhân 1 + x)", yl)
            ax.legend(frameon=False, fontsize=8)
        fig.suptitle(f"{n}: M1 khi mô hình sai so với IRL (không dùng mô hình); điểm thiếu = phân kỳ", fontsize=11)
        fig.tight_layout()
        fig.savefig(OUT / f"{n}_mismatch.png", dpi=130)
        plt.close(fig)


if __name__ == "__main__":
    main()
