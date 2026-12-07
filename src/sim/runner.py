"""Simulation loop (Fig. 1 of Paper A). Stage of development: Mốc 2.

mode = "perfect_tracking": each real follower coincides with its virtual vessel
(eta = eta_d, nu = upsilon_d), i.e. the low level is skipped (docs/archive/PROJECT_CONTEXT.md §5.4.2).
Later milestones add modes "m1" and "irl" with the plant (src/models/vessel.py).

Per step dt (docs/phase1_replication/assumptions.md B-15):
 1. leaders: Eq. (9) with beta_s(t) from the schedule object (integrated continuously)
 2. followers: Pi_nom (13) from ACTUAL positions -> SafetyFilter -> Xi (12); omega_d (14)
 3. RK4 with Pi and omega_d held over the step (ZOH); Xi = Eq. (12) is re-evaluated at
    every RK stage, so p_d_ddot = Pi holds exactly within the step
"""
import numpy as np

from src.graph.bearing import bearing_laplacian, partition, check_ff_invertible
from src.high_level.followers import (neighbor_table, compute_nominal_accel, accel_to_Xi,
                                      heading_rate, virtual_vessel_rhs, rot2, saturate_accel,
                                      soft_start, vs_accel, bff_accel)
from src.high_level.leaders import centroid_map, leader_velocities, target_formation
from src.high_level.scaling import PiecewiseScaling


def filter_inputs(F, p_l, v_l, t, xf):
    """Inputs of the safety filter: virtual followers (p_d, p_d_dot) in the earth frame, and
    leaders (p, p_dot, p_ddot); Eq. (9) gives p_ddot = beta_s(t) (p_dot - C p_dot) between
    the switching instants of the schedule (beta_s piecewise constant)."""
    vs = {i: (xf[a, :2].copy(), rot2(xf[a, 2]) @ xf[a, 3:5]) for a, i in enumerate(F.followers)}
    c_dot = F.C @ v_l.ravel()
    beta = F.schedule.beta_s(t)
    others = {i: (p_l[a].copy(), v_l[a].copy(), beta * (v_l[a] - c_dot)) for a, i in enumerate(F.leaders)}
    return vs, others
from src.safety.base import IdentityFilter, Environment
from src.sim.integrators import rk4_step


class Formation:
    """Static data of a case: graph, gains, schedule. Built from a loaded config."""

    def __init__(self, cfg, k_v=None):
        g = cfg["graph"]
        self.n, self.nl = cfg["n"], g["n_leaders"]
        self.leaders = list(range(1, self.nl + 1))
        self.followers = list(range(self.nl + 1, self.n + 1))
        self.bearings = g["bearings"]
        B = bearing_laplacian(self.n, self.bearings)
        _, _, self.B_fl, self.B_ff = partition(B, self.nl)
        check_ff_invertible(self.B_ff)
        self.C = centroid_map(self.B_fl, self.B_ff)
        self.nb = neighbor_table(self.bearings)
        self.f_nb = {i: [j for j, _ in self.nb[i] if j > self.nl] for i in self.followers}
        self.b = {i: int(any(j <= self.nl for j, _ in self.nb[i])) for i in self.followers}
        hl = cfg["high_level"]
        self.v_c, self.psi0 = hl["v_c"], hl["psi0"]
        self.k_p, self.k_omega = hl["k_p"], hl["k_omega"]
        self.omega_ramp = hl.get("omega_ramp")   # s; None = Paper A (omega_d steps at t = 0)
        self.k_v = hl["k_v"] if k_v is None else k_v
        self.schedule = PiecewiseScaling(hl["scaling"])
        self.a_max = hl.get("a_max")          # None = Paper A (no limit on ||Pi||)


