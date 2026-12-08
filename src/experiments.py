"""Experiment pipeline of the paper (lập 7/12/2026). One run = (case, scenario, method, low level, seed, ε).

Methods are defined in config/experiments/methods.yaml; experiments in config/experiments/<name>.yaml;
driver: scripts/run_paper.py. Every number reported in the paper comes from the metrics returned
by `run_one` (CLAUDE.md, nguyên tắc 3) and the arrays saved next to them.

Margins (thm:safety, prop:exact): leaders d_safe; follower targets in the leader law
d_safe + L_w (ε + δ_e), L_w = lip of the hazard (1 for circles); δ_e = G_e ā only for exact tracking
with delta_e: true (src/analysis/sampling.py). The follower filter uses d_safe + L_w ε (code: CBFFilter).
"""
from pathlib import Path

import numpy as np
import yaml

from src.analysis.sampling import abar as abar_fn, sharp_gains
from src.baselines.m1_model_based import M1Controller
from src.config import load_case
from src.high_level.safe_scaling import FixedScale, PerLeaderCBF, SafeScalingBrake, SafeScalingQP
from src.low_level.augmented_state import BASIS
from src.low_level.basis import LinearBasis
from src.low_level.irl_controller import IRLController
from src.metrics import bearing_error
from src.safety.base import Environment
from src.safety.qp_filter import CBFFilter
from src.scenarios import XI_PASS, scenario
from src.sim.runner import Formation, run_closed_loop

ROOT = Path(__file__).resolve().parents[1]
W_DIR = ROOT / "results" / "moc5_irl"
D_SAFE, T0 = 1.0, 8.0
LAWS = {"brake": SafeScalingBrake, "qp": SafeScalingQP, "fixed": FixedScale, "percbf": PerLeaderCBF}
FOLLOWER = {"vs": "vs", "b13": "b13", "bff": "bff"}


def load_methods(path=ROOT / "config" / "experiments" / "methods.yaml"):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def controller(cfg, case, ctrl, seed):
    if ctrl == "M1":
        return M1Controller()
    Wz = np.load(W_DIR / f"{case}_seed{seed}_W.npz")
    return IRLController({int(k[2:]): Wz[k] for k in Wz.files}, LinearBasis(BASIS["main"]),
                         cfg["low_level"]["beta_eta"])


def delta_e_of(cfg, F, law, leader_period):
    """δ_e = G_e ā (prop:exact, sharp form), with ā of eq:abar for the parameters of `law`."""
    dt = cfg["sim"]["dt"]
    dL = leader_period or dt
    Ge, Gy = sharp_gains(float(F.k_p), float(F.k_v), dL, dt)
    p_l = np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float)
    from src.high_level.leaders import target_formation
    p_star = target_formation(p_l, F.B_fl, F.B_ff)
    rbar = float(np.linalg.norm(p_star - F.C @ p_l.ravel(), axis=1).max())
    a = abar_fn(law.rate_kappa, law.rate_beta, law.p["beta_max"], float(np.linalg.norm(F.v_c)), rbar,
                law.p["s_max_frac"])
    return Ge * a, {"abar": a, "G_e": Ge, "G_y": Gy, "mu": Gy * a,
                    "C1_ok": bool(a * (1 + Gy) <= cfg["high_level"]["a_max"])}


def run_one(case, scen, method, spec, ctrl, seed, eps, t_end=40.0, log_every=10, save=None, record_irl=False):
    """Returns a metrics dict; if `save` is a path, also writes a compressed npz for the figures.
    record_irl=True (scripts/compute_eps_uub.py, check of the dissipation inequality) returns (metrics, L["irl"])
    with the augmented state X, tau and delta of every follower at every step."""
    cfg = load_case(ROOT / "config" / f"{case}.yaml")
    cfg["sim"]["t_end"] = t_end
    # seed = IRL weight set (results/moc5_irl); the disturbance seed of the config is kept (as in Mốc 9)
    F = Formation(cfg)
    sc = cfg["safety"]
    dt = cfg["sim"]["dt"]
    env, item = scenario(F, cfg, scen)
    lip = getattr(item, "lip", 1.0)
    items = env.banks + env.obstacles
    lp = spec.get("leader_period")
    law_cls = LAWS[spec["leader"]]
    # margins: build with δ_e = 0 first (δ_e depends only on the law parameters, not on D)
    D = [D_SAFE] * F.nl + [D_SAFE + lip * eps] * len(F.followers)
    law = law_cls(F, items, D, **(spec.get("leader_params") or {}))
    de, dinfo = 0.0, {}
    if spec.get("delta_e") and spec["leader"] in ("brake", "qp"):
        de, dinfo = delta_e_of(cfg, F, law, lp)
        D = [D_SAFE] * F.nl + [D_SAFE + lip * (eps + de)] * len(F.followers)
        law = law_cls(F, items, D, **(spec.get("leader_params") or {}))
    filt = CBFFilter(sc["d_min"], eps, sc["alpha1"], sc["alpha2"], cfg["high_level"]["a_max"], d_safe=D_SAFE)
    uses = spec.get("feedback", "virtual")
    try:
        if spec.get("follower_filter", True) is False:      # prop:exact: no follower filter at all
            filt = None
        L = run_closed_loop(cfg, controller(cfg, case, ctrl, seed), safety_filter=filt,
                            env=env if spec.get("hazard_rows", True) else Environment(),
                            leader_law=law, log_every=log_every, high_level_uses=uses,
                            follower_law=FOLLOWER[spec["follower"]], leader_period=lp, record_irl=record_irl)
    except FloatingPointError as ex:
        return ({"diverged": str(ex)}, None) if record_irl else {"diverged": str(ex)}
    m = metrics(cfg, F, L, law, item, scen, eps, de, dinfo, D, dt, log_every, save)
    return (m, L["irl"]) if record_irl else m


