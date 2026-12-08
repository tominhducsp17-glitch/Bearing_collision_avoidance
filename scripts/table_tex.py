"""Bảng LaTeX sẵn dán cho bài (B2.3, docs/PLAN_phase3.md) từ results/paper/<exp>/runs (chỉ lượt IRL, 10 seed).
Chạy: .venv/bin/python scripts/table_tex.py [final]  ->  results/paper/<exp>/table.tex
Cột: an toàn (lượt), bờ/vật cản min, giữa tàu min, t qua (trung vị; số lượt kẹt), s_min/s_nom (trung vị),
ε_cal / ε đo max, ‖Π_nom‖ max. ε_UUB (miền riêng) ghi ở chú thích bảng (cùng một số cho mọi dòng của một case)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ORDER = ["brake_exact_bv2_nofilter", "brake_exact_def", "brake_bff_bv2", "brake_b13", "qp_b13", "fixed_cbf", "percbf"]
NAME = {"brake_exact_bv2_nofilter": "Ours, mode (b)", "brake_exact_def": "Ours, mode (a)",
        "brake_bff_bv2": "Ours, mode (b), distributed", "brake_b13": "Ours (leader) + Eq.~(13)",
        "qp_b13": "Scaling QP + Eq.~(13)", "fixed_cbf": "Fixed scale + CBF", "percbf": "Per-leader CBF"}
SCEN = {"S1": "S1 (narrow channel)", "S2": "S2 (obstacle, leader path)", "S2b": "S2b (obstacle, follower path)"}


def main():
    exp = sys.argv[1] if len(sys.argv) > 1 else "final"
    runs = [json.loads(f.read_text()) for f in (ROOT / "results" / "paper" / exp / "runs").glob("*_IRL_s*.json")]
    runs = [r for r in runs if "diverged" not in r]
    U = json.loads((ROOT / "results" / "eps_uub.json").read_text())["summary"]
    L = [r"\begin{table*}[t]", r"\centering\footnotesize",
         r"\caption{Monte Carlo over 10 learned low-level controllers (IRL seeds). Safety: real vessels, $t \ge 8$\,s, "
         r"clearance to banks/obstacles $\ge d_{\rm safe} = 1$\,m and inter-vessel distance $\ge d_{\min} = 2$\,m. "
         r"$t_{\rm pass}$: median time for the centroid to pass the hazard (number of runs that did not pass in 40\,s). "
         r"$\varepsilon_{\rm cal}$: calibrated tracking radius used in the margins; $\varepsilon_{\rm meas}$: largest measured "
         r"$\|p - p_d\|$. Theoretical radius from the UUB region (Theorem~1 of [Paper A]): "
         + ", ".join(f"Case {c[-1]}: {U[c]['own']['b_pos_H1'][1]:.1f}\\,m" for c in sorted(U)) + ".}",
         r"\label{tab:mc}",
         r"\begin{tabular}{llcccccc}", r"\toprule",
         r"Scenario & Method & Safe & Clear. min (m) & Inter-vessel min (m) & $t_{\rm pass}$ (s) & $s_{\min}/s_{\rm nom}$ & "
         r"$\varepsilon_{\rm cal}$ / $\varepsilon_{\rm meas}$ (m) \\", r"\midrule"]
    for case in ("case1", "case2"):
        for scen in ("S1", "S2", "S2b"):
            first = True
            for m in ORDER:
                G = [r for r in runs if r["case"] == case and r["scen"] == scen and r["method"] == m]
                if not G:
                    continue
                safe = sum(g["clear_ok_T0"] and g["pair_ok_T0"] for g in G)
                tp = [g["t_pass"] for g in G if g["t_pass"] is not None]
                stuck = len(G) - len(tp)
                tps = (f"{np.median(tp):.1f}" if tp else "--") + (f" ({stuck})" if stuck else "")
                lab = f"Case {case[-1]}, {SCEN[scen]}" if first else ""
                first = False
                L.append(f"{lab} & {NAME[m]} & {safe}/{len(G)} & {min(g['clear_min_T0'] for g in G):.2f} & "
                         f"{min(g['pair_min_T0'] for g in G):.2f} & {tps} & {np.median([g['s_min_rel'] for g in G]):.2f} & "
                         f"{max(g['eps_assumed'] for g in G):.2f} / {max(g['eps_T0'] for g in G):.2f} \\\\")
            L.append(r"\midrule" if not (case == "case2" and scen == "S2b") else r"\bottomrule")
    L += [r"\end{tabular}", r"\end{table*}"]
    out = ROOT / "results" / "paper" / exp / "table.tex"
    out.write_text("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
