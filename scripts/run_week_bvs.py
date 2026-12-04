"""Tuần 3–10/12, bước 4: bearing (13) và virtual structure (VS) trên cùng một khung (findings 3/12).

Quy tắc chốt và định nghĩa chỉ số ghi TRƯỚC khi chạy: docs/findings.md, mục 3/12, bước 2.
Mọi nhánh dùng chung: k_p, k_v của config; ‖Π_nom‖ ≤ a_max; SafeScalingQP mặc định (chỉ đổi β_max khi
quét); CBFFilter mặc định; luật hướng (14); tầng thấp IRL seed đại diện và M1; ε_cal theo kịch bản.

Nhánh:  B13  = (13) Paper A, phản hồi tàu thật       (vào quy tắc)
        VS   = virtual structure, phản hồi tàu ảo      (vào quy tắc)
        B13v = (13), phản hồi tàu ảo                    (chẩn đoán)
        BFF  = (10) Zhao–Zelazo phân tán, tàu ảo        (chẩn đoán)

Chạy:   .venv/bin/python scripts/run_week_bvs.py            (lượt đầu, 48 lượt; biên đích follower d_safe + ε)
        .venv/bin/python scripts/run_week_bvs.py --fix      (lượt 2, findings 3/12: (a) biên đích follower
                                                            d_safe + L_w ε khớp eq:h-fb; (b) bộ tham số V;
                                                            (c) VS bỏ hàng bờ/vật cản ở bộ lọc follower)
        thêm --table để chỉ dựng lại bảng từ metrics.json
Kết quả: results/week_bvs[_fix]/metrics.json, table.md, <tag>.npz
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from src.baselines.m1_model_based import M1Controller                    # noqa: E402
from src.config import load_case                                         # noqa: E402
from src.high_level.safe_scaling import SafeScalingBrake, SafeScalingQP                    # noqa: E402
from src.low_level.augmented_state import BASIS                          # noqa: E402
from src.low_level.basis import LinearBasis                              # noqa: E402
from src.low_level.irl_controller import IRLController                   # noqa: E402
from src.safety.base import Environment                                  # noqa: E402
from src.safety.qp_filter import CBFFilter                               # noqa: E402
from src.sim.runner import Formation, run_closed_loop                    # noqa: E402
from proto_moc9 import make_channel                                      # noqa: E402
from proto_moc9_s2 import make_s2                                        # noqa: E402

FIX = any(a in __import__("sys").argv for a in ("--fix", "--brake", "--brake2", "--brake3"))
BRAKE = "--brake" in __import__("sys").argv
BRAKE2 = "--brake2" in __import__("sys").argv
BRAKE3 = "--brake3" in __import__("sys").argv
OUT = ROOT / "results" / ("week_bvs_brake3" if BRAKE3 else "week_bvs_brake2" if BRAKE2 else "week_bvs_brake" if BRAKE else "week_bvs_fix" if FIX else "week_bvs")
# Bộ tham số của QP leader. "def" = mặc định Mốc 9; "V" = bộ cho (V-số): chặn ‖p̈*_f‖ ≤
# κ̇‖v_c‖ + (β̇ + β_max²) r_max ≤ 4.5 = a_max − 0.5 ở cả hai case (findings 3/12), α = κ̇_max.
PSETS = {"def": {}, "b0.3": dict(beta_max=0.3), "b0.9": dict(beta_max=0.9),
         "V": dict(beta_max=0.3, rate_beta=0.1, rate_kappa=0.45, alpha=0.45),
         # QP leader có chứng nhận phanh (SafeScalingBrake, findings 4/12): giới hạn tốc độ đổi không bao giờ bỏ
         "Bdef": dict(), "BV": dict(beta_max=0.3, rate_beta=0.1, rate_kappa=0.45, alpha=0.45),
         # thử thêm (4/12): BV co quá đà vì β̇ chậm; cả hai vẫn thỏa (C1) ở hai case (3.42 / 4.41 m/s²)
         "BV2": dict(beta_max=0.3, rate_beta=0.18, rate_kappa=0.3, alpha=0.3),
         "BV3": dict(beta_max=0.2, rate_beta=0.23, rate_kappa=0.3, alpha=0.3),
         # 4/12 (Đức): thay hình bình hành bằng bao chặt hơn của đường phanh (12 hộp bậc thang)
         "BV2h": dict(beta_max=0.3, rate_beta=0.18, rate_kappa=0.3, alpha=0.3, cert="stair"),
         "Bdefh": dict(cert="stair")}
SEED = {"case1": 6, "case2": 5}
CALIB = {"case1": ROOT / "results" / "moc9" / "calib.json", "case2": ROOT / "results" / "moc9_case2" / "calib.json"}
T0, D_SAFE, T_END = 8.0, 1.0, 40.0
ARMS = {"B13": ("b13", "actual"), "VS": ("vs", "virtual"), "B13v": ("b13", "virtual"), "BFF": ("bff", "virtual")}
LAG_TOL = 0.20                       # 20 % của d_safe (quy tắc R1a)


def jobs():
    """job = (case, scen, arm, ctrl, pset, haz); haz=False: bộ lọc follower không có hàng bờ/vật cản."""
    J = []
    for case, scens in (("case1", ("S1", "S2", "S2b")), ("case2", ("S1", "S2"))):
        for sc in scens:
            for arm in ARMS:
                for ctrl in ("IRL", "M1"):
                    J.append((case, sc, arm, ctrl, "def", True))
    for sc in ("S1", "S2"):                                   # quét β_max (Case 1, IRL)
        for arm in ("B13", "VS"):
            for ps in ("b0.3", "b0.9"):
                J.append(("case1", sc, arm, "IRL", ps, True))
    if BRAKE3:
        J = []
        for case, scens in (("case1", ("S1", "S2", "S2b")), ("case2", ("S1", "S2"))):
            for sc in scens:
                for ctrl in ("IRL", "M1"):
                    J += [(case, sc, "VS", ctrl, "BV2h", True), (case, sc, "VS", ctrl, "BV2h", False),
                          (case, sc, "VS", ctrl, "Bdefh", False)]
        return J
    if BRAKE2:
        return [(case, sc, "VS", ctrl, ps, haz) for case, scens in (("case1", ("S1", "S2", "S2b")), ("case2", ("S1", "S2")))
                for sc in scens for ctrl in ("IRL", "M1") for ps in ("BV2", "BV3") for haz in (True, False)]
    if BRAKE:
        J = []
        for case, scens in (("case1", ("S1", "S2", "S2b")), ("case2", ("S1", "S2"))):
            for sc in scens:
                for ctrl in ("IRL", "M1"):
                    for ps in ("Bdef", "BV"):
                        J.append((case, sc, "VS", ctrl, ps, True))
                        J.append((case, sc, "VS", ctrl, ps, False))
                        J.append((case, sc, "B13", ctrl, ps, True))
        return J
    if FIX:
        for case, scens in (("case1", ("S1", "S2", "S2b")), ("case2", ("S1", "S2"))):
            for sc in scens:
                for ctrl in ("IRL", "M1"):
                    for arm in ("B13", "VS"):                 # (b) bộ tham số V
                        J.append((case, sc, arm, ctrl, "V", True))
                    for ps in ("def", "V"):                   # (c) VS bỏ hàng bờ/vật cản
                        J.append((case, sc, "VS", ctrl, ps, False))
    return J


def eps_cal(case, scen, ctrl):
    """S2b chưa có hiệu chuẩn riêng: dùng ε_cal của S2 (cùng loại vật cản tròn, cùng vị trí ξ)."""
    c = json.loads(CALIB[case].read_text())["eps_cal"]
    return c["S2" if scen == "S2b" else scen][ctrl]


def scenario(cfg, scen):
    if scen == "S1":
        ch, _ = make_channel(cfg, L_taper=40.0, extra_W0=14.0)
        return Environment(banks=[ch]), ch
    obs, _ = make_s2(cfg, agent=2 if scen == "S2" else 3)
    return Environment(obstacles=obs), obs[0]


def tag_of(job):
    case, sc, arm, ctrl, ps, haz = job
    return f"{case}_{sc}_{arm}_{ctrl}_{ps}" + ("" if haz else "_nohaz")


def one(job):
    case, scen, arm, ctrl_name, ps, haz = job
    law_name, uses = ARMS[arm]
    cfg = load_case(ROOT / "config" / f"{case}.yaml")
    cfg["sim"]["t_end"] = T_END
    F = Formation(cfg)
    sc = cfg["safety"]
    eps = eps_cal(case, scen, ctrl_name)
    env, item = scenario(cfg, scen)
    lip = getattr(item, "lip", 1.0) if FIX else 1.0            # (a): khớp biên bờ của follower, eq:h-fb
    D = [D_SAFE] * F.nl + [D_SAFE + lip * eps] * len(F.followers)
    law = (SafeScalingBrake if ps.startswith("B") else SafeScalingQP)(F, env.banks + env.obstacles, D, **PSETS[ps])
    bm = law.p["beta_max"]
    if ctrl_name == "M1":
        ctrl = M1Controller()
    else:
        Wz = np.load(ROOT / "results" / "moc5_irl" / f"{case}_seed{SEED[case]}_W.npz")
        ctrl = IRLController({int(k[2:]): Wz[k] for k in Wz.files}, LinearBasis(BASIS["main"]),
                             cfg["low_level"]["beta_eta"])
    filt = CBFFilter(sc["d_min"], eps, sc["alpha1"], sc["alpha2"], cfg["high_level"]["a_max"], d_safe=D_SAFE)
    tag = tag_of(job)
    try:
        L = run_closed_loop(cfg, ctrl, safety_filter=filt, env=env if haz else Environment(), leader_law=law, log_every=50,
                            high_level_uses=uses, follower_law=law_name)
    except FloatingPointError as ex:
        return tag, {"diverged": str(ex)}
    dt = cfg["sim"]["dt"]
    ts = np.arange(len(L["filter_dev"])) * dt                  # mỗi bước
    late = ts >= T0
    t, P = L["t"], L["p"]
    fol = np.asarray(F.followers) - 1
    lag_t = np.linalg.norm(L["p_d"] - L["p_star"][:, fol], axis=-1).max(axis=1)
    clr = np.array([[item.clearance(q) for q in Pk] for Pk in P])
    iu = np.triu_indices(F.n, 1)
    dpair = np.linalg.norm(P[:, iu[0]] - P[:, iu[1]], axis=-1).min(axis=1)
    eps_t = np.linalg.norm(P[:, fol] - L["p_d"], axis=-1).max(axis=1)
    # gia tốc đích của follower: p*_ddot = T a_l, a_l là sai phân lùi của v_l (đúng như bộ lọc nhận)
    v_l = np.array(law.log["v_l"])                              # (N+1, nl, 2)
    a_l = np.diff(v_l, axis=0) / dt
    Tf = -np.linalg.solve(F.B_ff, F.B_fl)                       # p*_f = Tf p_l
    a_f = (a_l.reshape(len(a_l), -1) @ Tf.T).reshape(len(a_l), -1, 2)
    a_f_norm = np.linalg.norm(a_f, axis=-1).max(axis=1)
    c0 = F.C @ np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float).ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    xi = (P.mean(axis=1) - c0) @ u
    passed = t[xi > (160.0 if scen == "S1" else 96.4)]
    s = np.array(law.log["s"])
    np.savez_compressed(OUT / f"{tag}.npz", t=t, p=P, psi=L["psi"], p_d=L["p_d"], p_star=L["p_star"],
                        lag=lag_t, eps=eps_t, clr=clr, dpair=dpair, s=s[::50], kappa=np.array(law.log["kappa"])[::50],
                        filter_dev=L["filter_dev"][::10], viol_hazard=L["viol_hazard"][::10])
    return tag, {
        "case": case, "scen": scen, "arm": arm, "ctrl": ctrl_name, "pset": ps, "haz": haz, "beta_max": bm,
        "eps_assumed": eps, "target_margin": D[-1],
        "lag_T0": float(lag_t[t >= T0].max()), "lag_all": float(lag_t.max()),
        "filt_frac_T0": float((L["filter_dev"][late] > 1e-6).mean()),
        "filt_mean_T0": float(L["filter_dev"][late].mean()),
        "viol_hazard_frac_T0": float(L["viol_hazard"][late].mean()),
        "viol_pair_frac_T0": float(L["viol_pair"][late].mean()),
        "qp_infeasible": int(L["cbf_counts"]["infeasible"]),
        "leader_rate_dropped": int(law.n_rate_dropped), "leader_qp_fail": int(law.n_fail),
        "target_acc_max_T0": float(a_f_norm[ts[1:] >= T0].max()),
        "eps_T0": float(eps_t[t >= T0].max()), "eps_ok": bool(eps_t[t >= T0].max() <= eps),
        "clear_min": float(clr.min()), "clear_min_T0": float(clr[t >= T0].min()),
        "pair_min": float(dpair.min()), "pair_min_T0": float(dpair[t >= T0].min()),
        "clear_ok_T0": bool(clr[t >= T0].min() >= D_SAFE - 1e-6),
        "pair_ok_T0": bool(dpair[t >= T0].min() >= sc["d_min"]),
        "s_min": float(s.min()), "kappa_min": float(np.min(law.log["kappa"])),
        "t_pass": float(passed[0]) if len(passed) else None,
        "deadlock_events": [round(x, 2) for x in law.events],
        "brake": {k: (float(getattr(law, k)) if np.isfinite(getattr(law, k)) else None)
                  for k in ("n_blend", "n_prop_relaxed", "n_cert_fail", "cert_margin_min") if hasattr(law, k)},
        "target_clear_min": float(min(min(item.clearance(q) - D[k] for k, q in enumerate(Pk)) for Pk in L["p_star"]))}


def table(M):
    def g(case, scen, arm, ctrl, ps="def", haz=True):
        r = M.get(f"{case}_{scen}_{arm}_{ctrl}_{ps}" + ("" if haz else "_nohaz"))
        return None if (r is None or "diverged" in r) else r

    rows = ["| case | kịch bản | bộ t.số | hàng bờ/vc | nhánh | tầng thấp | biên đích f | L (t≥T0) | ‖p̈*_f‖max | lọc can thiệp % (bờ/vc %, tàu %) | "
            "vô nghiệm | bỏ rate | ε (t≥T0) / giả định | bờ/vc min (t≥T0) | giữa tàu min (t≥T0) | s min | qua (s) |",
            "|" + "---|" * 17]
    for tag in sorted(M):
        r = M[tag]
        if "diverged" in r:
            rows.append(f"| {tag} | phân kỳ: {r['diverged']} |" + " |" * 15)
            continue
        tp = f"{r['t_pass']:.2f}" if r["t_pass"] is not None else "—"
        rows.append(
            f"| {r['case']} | {r['scen']} | {r.get('pset', '?')} | {'có' if r.get('haz', True) else '**bỏ**'} | {r['arm']} | {r['ctrl']} | "
            f"{r.get('target_margin', float('nan')):.3f} | {r['lag_T0']:.3f} | {r['target_acc_max_T0']:.2f} | "
            f"{100 * r['filt_frac_T0']:.2f} ({100 * r['viol_hazard_frac_T0']:.2f}, {100 * r['viol_pair_frac_T0']:.2f}) | "
            f"{r['qp_infeasible']} | {r['leader_rate_dropped']} | {r['eps_T0']:.2f} / {r['eps_assumed']:.3f} | "
            f"{r['clear_min_T0']:.2f} | {r['pair_min_T0']:.2f} | {r['s_min']:.2f} | {tp} |")
    out = ["# Tuần 3–10/12, bước 4" + (" (lượt 2: sửa biên, bộ V, VS bỏ hàng bờ/vc)" if FIX else ""), "",
           "Quy tắc: docs/findings.md mục 3/12 (ghi trước khi chạy). L = max_{i, t≥T0} ‖p_d,i − p*_i‖. "
           "'lọc can thiệp' = tỉ lệ bước (t ≥ T0) có ‖Π − Π_nom‖ > 1e−6; ngoặc: tỉ lệ bước Π_nom vi phạm hàng bờ/vật cản, hàng giữa các tàu. "
           "'biên đích f' = biên của đích follower trong QP leader.", ""] + rows
    # (R1a)
    out += ["", f"## (R1a) L(B13) − L(VS) ≤ {LAG_TOL:.2f} m, S1 và S2, tham số mặc định", "",
            "| case | kịch bản | tầng thấp | L(B13) | L(VS) | hiệu | đạt |", "|---|---|---|---|---|---|---|"]
    ok_all = True
    for case in ("case1", "case2"):
        for scen in ("S1", "S2"):
            for ctrl in ("IRL", "M1"):
                a, b = g(case, scen, "B13", ctrl), g(case, scen, "VS", ctrl)
                if not a or not b:
                    out.append(f"| {case} | {scen} | {ctrl} | thiếu | | | |"); ok_all = False; continue
                d = a["lag_T0"] - b["lag_T0"]; ok_all &= d <= LAG_TOL
                out.append(f"| {case} | {scen} | {ctrl} | {a['lag_T0']:.3f} | {b['lag_T0']:.3f} | {d:.3f} | {'có' if d <= LAG_TOL else '**không**'} |")
    out.append(f"\n(R1a) toàn bộ: **{'đạt' if ok_all else 'trượt'}**")
    # (V-số): cái giá của bộ V trên nhánh VS, ≤ 10 % ở thời gian qua và s min (S1, S2)
    if FIX:
        out += ["", "## (V-số) cái giá của bộ V so với mặc định, nhánh VS (≤ 10 %: t qua không tăng quá 10 %, s min không giảm quá 10 %)", "",
                "| case | kịch bản | tầng thấp | t qua def → V | s min def → V | ‖p̈*_f‖max def → V | đạt |", "|---|---|---|---|---|---|---|"]
        ok_v = True
        for case in ("case1", "case2"):
            for scen in ("S1", "S2"):
                for ctrl in ("IRL", "M1"):
                    a, b = g(case, scen, "VS", ctrl), g(case, scen, "VS", ctrl, "V")
                    if not a or not b:
                        out.append(f"| {case} | {scen} | {ctrl} | thiếu | | | |"); ok_v = False; continue
                    ta, tb = a["t_pass"], b["t_pass"]
                    okt = ta is not None and tb is not None and tb <= 1.1 * ta
                    oks = b["s_min"] >= 0.9 * a["s_min"]
                    ok_v &= okt and oks
                    out.append(f"| {case} | {scen} | {ctrl} | {ta} → {tb} | {a['s_min']:.2f} → {b['s_min']:.2f} | "
                               f"{a['target_acc_max_T0']:.2f} → {b['target_acc_max_T0']:.2f} | {'có' if okt and oks else '**không**'} |")
        out.append(f"\n(V-số, phần cái giá) toàn bộ: **{'đạt' if ok_v else 'trượt'}**")
    # (V-mô phỏng)
    out += ["", "## (V-mô phỏng)", ""]
    for ps in (("def", "V") if FIX else ("def",)):
        vs = [g(c, s, "VS", k, ps) for c in ("case1", "case2") for s in ("S1", "S2") for k in ("IRL", "M1")]
        vs = [r for r in vs if r]
        if not vs:
            continue
        ok = all(r["qp_infeasible"] == 0 and r["viol_hazard_frac_T0"] <= 0.01 for r in vs)
        out.append(f"- Định nghĩa đã chốt, bộ {ps}: {len(vs)} lượt; max vô nghiệm = {max(r['qp_infeasible'] for r in vs)}; "
                   f"max tỉ lệ hàng bờ/vc vi phạm = {100 * max(r['viol_hazard_frac_T0'] for r in vs):.2f} % → **{'đạt' if ok else 'trượt'}**")
        nh = [g(c, s, "VS", k, ps, False) for c in ("case1", "case2") for s in ("S1", "S2") for k in ("IRL", "M1")]
        nh = [r for r in nh if r]
        if nh:
            ok2 = all(r["qp_infeasible"] == 0 and r["clear_ok_T0"] and r["pair_ok_T0"] for r in nh)
            out.append(f"- Định nghĩa đề xuất (VS bỏ hàng bờ/vc ở follower), bộ {ps}: {len(nh)} lượt; bờ/vc min (t≥T0) = "
                       f"{min(r['clear_min_T0'] for r in nh):.3f} m (cần ≥ {D_SAFE}); giữa tàu min = {min(r['pair_min_T0'] for r in nh):.2f}; "
                       f"max vô nghiệm = {max(r['qp_infeasible'] for r in nh)}; δ_e = max L = {max(r['lag_T0'] for r in nh):.3f} m "
                       f"→ **{'đạt' if ok2 else 'trượt'}**")
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mpath = OUT / "metrics.json"
    if "--table" not in sys.argv:
        J = jobs()
        M = {}
        with ProcessPoolExecutor(max_workers=16) as ex:
            for tag, r in ex.map(one, J):
                M[tag] = r
                print(tag, "done", flush=True)
        mpath.write_text(json.dumps(M, indent=1))
    M = json.loads(mpath.read_text())
    (OUT / "table.md").write_text(table(M))
    print((OUT / "table.md").read_text())
