"""ε from the UUB region of Theorem 1 of Paper A (steps A3 and gate A of docs/PLAN_phase3.md; derivation:
docs/math_drafts/eps_uub.md; decisions DECISIONS.md K1-K5). Writes results/eps_uub.md and results/eps_uub.json.

  1. Critic P of every follower, case, seed (results/moc5_irl/<case>_seed<s>_Wc.npz, step A1).
  2. Check runs (IRL, real closed loops with record_irl): every method of the final run at the representative
     seed on every case/scenario, plus mode (b) on all seeds. They give
       - the residual ρ of the dissipation inequality (D) for the learned critic -> ρ̄ = sup ρ⁺ (added to c1, K5),
       - the exact ||υ_d|| (domain).
  3. Domains of υ_d (t >= T0): "own" = our methods, "common" = every method of the final run (K3); U = 1.1 x max.
  4. Disturbance bound: sup ||δ||² of the model of src/models/vessel.py on [0, t_end] (K2 (1)); the crude
     componentwise bound is reported too.
  5. Radii per follower: μ (Paper A form), r* (exact threshold), b (bound on ||z||), b_pos (position part of
     the sublevel set, tighter, K2 (1)). ε_UUB = max over followers and seeds.
  6. Geometry: is S1 / S2 / S2b feasible with ε_UUB? If not (K2 (2)): smallest scenario changes that fit.
Run:  .venv/bin/python scripts/compute_eps_uub.py [--workers 5] [--no-check]
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.eps_uub import blocks, dissipation_residual, uub_radii             # noqa: E402
from src.config import load_case                                                     # noqa: E402
from src.experiments import D_SAFE, T0, LAWS, delta_e_of, load_methods, run_one      # noqa: E402
from src.high_level.leaders import target_formation                                  # noqa: E402
from src.low_level.augmented_state import BASIS_MAIN                                 # noqa: E402
from src.low_level.basis import QuadraticBasis                                       # noqa: E402
from src.scenarios import make_channel                                               # noqa: E402
from src.sim.runner import Formation                                                 # noqa: E402

OUT = ROOT / "results"
W_DIR = ROOT / "results" / "moc5_irl"
CASES = {"case1": ["S1", "S2", "S2b"], "case2": ["S1", "S2", "S2b"]}
REP_SEED = {"case1": 6, "case2": 5}
FINAL = ["brake_exact_bv2_nofilter", "brake_exact_def", "fixed_cbf", "percbf", "qp_b13", "brake_b13", "brake_bff_bv2"]
OWN = ["brake_exact_bv2_nofilter", "brake_exact_def", "brake_bff_bv2"]
DOMAINS = {"modeb": ["brake_exact_bv2_nofilter"], "own": OWN, "common": FINAL}
DOM_VN = {"modeb": "chỉ mode (b)", "own": "riêng", "common": "chung"}
EPS_KEY = {"brake_exact_bv2_nofilter": "brake_exact_bv2_nohaz"}       # as in config/experiments/nofilter.yaml
D2_CRUDE = 3.4 ** 2 + 2.7 ** 2 + 3.4 ** 2
NZ = 6
SIG = QuadraticBasis(BASIS_MAIN)


def d2_model(t_end=40.0):
    """sup ||δ(t)||² of the disturbance model (src/models/vessel.Disturbance) over t in [0, t_end] and
    rand in [0, 1): components 1, 3 are positive (rand = 1 is worst), component 2 is negative (rand = 0)."""
    t = np.linspace(0.0, t_end, 400001)
    d1 = 3.0 - 0.2 * np.sin(0.1 * t) + 0.1 * np.cos(0.02 * t) + 0.1
    d2 = -2.5 + 0.1 * np.cos(0.1 * t) + 0.1 * np.sin(0.02 * t)
    d3 = 3.0 - 0.2 * np.sin(0.1 * t) - 0.1 * np.cos(0.02 * t) + 0.1
    assert d1.min() > 0 and d3.min() > 0 and (d2 + 0.1).max() < 0
    return float((d1 ** 2 + d2 ** 2 + d3 ** 2).max())


def critic(case, seed):
    Wz = np.load(W_DIR / f"{case}_seed{seed}_Wc.npz")
    sv = sorted({int(k.split("_")[0][2:]) for k in Wz.files})
    return {i: SIG.P_from_weights(Wz[f"SV{i}_W_c"]) for i in sv}


def eps_margin(case, scen, method):
    """ε used for the margins of the check runs only (their trajectories); ε_cal of the calibration."""
    e = json.loads((ROOT / "results" / "paper" / "calib" / "eps.json").read_text())
    key = lambda sc: f"{case}|{sc}|IRL|{EPS_KEY.get(method, method)}"
    return e[key(scen)] if key(scen) in e else e[key("S2")]          # case2 S2b was not calibrated


def check_one(case, scen, method, seed):
    """One closed loop with record_irl: ρ along the trajectory, ||υ_d||, V(X(T0)), ||z||, ||p - p_d||."""
    M = load_methods()
    cfg = load_case(ROOT / "config" / f"{case}.yaml")
    dt = cfg["sim"]["dt"]
    ll = cfg["low_level"]
    m, rec = run_one(case, scen, method, M[method], "IRL", seed, eps_margin(case, scen, method), record_irl=True)
    base = {"case": case, "scen": scen, "method": method, "seed": seed}
    if rec is None:
        return base | {"diverged": m.get("diverged")}
    Ps = critic(case, seed)
    t = rec["t"]
    k0 = int(np.searchsorted(t, T0))
    sv = {}
    for a, i in enumerate(sorted(Ps)):
        X = rec["X"][:, a]
        rho, V = dissipation_residual(Ps[i], X[:, SIG.idx], X[:, :NZ], rec["D"][:, a], dt, ll["q"], ll["alpha"], ll["gamma"])
        sv[i] = {"rho_max_T0": float(rho[k0:].max()), "rho_max_all": float(rho.max()),
                 "rho_pos_frac_T0": float((rho[k0:] > 0).mean()),
                 "ups_max_T0": float(np.linalg.norm(X[k0:, 9:12], axis=1).max()),
                 "V_T0": float(V[k0]), "V_max_T0": float(V[k0:].max()),
                 "z_max_T0": float(np.linalg.norm(X[k0:, :NZ], axis=1).max()),
                 "pos_err_max_T0": float(np.linalg.norm(X[k0:, :2], axis=1).max())}
    return base | {"sv": sv, "clear_ok_T0": m.get("clear_ok_T0"), "eps_T0": m.get("eps_T0")}


# ---------------------------------------------------------------- geometry (K2 (2))
def nominal(case):
    cfg = load_case(ROOT / "config" / f"{case}.yaml")
    F = Formation(cfg)
    p_l = np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float)
    p_star = target_formation(p_l, F.B_fl, F.B_ff)
    c0 = F.C @ p_l.ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    lat = (p_star - c0) @ np.array([-u[1], u[0]])                     # signed lateral offsets
    iu = np.triu_indices(F.n, 1)
    dbar = float(np.linalg.norm(p_star[iu[0]] - p_star[iu[1]], axis=1).min())
    ch, half_lat = make_channel(F, cfg)
    is_lead = np.array([(k + 1) in F.leaders for k in range(F.n)])
    return {"cfg": cfg, "F": F, "lat": lat, "dbar": dbar, "ch": ch, "half_lat": half_lat, "lead": is_lead}


def geometry(case, eps, de, k_scale=1.0, s_min=0.35):
    """Feasibility with margin d_safe (leaders) and d_safe + L_w(ε + δ_e) (followers) at the targets, for the
    current scene (k_scale = 1) or for the nominal formation and the scene scaled by k_scale about the centroid
    (initial positions x k, channel widths and obstacle offsets x k; R and d_safe unchanged).
    Formation scale σ = s/s_nom is the only lateral degree of freedom of the targets (leaders: κ, β).
      pair (C3):  σ >= σ_pair = (d_min + 2(ε + δ_e)) / (k d̄)
      S1:         σ k|lat_i| + m_i <= W_n(k)  for every vessel (narrow section, centroid on the axis)
      S2/S2b:     |σ k lat_i - k lat_o| >= R + m_i for every vessel i (obstacle on the path of vessel agent)
    Returns the feasible σ intervals (inside [max(σ_pair, s_min), 1])."""
    N = nominal(case)
    lat, lead = k_scale * N["lat"], N["lead"]
    m = np.where(lead, D_SAFE, D_SAFE + N["ch"].lip * (eps + de))
    m_obs = np.where(lead, D_SAFE, D_SAFE + (eps + de))
    sig_pair = (N["cfg"]["safety"]["d_min"] + 2 * (eps + de)) / (k_scale * N["dbar"])
    lo = max(sig_pair, s_min if k_scale == 1.0 else 0.0)
    Wn = k_scale * 0.5 * N["half_lat"] + (N["ch"].Wn - 0.5 * N["half_lat"])    # same design rule as make_channel
    with np.errstate(divide="ignore"):
        r = np.where(np.abs(lat) > 1e-9, (Wn - m) / np.abs(lat), np.where(Wn >= m, np.inf, -np.inf))
    sig_chan = float(np.min(r))
    out = {"sigma_pair": sig_pair, "Wn": Wn, "sigma_chan": sig_chan, "S1": bool(lo <= min(sig_chan, 1.0)),
           "Wn_needed": float(np.max(max(lo, sig_pair) * np.abs(lat) + m))}
    grid = np.linspace(0.0, 1.0, 20001)
    for scen, agent in (("S2", 2), ("S2b", 3)):
        lo_ = lat[agent - 1]
        ok = np.all(np.abs(grid[:, None] * lat[None, :] - lo_) >= 2.0 + m_obs[None, :], axis=1) & (grid >= lo)
        out[scen] = bool(ok.any())
        out[scen + "_sigma"] = [float(grid[ok].min()), float(grid[ok].max())] if ok.any() else None
    return out


def smallest_k(case, eps, de, need=("S1", "S2", "S2b"), s_target=0.35):
    """K2 (2), option 'scale the scene': smallest k such that every scenario in `need` is feasible and the
    pair condition allows contraction down to s_target (σ_pair(k) <= s_target, as in the current design)."""
    for k in np.arange(1.0, 15.0001, 0.01):
        g = geometry(case, eps, de, k_scale=k, s_min=0.0)
        if g["sigma_pair"] <= s_target and all(g[s] for s in need):
            return float(round(k, 2)), g
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--no-check", action="store_true", help="reuse results/eps_uub_checks.json")
    a = ap.parse_args()
    cfg1 = load_case(ROOT / "config" / "case1.yaml")
    ll = cfg1["low_level"]
    q, alpha, gamma = ll["q"], ll["alpha"], ll["gamma"]
    for c in CASES:
        l2 = load_case(ROOT / "config" / f"{c}.yaml")["low_level"]
        assert (l2["q"], l2["alpha"], l2["gamma"]) == (q, alpha, gamma)
    D2 = d2_model(cfg1["sim"]["t_end"])

    cache = OUT / "eps_uub_checks.json"
    if a.no_check:
        checks = json.loads(cache.read_text())
    else:
        jobs = [(c, s, m, REP_SEED[c]) for c in CASES for s in CASES[c] for m in FINAL]
        jobs += [(c, s, "brake_exact_bv2_nofilter", sd) for c in CASES for s in CASES[c] for sd in range(10)
                 if sd != REP_SEED[c]]
        checks = []
        with ProcessPoolExecutor(a.workers) as ex:
            for r in ex.map(check_one, *zip(*jobs)):
                checks.append(r)
                print(r["case"], r["scen"], r["method"], r["seed"],
                      {i: (round(v["rho_max_T0"], 1), round(v["ups_max_T0"], 2)) for i, v in r.get("sv", {}).items()}
                      if "sv" in r else r.get("diverged"), flush=True)
                cache.write_text(json.dumps(checks, indent=1, default=float))

    ok_checks = [r for r in checks if "sv" in r]
    dom, rho = {}, {}
    for c in CASES:
        for name, meths in DOMAINS.items():
            rs = [r for r in ok_checks if r["case"] == c and r["method"] in meths]
            u = max(v["ups_max_T0"] for r in rs for v in r["sv"].values())
            dom[(c, name)] = {"ups_max": u, "U": 1.1 * u, "n_runs": len(rs)}
            rho[(c, name)] = max(0.0, max(v["rho_max_T0"] for r in rs for v in r["sv"].values()))

    rows = {}
    for c in CASES:
        for sd in range(10):
            if not (W_DIR / f"{c}_seed{sd}_Wc.npz").exists():
                continue
            for name in DOMAINS:
                per = {}
                for i, P in critic(c, sd).items():
                    Pzz, Pzu, Puu = blocks(P, NZ)
                    per[i] = uub_radii(Pzz, Pzu, Puu, dom[(c, name)]["U"], q, alpha, gamma, D2, rho_bar=rho[(c, name)])
                rows[(c, sd, name)] = per

    M = load_methods()
    meas = {}
    for f in (ROOT / "results" / "paper" / "calib_verify" / "runs").glob("*.json"):
        r = json.loads(f.read_text())
        if r.get("ctrl") == "IRL" and "eps_T0" in r:
            key = (r["case"], "own" if r["method"] in OWN or r["method"] == "brake_exact_bv2_nohaz" else "all")
            meas[key] = max(meas.get(key, 0.0), r["eps_T0"])
    summary, eps_final = {}, {}
    for c in CASES:
        N = nominal(c)
        law = LAWS["brake"](N["F"], [], [D_SAFE] * N["F"].n, **M["brake_exact_bv2"]["leader_params"])
        de = delta_e_of(N["cfg"], N["F"], law, None)[0]
        S = {"delta_e": de, "eps_meas_own": meas.get((c, "own")), "eps_meas_all": max(meas.get((c, "own"), 0), meas.get((c, "all"), 0)),
             "checks_eps_meas_max": max(r["eps_T0"] for r in ok_checks if r["case"] == c)}
        for name in DOMAINS:
            per_seed = {sd: rows[(cc, sd, nn)] for (cc, sd, nn) in rows if cc == c and nn == name}
            agg = lambda key: [float(np.max([v[key] for v in per.values()])) for per in per_seed.values()]   # nan if a follower has no bound
            S[name] = {"U": dom[(c, name)], "rho_bar": rho[(c, name)],
                       **{key: [float(np.nanmin(agg(key))), float(np.nanmax(agg(key)))]
                          for key in ("mu", "r_star", "b", "b_pos", "b_pos_H1")},
                       "all_pd": all(v["lam_min_Pzz"] > 0 for per in per_seed.values() for v in per.values())}
        e_c = S["common"]["b_pos"][1]
        e_h = S["common"]["b_pos_H1"][1]
        S["nonpd_seeds"] = sorted({sd for (cc, sd, nn), per in rows.items() if cc == c and nn == "common"
                                   and not all(v["lam_min_Pzz"] > 0 for v in per.values())})
        S["geom_now"] = {"b_pos": geometry(c, e_c, de), "b_pos_H1": geometry(c, e_h, de),
                         "own_b_pos_H1": geometry(c, S["own"]["b_pos_H1"][1], de)}
        S["proposal_scale"] = {}
        for nm, e in (("b_pos", e_c), ("b_pos_H1", e_h), ("modeb_b_pos_H1", S["modeb"]["b_pos_H1"][1])):
            k, g = smallest_k(c, e, de)
            S["proposal_scale"][nm] = {"eps": e, "k": k, "geom": g}
        S["eps_max_S1_now"] = max_feasible_eps(c, de)
        summary[c] = S
        eps_final[c] = e_h
    js = {"constants": {"q": q, "alpha": alpha, "gamma": gamma, "D2_model": D2, "D2_crude": D2_CRUDE, "T0": T0},
          "eps_final": eps_final,
          "eps_final_note": "ε_UUB = max over seeds and followers of b_pos_H1 (Assumption 1 of Paper A, Q5), common domain (K1, K3); seeds with P_zz not PD excluded (see summary.nonpd_seeds); pending gate A",
          "summary": summary,
          "per_follower": {f"{c}|seed{sd}|{nn}|SV{i}": v for (c, sd, nn), per in rows.items() for i, v in per.items()}}
    (OUT / "eps_uub.json").write_text(json.dumps(js, indent=1, default=float))
    write_md(js, rows, ok_checks, [r for r in checks if "sv" not in r])
    print((OUT / "eps_uub.md").read_text())


def max_feasible_eps(case, de):
    lo, hi = 0.0, 20.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if geometry(case, mid, de)["S1"] else (lo, mid)
    return lo


def f3(x, d=3):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{d}g}"


def write_md(js, rows, checks, bad):
    C, S = js["constants"], js["summary"]
    L = ["# ε từ miền UUB (Định lý 1 Paper A), tính bằng số", "",
         "Sinh bởi `scripts/compute_eps_uub.py`; suy luận: `docs/math_drafts/eps_uub.md`; quyết định: DECISIONS.md K1–K5.",
         f"q = {C['q']:g}, α = {C['alpha']:g}, γ = {C['gamma']:g}; sup‖δ‖² = {C['D2_model']:.2f} (mô hình nhiễu trên [0, 40] s; "
         f"chặn thô theo từng thành phần {C['D2_crude']:.2f}); T0 = {C['T0']:g} s.",
         "Bán kính: μ (dạng Paper A), r* (ngưỡng chính xác của V̇ < 0), b (chặn ‖z‖), b_pos (chặn ‖p − p_d‖, chiếu tập mức lên vị trí; chặt nhất). "
         "Miền 'riêng' = các phương pháp của ta; 'chung' = mọi phương pháp của bản cuối (K3).", "",
         "## Tóm tắt (IRL; max theo follower, khoảng min–max theo 10 seed)", "",
         "| case | miền | U | ρ̄ (cộng vào c₁) | μ | r* | b | b_pos | **b_pos (GT1)** | ε đo max | b_pos(GT1) / ε đo | ε S1 cho phép (hình học hiện tại) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, s in S.items():
        for nm in DOMAINS:
            x = s[nm]
            em = s["eps_meas_all"] if nm == "common" else s["eps_meas_own"]
            L.append(f"| {c} | {DOM_VN[nm]} | {x['U']['U']:.2f} | {x['rho_bar']:.3g} | "
                     f"{x['mu'][0]:.2f}–{x['mu'][1]:.2f} | {x['r_star'][0]:.2f}–{x['r_star'][1]:.2f} | "
                     f"{f3(x['b'][0])}–{f3(x['b'][1])} | {f3(x['b_pos'][0])}–{f3(x['b_pos'][1])} | "
                     f"**{f3(x['b_pos_H1'][0])}–{f3(x['b_pos_H1'][1])}** | "
                     f"{f3(em)} | {f3(x['b_pos_H1'][1] / em if em else np.nan, 2)} | {s['eps_max_S1_now']:.2f} |")
    L += ["", "b_pos (GT1): dùng Giả thiết 1 của Paper A (υ_d hằng sau T₁, Q5), nên số hạng bù υ_dᵀP_υυυ_d triệt tiêu trong phép kẹp; "
          "b_pos: không dùng Giả thiết 1 (bù biến thiên trên cả miền υ_d). Seed có P_zz không xác định dương (không có chặn): "
          + ", ".join(f"{c}: {s['nonpd_seeds']}" for c, s in S.items()) + "."]
    L += ["", "ε đo: max ‖p − p_d‖ (t ≥ T0) trên các lượt calib_verify (10 seed IRL).", "",
          "## Hình học với ε_UUB (b_pos, max theo seed)", "",
          "σ = s/s_nom. σ_pair = (d_min + 2(ε + δ_e))/d̄: tỉ lệ nhỏ nhất để giữ khoảng cách giữa các tàu (C3). "
          "S1: mọi đích vừa đoạn hẹp với biên của mình; S2/S2b: tồn tại σ để mọi tàu tránh vật cản R = 2 m bằng co giãn.", "",
          "| case | ε (m) | σ_pair | S1 (σ_chan; W_n hiện / cần) | S2 (σ khả thi) | S2b (σ khả thi) |", "|---|---|---|---|---|---|"]
    for c, s in S.items():
        for nm, g in s["geom_now"].items():
            e = {"b_pos": s["common"]["b_pos"][1], "b_pos_H1": s["common"]["b_pos_H1"][1], "own_b_pos_H1": s["own"]["b_pos_H1"][1]}[nm]
            L.append(f"| {c} ({nm}) | {e:.2f} | {g['sigma_pair']:.2f} | {'có' if g['S1'] else '**không**'} "
                     f"({g['sigma_chan']:.2f}; {g['Wn']:.2f} / {g['Wn_needed']:.2f}) | "
                     f"{'có ' + str([round(v, 2) for v in g['S2_sigma']]) if g['S2'] else '**không**'} | "
                     f"{'có ' + str([round(v, 2) for v in g['S2b_sigma']]) if g['S2b'] else '**không**'} |")
    L += ["", "## Đề xuất hình học (K2 (2)): phóng cả cảnh theo hệ số k", "",
          "Vị trí đầu (nên đội hình danh định), độ rộng kênh và vị trí vật cản nhân k quanh tâm; R = 2 m, d_safe, d_min, ε giữ nguyên. "
          "k nhỏ nhất để S1, S2, S2b khả thi và vẫn co được tới σ = 0.35 như thiết kế hiện tại.", "",
          "| case | ε | ε (m) | k | d̄ (m) | W_n (m) | σ_pair | S2 σ | S2b σ |", "|---|---|---|---|---|---|---|---|---|"]
    for c, s in S.items():
        for nm, p in s["proposal_scale"].items():
            if p["k"] is None:
                L.append(f"| {c} | {nm} | {p['eps']:.2f} | > 15 | | | | | |")
                continue
            g = p["geom"]
            L.append(f"| {c} | {nm} | {p['eps']:.2f} | {p['k']:.2f} | {p['k'] * 9:.1f} | {g['Wn']:.2f} | {g['sigma_pair']:.2f} | "
                     f"{[round(v, 2) for v in g['S2_sigma']]} | {[round(v, 2) for v in g['S2b_sigma']]} |")
    L += ["", "## Từng seed (max theo follower): c₁ = γ²‖δ‖² + αV₀⁺ + ρ̄", "",
          "| case | seed | miền | λ_min, λ_max(P_zz) | ‖P_zυ‖ | λ(P_υυ) | γ²‖δ‖² | αV₀⁺ | ρ̄ | θ₁ | μ | r* | b | b_pos | b_pos (GT1) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (c, sd, nm), per in sorted(rows.items()):
        mx = lambda k: float(np.max([v[k] for v in per.values()]))
        mn = lambda k: min(v[k] for v in per.values())
        L.append(f"| {c} | {sd} | {DOM_VN[nm]} | {mn('lam_min_Pzz'):.3g}, {mx('lam_max_Pzz'):.3g} | "
                 f"{mx('norm_Pzu'):.3g} | {mn('lam_min_Puu'):.3g}, {mx('lam_max_Puu'):.3g} | {mx('c1_dist'):.0f} | "
                 f"{mx('c1_value'):.3g} | {mx('c1_rho'):.3g} | {f3(mx('theta1'))} | {mx('mu'):.3f} | {mx('r_star'):.3f} | "
                 f"{f3(mx('b'))} | {f3(mx('b_pos'))} | {f3(mx('b_pos_H1'))} |")
    L += ["", "## Kiểm (D) với critic học được dọc quỹ đạo kín thật (IRL)", "",
          "ρ = dV̂/dt + q‖z‖² − αV̂ − γ²‖δ‖². 'trong tập mức từ T0': V̂(X(T0)) ≤ 𝓊(r*) (miền chung), khi đó b_pos đúng ngay từ T0.", "",
          "| case | kịch bản | phương pháp | seed | max ρ (t ≥ T0) | tỉ lệ bước ρ > 0 | max ‖υ_d‖ | max ‖z‖ | max ‖p − p_d‖ | trong tập mức từ T0 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in checks:
        per = rows.get((r["case"], r["seed"], "common"), {})
        inside = all(v["V_T0"] <= per[int(i)].get("u_rstar", np.inf) for i, v in r["sv"].items() if int(i) in per)
        g = lambda k: max(v[k] for v in r["sv"].values())
        L.append(f"| {r['case']} | {r['scen']} | {r['method']} | {r['seed']} | {g('rho_max_T0'):.3g} | {g('rho_pos_frac_T0'):.3f} | "
                 f"{g('ups_max_T0'):.2f} | {g('z_max_T0'):.3f} | {g('pos_err_max_T0'):.3f} | {'có' if inside else 'không'} |")
    for r in bad:
        L.append(f"| {r['case']} | {r['scen']} | {r['method']} | {r['seed']} | phân kỳ: {r.get('diverged')} | | | | | |")
    (OUT / "eps_uub.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
