"""Invariants of the rate-limited leader law with a braking certificate (thm:rate,
Paper_1_draft/math/theorems/thm_rate.tex; code: SafeScalingBrake in src/high_level/safe_scaling.py).

Leader-only simulation (the leaders are kinematic and the target map is linear, so the targets are
exact functions of the leader positions; no plant is needed). Leader period delta = 10 ms (the
theorem holds for any delta with delta * beta_max < 1).

Checked:
  (ii)   rate limits at every step, never dropped;
  (iii)  every target safe at the samples AND along the straight segment in between; s in range;
  (iv)   velocity-jump identity and the bound abar of eq:abar;
  cert   the certificate is sufficient: certificate value <= exact clearance of the braking path
         (para and stair), at states visited by the closed loop;
  tail   the braking path of the brake successor at n+1 is the tail of the path at n (Step 2).
"""
import numpy as np
import pytest

from src.config import load_case
from src.high_level.leaders import target_formation
from src.high_level.safe_scaling import SafeScalingBrake
from src.scenarios import leader_initial, scenario
from src.sim.runner import Formation

DELTA = 0.01
BV2 = dict(beta_max=0.3, rate_beta=0.18, rate_kappa=0.3, alpha=0.3)


def _setup(case, scen, pset, cert="para", eps=0.144):
    cfg = load_case(f"config/{case}.yaml")
    F = Formation(cfg)
    env, item = scenario(F, cfg, scen)
    lip = getattr(item, "lip", 1.0)
    D = [1.0] * F.nl + [1.0 + lip * eps] * len(F.followers)
    law = SafeScalingBrake(F, env.banks + env.obstacles, D, cert=cert, **pset)
    return F, cfg, law, item, D


def _run(F, cfg, law, T):
    p_l = leader_initial(F, cfg)
    rec = {"x": [], "p_star": [], "c": [], "v_star": [], "s": [], "p_l": []}
    for n in range(int(round(T / DELTA))):
        t = n * DELTA
        v_l, _ = law(p_l, t)
        p_star = target_formation(p_l, F.B_fl, F.B_ff)
        rec["x"].append(law._x_prev)
        rec["p_star"].append(p_star)
        rec["c"].append(F.C @ p_l.ravel())
        rec["v_star"].append(target_formation(v_l, F.B_fl, F.B_ff))
        rec["s"].append(law.log["s"][-1])
        rec["p_l"].append(p_l.copy())
        p_l = p_l + DELTA * v_l
    return {k: np.array(v) for k, v in rec.items()}


def _clear(item, D, P):
    """min_k clearance(P[..., k, :]) - D_k over the last two axes (P: (..., n, 2))."""
    out = np.inf
    for k in range(P.shape[-2]):
        Q = P[..., k, :].reshape(-1, 2)
        out = min(out, min(item.clearance(q) for q in Q) - D[k])
    return out


CASES = [("case1", "S1", BV2), ("case1", "S2", BV2), ("case1", "S2b", {}), ("case2", "S1", BV2)]


@pytest.fixture(scope="module", params=CASES, ids=lambda c: f"{c[0]}-{c[1]}-{'BV2' if c[2] else 'def'}")
def run(request):
    case, scen, pset = request.param
    F, cfg, law, item, D = _setup(case, scen, pset)
    R = _run(F, cfg, law, T=32.0)
    return F, law, item, D, R


def test_rate_limits_never_dropped(run):
    F, law, item, D, R = run
    x = R["x"]
    assert np.abs(np.diff(x[:, 0])).max() <= law.rate_beta * DELTA * (1 + 1e-9)
    assert np.abs(np.diff(x[:, 1])).max() <= law.rate_kappa * DELTA * (1 + 1e-9)
    assert law.n_rate_dropped == 0


def test_targets_safe_between_samples(run):
    F, law, item, D, R = run
    taus = np.linspace(0.0, DELTA, 5)
    P = R["p_star"][:, None] + taus[None, :, None, None] * R["v_star"][:, None]   # straight segments
    assert _clear(item, D, P[::3]) >= -1e-9
    s_nom = law.s_nom
    assert R["s"].min() >= law.p["s_min_frac"] * s_nom * (1 - 1e-9)
    assert R["s"].max() <= law.p["s_max_frac"] * s_nom * (1 + 1e-9)


