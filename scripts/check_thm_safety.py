"""Bước c (WORKFLOW_PAPER.md) cho thm:safety (Định lý 1), chỉ các bước then chốt.

Chạy lại các lượt tàu thật của phương pháp đề xuất (S1, S2 × M1, IRL × Case 1, 2) với ε đã hiệu chuẩn
(results/moc9*/calib.json nếu có, nếu không thì config) và kiểm:
  [A0] trong [0, T0]: tàu thật cách bờ/vật cản >= d_safe và cách nhau >= d_min (giả thiết, kiểm bằng dữ liệu);
  [A1] QP của follower không bước nào vô nghiệm;
  [A3] ε thật sau T0 <= ε giả định;
  [A4] giới hạn tốc độ đổi (β, κ) không bị bỏ bước nào;
  [LL] điều kiện thiết kế cặp leader–leader: λ_min · δ_ll >= d_min;
  [acc] chặn gia tốc leader suy từ A4: ||p̈_l|| <= κ̇_max V + (β̇_max + β_max^2) ||r_l(0)||, so với số đo;
  [Lw] hệ số Lipschitz của khoảng cách ngang tới bờ: L_w = sup sqrt(1 + w'^2); biên bờ đúng là d_safe + L_w ε
       (code hiện dùng d_safe + ε): in phần thiếu (L_w - 1) ε;
  [kết luận] tàu thật: bờ/vật cản >= d_safe, giữa tàu >= d_min với mọi t.
Chạy:  .venv/bin/python scripts/check_thm_safety.py   (khoảng 2 phút)
"""
import importlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def _job(args):
    case, scen, ctrl = args
    os.environ["MOC9_CASE"] = case
    import run_moc9_closed as R
    importlib.reload(R)
    return (case, scen, ctrl), R._one((scen, "ours", ctrl, R.SEED, None, False))[1]


def static_checks(case):
    os.environ["MOC9_CASE"] = case
    import run_moc9_closed as R
    importlib.reload(R)
    from src.high_level.leaders import target_formation
    from src.high_level.safe_scaling import SafeScalingQP
    cfg = R.load_case(ROOT / "config" / f"{case}.yaml")
    F = R.Formation(cfg)
    p_l = np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float)
    P = target_formation(p_l, F.B_fl, F.B_ff)
    c0 = F.C @ p_l.ravel()
    law = SafeScalingQP(F, [], [1.0] * F.n)
    q = law.p
    lam_min = q["s_min_frac"]
    d_ll = min(np.linalg.norm(P[i] - P[j]) for i in range(F.nl) for j in range(i + 1, F.nl))
    V = np.linalg.norm(F.v_c)
    r_l = max(np.linalg.norm(P[i] - c0) for i in range(F.nl))
    acc_bound = law.rate_kappa * V + (law.rate_beta + q["beta_max"] ** 2) * r_l
    _, ch = R.scenario(cfg, "S1")
    xi = np.linspace(ch.a - 1, ch.d + 1, 4000)
    L_w = float(np.sqrt(1 + ch.w(xi)[1] ** 2).max())
    eps = {c: R.eps_from_calib("S1", c, cfg["safety"]) for c in ("M1", "IRL")}
    return {"lam_min": lam_min, "d_ll": d_ll, "d_min": cfg["safety"]["d_min"], "LL_ok": lam_min * d_ll >= cfg["safety"]["d_min"],
            "acc_bound": acc_bound, "L_w": L_w, "gap": {c: (L_w - 1) * e for c, e in eps.items()}}


def main():
    jobs = [(c, s, k) for c in ("case1", "case2") for s in ("S1", "S2") for k in ("M1", "IRL")]
    with ProcessPoolExecutor(len(jobs)) as ex:
        res = dict(ex.map(_job, jobs))
    lines = ["# Kiểm bằng số cho thm:safety (các bước then chốt)\n",
             "| case | kịch bản | tầng thấp | [A0] bờ / cặp trong [0,T0] | [A1] QP follower vô nghiệm | [A3] ε sau T0 / giả định | "
             "[A4] bỏ giới hạn | ‖p̈_l‖ max đo | kết luận: bờ ≥ 1 / cặp ≥ 2 |", "|" + "---|" * 9]
    stat = {c: static_checks(c) for c in ("case1", "case2")}
    for (case, scen, ctrl), m in res.items():
        if "diverged" in m:
            lines.append(f"| {case} | {scen} | {ctrl} | PHÂN KỲ |" + " |" * 5)
            continue
        a0 = m["clear_min_before_T0"] >= 1.0 and m["pair_min_before_T0"] >= 2.0
        acc_ok = m["leader_acc_max"] <= stat[case]["acc_bound"] + 1e-6
        lines.append(f"| {case} | {scen} | {ctrl} | {'✅' if a0 else '❌'} {m['clear_min_before_T0']:.1f} / {m['pair_min_before_T0']:.1f} | "
                     f"{m['qp_follower']['infeasible']} | {m['eps_settled']:.2f} / {m['eps_assumed']:.3f} {'✅' if m['eps_ok_settled'] else '❌'} | "
                     f"{m['leader_rate_dropped']} | {m['leader_acc_max']:.1f} {'≤' if acc_ok else '>'} {stat[case]['acc_bound']:.1f} | "
                     f"{'✅' if m['clear_ok'] else '❌'} {m['clear_real_min']:.2f} / {'✅' if m['pair_ok'] else '❌'} {m['pair_real_min']:.2f} |")
    lines.append("")
    for case, st in stat.items():
        lines.append(f"- {case}: [LL] λ_min δ_ll = {st['lam_min']:.2f} × {st['d_ll']:.2f} = {st['lam_min'] * st['d_ll']:.2f} "
                     f"{'≥' if st['LL_ok'] else '<'} d_min = {st['d_min']} {'✅' if st['LL_ok'] else '❌'}; "
                     f"[Lw] S1: L_w = {st['L_w']:.3f}, biên bờ follower trong code = d_safe + L_w ε (đã sửa 1/12; trước đó thiếu (L_w − 1) ε = "
                     f"{st['gap']['M1']:.3f} m (M1), {st['gap']['IRL']:.3f} m (IRL)")
    txt = "\n".join(lines)
    (ROOT / "results" / "check_thm_safety.md").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