def metrics(cfg, F, L, law, item, scen, eps, de, dinfo, D, dt, log_every, save):
    sc = cfg["safety"]
    t, P = L["t"], L["p"]
    late = t >= T0
    fol = np.asarray(F.followers) - 1
    iu = np.triu_indices(F.n, 1)
    clr = np.array([[item.clearance(q) for q in Pk] for Pk in P]) if item is not None else np.full(P.shape[:2], np.inf)
    dpair = np.linalg.norm(P[:, iu[0]] - P[:, iu[1]], axis=-1).min(axis=1)
    eps_t = np.linalg.norm(P[:, fol] - L["p_d"], axis=-1).max(axis=1)
    lag = np.linalg.norm(L["p_d"] - L["p_star"][:, fol], axis=-1).max(axis=1)
    tclr = (np.array([min(item.clearance(q) - D[k] for k, q in enumerate(Pk)) for Pk in L["p_star"]])
            if item is not None else np.full(len(t), np.inf))
    eb = np.array([bearing_error(p, F.bearings) for p in P])
    p_l0 = np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float)
    c0 = F.C @ p_l0.ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    xi = (P.mean(axis=1) - c0) @ u
    passed = t[xi > XI_PASS[scen]] if scen in XI_PASS else t[:0]
    d12 = P[:, 1] - P[:, 0]
    ang = np.angle(np.exp(1j * (np.arctan2(d12[:, 1], d12[:, 0]) - np.arctan2(d12[0, 1], d12[0, 0]))))
    lg = {k: np.asarray(v) for k, v in law.log.items() if k != "v_l"}
    s, kap = lg["s"], lg["kappa"]
    tl = lg["t"]
    dtl = np.diff(np.r_[tl, tl[-1] + (tl[-1] - tl[-2] if len(tl) > 1 else dt)])   # hold time of each leader step
    steps = np.arange(len(L["filter_dev"])) * dt >= T0
    Pin = np.linalg.norm(L["Pi_nom"], axis=-1).max(axis=1)
    a_max = cfg["high_level"]["a_max"]
    s_nom = law.s_nom
    m = {
        "eps_assumed": eps, "delta_e": de, **{f"pe_{k}": v for k, v in dinfo.items()},
        "target_margin_follower": D[-1],
        # safety (real vessels)
        "clear_min_T0": float(clr[late].min()), "clear_min_all": float(clr.min()),
        "clear_ok_T0": bool(clr[late].min() >= D_SAFE - 1e-6),
        "pair_min_T0": float(dpair[late].min()), "pair_min_all": float(dpair.min()),
        "pair_ok_T0": bool(dpair[late].min() >= sc["d_min"]),
        # A3 / tracking
        "eps_T0": float(eps_t[late].max()), "eps_ok": bool(eps_t[late].max() <= eps),
        "lag_T0": float(lag[late].max()), "lag_tail": float(lag[t >= 20.0].max()) if (t >= 20).any() else None,
        "target_clear_min": float(tclr.min()),
        # follower filter / saturation
        "filt_frac_T0": float((L["filter_dev"][steps] > 1e-6).mean()),
        "viol_hazard_frac_T0": float(L["viol_hazard"][steps].mean()),
        "viol_pair_frac_T0": float(L["viol_pair"][steps].mean()),
        "qp_infeasible": int(L["cbf_counts"]["infeasible"]),
        "Pi_nom_max_T0": float(Pin[late].max()), "sat_frac_T0": float((Pin[late] >= a_max - 1e-9).mean()),
        # leader
        "leader_rate_dropped": int(getattr(law, "n_rate_dropped", 0)), "leader_qp_fail": int(getattr(law, "n_fail", 0)),
        "n_blend": int(getattr(law, "n_blend", 0)), "n_cert_fail": int(getattr(law, "n_cert_fail", 0)),
        # performance / shape
        "s_min_rel": float(s.min() / s_nom), "s_end_rel": float(s[-1] / s_nom),
        "t_pass": float(passed[0]) if len(passed) else None,
        "kappa_min": float(kap.min()), "kappa_low_time": float(dtl[(tl >= T0) & (kap < 0.2)].sum()),
        "deadlock_events": [round(float(x), 2) for x in getattr(law, "events", [])],
        "lead_angle_max_deg": float(np.degrees(np.abs(ang).max())),
        "bearing_rmse_T0": float(np.sqrt(np.mean(eb[late] ** 2))),
        "xi_end": float(xi[-1]),
    }
    if save is not None:
        k = max(1, int(round(0.05 / (dt * log_every))))         # 20 Hz for the figures
        st = max(1, int(round(0.05 / max(dtl[0], 1e-9))))
        np.savez_compressed(save, t=t[::k], p=P[::k], psi=L["psi"][::k], p_d=L["p_d"][::k], p_star=L["p_star"][::k],
                            clr=clr[::k], dpair=dpair[::k], eps=eps_t[::k], lag=lag[::k], Pi_nom=L["Pi_nom"][::k],
                            Pi=L["Pi"][::k], law_t=tl[::st], s=s[::st], kappa=kap[::st], beta=lg["beta"][::st],
                            D=np.asarray(D))
    return m