def run_perfect_tracking(cfg, k_v=None, safety_filter=None, env=None, t_end=None, log_every=10,
                         a_max="config"):
    """Mốc 2. Returns a log dict of numpy arrays (sampled every `log_every` steps).
    a_max="config" uses high_level.a_max of the config; None or a number overrides it."""
    F = Formation(cfg, k_v)
    if a_max != "config":
        F.a_max = a_max
    safety_filter = safety_filter or IdentityFilter()
    env = env or Environment()
    dt = cfg["sim"]["dt"]
    t_end = cfg["sim"]["t_end"] if t_end is None else t_end
    nl, nf = F.nl, len(F.followers)
    eta0 = cfg["initial"]["eta"]

    # state: [p_l (2 nl) | per follower x_d = (p_d(2), psi_d, theta_d(2))], B-7: eta_d(0) = eta(0)
    x = np.concatenate([np.concatenate([eta0[i][:2] for i in F.leaders])] +
                       [np.r_[eta0[i][:2], eta0[i][2], 0.0, 0.0] for i in F.followers])

    def unpack(x):
        p_l = x[:2 * nl].reshape(nl, 2)
        xf = x[2 * nl:].reshape(nf, 5)
        return p_l, xf

    N = int(round(t_end / dt))
    keys = ("t", "p", "p_dot", "psi", "Pi", "omega_d", "p_star")
    log = {k: [] for k in keys}

    for k in range(N + 1):
        t = k * dt
        p_l, xf = unpack(x)
        v_l = leader_velocities(p_l, t, F.v_c, F.schedule, F.C)
        p, p_dot, psi = {}, {}, {}
        for a, i in enumerate(F.leaders):
            p[i], p_dot[i], psi[i] = p_l[a], v_l[a], F.psi0
        for a, i in enumerate(F.followers):
            p[i], psi[i] = xf[a, :2], xf[a, 2]
            p_dot[i] = rot2(xf[a, 2]) @ xf[a, 3:5]

        Pi_nom = {i: saturate_accel(compute_nominal_accel(i, p, p_dot, F.nb, F.k_p, F.k_v), F.a_max)
                  for i in F.followers}
        vs, others = filter_inputs(F, p_l, v_l, t, xf)
        Pi, _ = safety_filter.filter(Pi_nom, vs, env, t, others=others)
        sig, _ = soft_start(t, F.omega_ramp)
        omega = {i: sig * heading_rate(i, psi, F.f_nb, F.b[i], F.psi0, F.k_omega) for i in F.followers}

        if k % log_every == 0:
            log["t"].append(t)
            log["p"].append(np.array([p[i] for i in range(1, F.n + 1)]))
            log["p_dot"].append(np.array([p_dot[i] for i in range(1, F.n + 1)]))
            log["psi"].append(np.array([psi[i] for i in range(1, F.n + 1)]))
            log["Pi"].append(np.array([Pi[i] for i in F.followers]))
            log["omega_d"].append(np.array([omega[i] for i in F.followers]))
            log["p_star"].append(target_formation(p_l, F.B_fl, F.B_ff))
        if k == N:
            break

        def f(tt, xx):
            pl, xff = unpack(xx)
            dl = leader_velocities(pl, tt, F.v_c, F.schedule, F.C).ravel()
            df = [virtual_vessel_rhs(xff[a], accel_to_Xi(Pi[i], xff[a, 2], omega[i], xff[a, 3:5]),
                                     omega[i]) for a, i in enumerate(F.followers)]
            return np.concatenate([dl] + df)

        x = rk4_step(f, t, x, dt)

    out = {k: np.array(v) for k, v in log.items()}
    out["formation"] = F
    return out


# ---------------------------------------------------------------------------------------
# Mốc 3+: closed loop with the real plant (src/models/vessel.py) and a low-level controller
# ---------------------------------------------------------------------------------------
from src.high_level.followers import heading_accel                    # noqa: E402
from src.models.vessel import vessel_rhs, Disturbance                 # noqa: E402
from src.low_level.backstepping import tracking_errors                # noqa: E402
from src.low_level.augmented_state import build_X                     # noqa: E402