def test_team_passes(run):
    """Not part of the theorem (liveness is not guaranteed); guards against a silent deadlock."""
    F, law, item, D, R = run
    assert R["x"][-200:, 1].mean() > 0.5


def test_velocity_jump_identity_and_abar(run):
    F, law, item, D, R = run
    x, vs, r = R["x"], R["v_star"], R["p_star"] - R["c"][:, None, :]
    dv = np.diff(vs, axis=0)
    pred = (np.diff(x[:, 1])[:, None, None] * law.v_c
            + (np.diff(x[:, 0]) + DELTA * x[:-1, 0] * x[1:, 0])[:, None, None] * r[:-1])
    assert np.abs(dv - pred).max() < 1e-9
    rbar = np.linalg.norm(r[0], axis=1).max()
    bm = law.p["beta_max"]
    abar = law.rate_kappa * np.linalg.norm(law.v_c) + (law.rate_beta + bm ** 2) * law.p["s_max_frac"] * rbar
    assert np.linalg.norm(dv, axis=-1).max() / DELTA <= abar * (1 + 1e-9)


def _exact_path_clearance(law, item, D, x, p_star, c):
    """Clearance of the exact braking path (polyline through all plan points, refined 4x)."""
    a, b = law._plan_points(x, DELTA)
    w = np.linspace(0.0, 1.0, 5)[:-1]
    A = np.r_[(a[:-1, None] + w * np.diff(a)[:, None]).ravel(), a[-1]]
    B = np.r_[(b[:-1, None] + w * np.diff(b)[:, None]).ravel(), b[-1]]
    if len(A) > 4000:                                   # thin uniformly, keep the end point
        idx = np.unique(np.r_[np.linspace(0, len(A) - 1, 4000).astype(int), len(A) - 1])
        A, B = A[idx], B[idx]
    r = p_star - c
    P = p_star[None] + A[:, None, None] * law.v_c + (B[:, None, None] - 1.0) * r[None]
    return _clear(item, D, P)


@pytest.mark.parametrize("cert", ["para", "stair"])
def test_certificate_is_sufficient(run, cert):
    F, law, item, D, R = run
    law.cert = cert
    rng = np.random.default_rng(1)
    clr = np.array([min(item.clearance(q) - D[k] for k, q in enumerate(P)) for P in R["p_star"]])
    near = np.argsort(clr)[:40:4]                       # the states closest to the hazard
    picks = np.r_[near, rng.integers(0, len(R["x"]), 6)]
    bm = law.p["beta_max"]
    try:
        for n in picks:
            p_star, c = R["p_star"][n], R["c"][n]
            s = R["s"][n]
            for x in [tuple(R["x"][n])] + [(rng.uniform(-bm, bm), rng.uniform(0, 1)) for _ in range(3)]:
                cv = law._certificate(x, p_star, c, s, DELTA)
                if cv >= 0.0:                           # only the hazard part matters when certified
                    assert _exact_path_clearance(law, item, D, x, p_star, c) >= -1e-6, (n, x, cv)
    finally:
        law.cert = "para"


def test_tail_property(run):
    F, law, item, D, R = run
    for n in (50, 700, 1500, 2500):
        x = tuple(R["x"][n])
        a, b = law._plan_points(x, DELTA)
        bp, kp = x
        rb, rk = law.rate_beta * DELTA, law.rate_kappa * DELTA
        xb = (float(np.sign(bp) * max(abs(bp) - rb, 0.0)), max(kp - rk, 0.0))
        a2, b2 = law._plan_points(xb, DELTA)
        p0, r0 = R["p_star"][n], R["p_star"][n] - R["c"][n]
        p1 = p0 + DELTA * (kp * law.v_c + bp * r0)
        r1 = (1 + DELTA * bp) * r0
        P_tail = p1[None] + a2[:, None, None] * law.v_c + (b2[:, None, None] - 1) * r1[None]
        m = len(a2)
        P_full = p0[None] + a[1:1 + m, None, None] * law.v_c + (b[1:1 + m, None, None] - 1) * r0[None]
        assert np.abs(P_tail - P_full).max() < 1e-9