def run_closed_loop(cfg, controller, k_v=None, beta_eta=2.0, safety_filter=None, env=None,
                    t_end=None, log_every=10, disturbance=True, record_irl=False,
                    high_level_uses="actual", a_max="config", leader_law=None, follower_law="b13",
                    leader_period=None):
    """leader_law (Mốc 9, src/high_level/safe_scaling.py): callable (p_l, t) -> (v_l, a_l), called
    once per step and held over the step (ZOH, like Pi); replaces the schedule of Eq. (9).
    Followers are real vessels (Eq. (1)) driven by `controller.tau(eta, nu, eta_d, ups_d,
    ups_d_dot)`; their virtual vessels follow Eqs. (10)-(14), whose high-level law (13) uses
    the REAL positions/velocities. Leaders are kinematic (item 13).
    ZOH over each step: Pi, omega_d, tau and delta(t_k) (B-15).
    record_irl=True additionally stores, at EVERY step, the augmented state X (20)-(21), tau and
    delta of each follower: the data set of phase 1 of Algorithm 2 (out["irl"]).
    high_level_uses="actual" (Paper A, Eq. (13)) or "virtual": Pi computed from the virtual
    vessels, so that Omega is an exogenous reference generator as assumed in (20) (used for
    the phase-1 data collection, see docs/phase1_replication/replication_report.md Mốc 5).
    follower_law (tuần 3–10/12, findings 3/12): "b13" = Eq. (13) of Paper A; "vs" = virtual
    structure (followers.vs_accel, target broadcast by the leaders); "bff" = bearing law with
    acceleration feed-forward (followers.bff_accel, Zhao–Zelazo law (10)). The position/velocity
    fed back is chosen by high_level_uses for every law. Every law is saturated at a_max and
    then filtered. out["filter_dev"][k] = max_i ||Pi_i - Pi_nom,i|| at step k; out["viol_hazard"],
    out["viol_pair"]: per step, the nominal input violated a bank/obstacle row / a vessel row."""
    assert follower_law in ("b13", "vs", "bff"), follower_law
    F = Formation(cfg, k_v)
    if a_max != "config":
        F.a_max = a_max
    safety_filter = safety_filter or IdentityFilter()
    env = env or Environment()
    dt = cfg["sim"]["dt"]
    t_end = cfg["sim"]["t_end"] if t_end is None else t_end
    dist = Disturbance(t_end, dt, cfg["sim"]["seed"], enabled=disturbance)
    nl, nf = F.nl, len(F.followers)
    eta0 = cfg["initial"]["eta"]
    # state: [p_l (2nl) | followers: plant (eta 3, nu 3) | virtual x_d (5)], B-7: eta_d(0) = eta(0)
    x = np.concatenate([np.concatenate([eta0[i][:2] for i in F.leaders])] +
                       [np.r_[eta0[i], 0, 0, 0] for i in F.followers] +
                       [np.r_[eta0[i][:2], eta0[i][2], 0.0, 0.0] for i in F.followers])

    def unpack(x):
        p_l = x[:2 * nl].reshape(nl, 2)
        xs = x[2 * nl:2 * nl + 6 * nf].reshape(nf, 6)
        xd = x[2 * nl + 6 * nf:].reshape(nf, 5)
        return p_l, xs, xd

    N = int(round(t_end / dt))
    keys = ("t", "p", "psi", "p_star", "p_d", "psi_d", "z_eta", "z_ups", "tau", "nu", "Pi", "Pi_nom",
            "cbf_h_min", "cbf_qp")
    n_qp = n_inf = 0
    log = {k: [] for k in keys}
    dev, v_hz, v_pr = np.zeros(N + 1), np.zeros(N + 1, bool), np.zeros(N + 1, bool)
    Pi_prev = {i: np.zeros(2) for i in F.followers}          # applied Pi of the last step (bff)
    v_l_prev = None
    m_lead = 1 if not leader_period else int(round(leader_period / dt))
    assert m_lead >= 1 and abs(m_lead * dt - (leader_period or dt)) < 1e-9, "leader_period must be a multiple of dt"
    rec = {"t": [], "X": [], "U": [], "D": []}
    for k in range(N + 1):
        t = k * dt
        p_l, xs, xd = unpack(x)
        if leader_law is None:
            v_l = leader_velocities(p_l, t, F.v_c, F.schedule, F.C)
            a_l = np.zeros_like(v_l) if v_l_prev is None else (v_l - v_l_prev) / dt
            v_l_prev = v_l.copy()
        elif k % m_lead == 0:
            v_l, a_l = leader_law(p_l, t)
        p, p_dot, psi, r = {}, {}, {}, {}
        for a, i in enumerate(F.leaders):
            p[i], p_dot[i], psi[i], r[i] = p_l[a], v_l[a], F.psi0, 0.0
        for a, i in enumerate(F.followers):
            eta, nu = xs[a, :3], xs[a, 3:]
            p[i], psi[i], r[i] = eta[:2], eta[2], nu[2]
            p_dot[i] = rot2(eta[2]) @ nu[:2]
        if high_level_uses == "virtual":
            ph = {**p, **{i: xd[a, :2] for a, i in enumerate(F.followers)}}
            vh = {**p_dot, **{i: rot2(xd[a, 2]) @ xd[a, 3:5] for a, i in enumerate(F.followers)}}
        else:
            ph, vh = p, p_dot
        if follower_law == "b13":
            raw = {i: compute_nominal_accel(i, ph, vh, F.nb, F.k_p, F.k_v) for i in F.followers}
        elif follower_law == "vs":
            T3 = [target_formation(z, F.B_fl, F.B_ff) for z in (p_l, v_l, a_l)]   # p* = T p_l is linear
            ps, vs_, as_ = ({i: Z[i - 1] for i in range(1, F.n + 1)} for Z in T3)
            raw = {i: vs_accel(i, ph, vh, ps, vs_, as_, F.k_p, F.k_v) for i in F.followers}
        else:
            acc = {**{i: a_l[a] for a, i in enumerate(F.leaders)}, **Pi_prev}
            raw = {i: bff_accel(i, ph, vh, F.nb, F.k_p, F.k_v, acc) for i in F.followers}
        Pi_nom = {i: saturate_accel(raw[i], F.a_max) for i in F.followers}
        vs, others = filter_inputs(F, p_l, v_l, t, xd)
        if leader_law is not None:
            others = {i: (p_l[a].copy(), v_l[a].copy(), a_l[a].copy()) for a, i in enumerate(F.leaders)}
        Pi, finfo = safety_filter.filter(Pi_nom, vs, env, t, others=others)
        Pi_prev = {i: np.array(Pi[i], float) for i in F.followers}
        dev[k] = max(np.linalg.norm(Pi[i] - Pi_nom[i]) for i in F.followers)
        v_hz[k], v_pr[k] = finfo.get("viol_hazard", False), finfo.get("viol_pair", False)
        n_qp += bool(finfo.get("qp", False))
        n_inf += bool(finfo.get("infeasible", False))
        psi_v = {**{i: F.psi0 for i in F.leaders},
                 **{i: xd[a, 2] for a, i in enumerate(F.followers)}}           # item 4
        sig, sig_dot = soft_start(t, F.omega_ramp)
        omega_nom = {i: heading_rate(i, psi_v, F.f_nb, F.b[i], F.psi0, F.k_omega) for i in F.followers}
        omega = {i: sig * omega_nom[i] for i in F.followers}
        tau, zs, Xa = {}, {}, []
        for a, i in enumerate(F.followers):
            eta, nu = xs[a, :3], xs[a, 3:]
            eta_d = xd[a, :3]
            ups_d = np.r_[xd[a, 3:5], omega[i]]
            Xi = accel_to_Xi(Pi[i], xd[a, 2], omega[i], xd[a, 3:5])
            # d/dt (sigma * omega_nom) = sigma * d(omega_nom)/dt + sigma_dot * omega_nom, psi_d_dot = omega
            ups_d_dot = np.r_[Xi, sig * heading_accel(i, omega, F.f_nb, F.b[i], F.k_omega) + sig_dot * omega_nom[i]]
            tau[i] = controller.tau(eta, nu, eta_d, ups_d, ups_d_dot, t=t, i=i)
            zs[i] = tracking_errors(eta, nu, eta_d, ups_d, beta_eta)
            if record_irl:
                Xa.append(build_X(eta, nu, eta_d, ups_d, ups_d_dot, beta_eta))
        delta = dist(t)
        if record_irl:
            rec["t"].append(t)
            rec["X"].append(np.array(Xa[-nf:]))
            rec["U"].append(np.array([tau[i] for i in F.followers]))
            rec["D"].append(np.tile(delta, (nf, 1)))

        if k % log_every == 0:
            log["t"].append(t)
            log["p"].append(np.array([p[i] for i in range(1, F.n + 1)]))
            log["psi"].append(np.array([psi[i] for i in range(1, F.n + 1)]))
            log["p_star"].append(target_formation(p_l, F.B_fl, F.B_ff))
            log["p_d"].append(xd[:, :2].copy())
            log["psi_d"].append(xd[:, 2].copy())
            log["z_eta"].append(np.array([zs[i][0] for i in F.followers]))
            log["z_ups"].append(np.array([zs[i][2] for i in F.followers]))
            log["tau"].append(np.array([tau[i] for i in F.followers]))
            log["nu"].append(xs[:, 3:].copy())
            log["Pi"].append(np.array([Pi[i] for i in F.followers]))
            log["Pi_nom"].append(np.array([Pi_nom[i] for i in F.followers]))
            log["cbf_h_min"].append(finfo.get("h_min", np.nan))
            log["cbf_qp"].append(bool(finfo.get("qp", False)))
        if k == N:
            break

        def f(tt, xx):
            pl, xss, xdd = unpack(xx)
            dl = (leader_velocities(pl, tt, F.v_c, F.schedule, F.C) if leader_law is None else v_l).ravel()
            ds = [vessel_rhs(xss[a], tau[i], delta) for a, i in enumerate(F.followers)]
            dd = [virtual_vessel_rhs(xdd[a], accel_to_Xi(Pi[i], xdd[a, 2], omega[i], xdd[a, 3:5]),
                                     omega[i]) for a, i in enumerate(F.followers)]
            return np.concatenate([dl] + ds + dd)

        x = rk4_step(f, t, x, dt)
        if not np.all(np.isfinite(x)):
            raise FloatingPointError(f"state diverged at t = {t:.3f} s")

    out = {k: np.array(v) for k, v in log.items()}
    out["formation"] = F
    out["dt_log"] = dt * log_every
    out["cbf_counts"] = {"steps": N + 1, "qp_solved": n_qp, "infeasible": n_inf}
    out["filter_dev"], out["viol_hazard"], out["viol_pair"] = dev, v_hz, v_pr
    if record_irl:
        out["irl"] = {k: np.array(v) for k, v in rec.items()}
    return out


def irl_dataset(rec, a):
    """Phase-1 data of follower index a in the format of src/low_level/offpolicy_irl.py:
    intervals [t_k, t_k+1] of one control step (n_sub = 1), u and d held on the interval."""
    t, X, U, D = rec["t"], rec["X"][:, a], rec["U"][:, a], rec["D"][:, a]
    pair = lambda Y: np.stack([Y[:-1], Y[1:]], axis=1)
    Uz, Dz = pair(U), pair(D)
    Uz[:, 1], Dz[:, 1] = Uz[:, 0], Dz[:, 0]
    return {"t": pair(t), "X": pair(X), "U": Uz, "D": Dz, "T": t[1] - t[0], "n_sub": 1}
