"""Follower laws of tuần 3–10/12 (findings 3/12, bước 3): virtual structure (vs) and bearing with
acceleration feed-forward (bff, Zhao–Zelazo law (10)) track the target exactly; Eq. (13) lags."""
from pathlib import Path

import numpy as np
import pytest

from src.baselines.m1_model_based import M1Controller
from src.config import load_case
from src.high_level.followers import bff_accel, vs_accel
from src.high_level.leaders import target_formation
from src.sim.runner import Formation, run_closed_loop

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("case", ["case1", "case2"])
def test_bff_fixed_point_equals_vs(case):
    """Solved jointly (acc_j of follower neighbours = their own Pi_j), law (10) gives exactly the VS
    acceleration Pi = p*_ddot - k_p e - k_v e_dot with p* = T p_l, for ANY leader state."""
    F = Formation(load_case(ROOT / "config" / f"{case}.yaml"))
    rng = np.random.default_rng(0)
    p = {i: rng.normal(size=2) * 5 for i in range(1, F.n + 1)}
    v = {i: rng.normal(size=2) for i in range(1, F.n + 1)}
    a_l = rng.normal(size=(F.nl, 2))
    p_l = np.array([p[i] for i in F.leaders])
    v_l = np.array([v[i] for i in F.leaders])
    T3 = [target_formation(z, F.B_fl, F.B_ff) for z in (p_l, v_l, a_l)]
    ps, vs_, as_ = ({i: Z[i - 1] for i in range(1, F.n + 1)} for Z in T3)
    Pi_vs = {i: vs_accel(i, p, v, ps, vs_, as_, F.k_p, F.k_v) for i in F.followers}
    acc = {**{i: a_l[a] for a, i in enumerate(F.leaders)}, **Pi_vs}
    for i in F.followers:
        np.testing.assert_allclose(bff_accel(i, p, v, F.nb, F.k_p, F.k_v, acc), Pi_vs[i], atol=1e-9)


class _Breathing:
    """Leader law with a smooth, time-varying scaling rate: beta(t) = b0 sin(w t). Target
    acceleration ||p*_ddot|| ~ (b0 w + b0^2) ||r|| ~ 1 m/s^2 in Case 1."""

    def __init__(self, F, b0=0.3, w=0.4):
        self.F, self.b0, self.w = F, b0, w
        self.v_c = np.asarray(F.v_c, float)

    def __call__(self, p_l, t):
        c = self.F.C @ p_l.ravel()
        b, bd = self.b0 * np.sin(self.w * t), self.b0 * self.w * np.cos(self.w * t)
        v_l = self.v_c[None, :] + b * (p_l - c)
        return v_l, bd * (p_l - c) + b * (v_l - self.v_c[None, :])


def _lag(law, t_end=20.0, t_from=12.0):
    cfg = load_case(ROOT / "config" / "case1.yaml")
    cfg["sim"]["t_end"] = t_end
    F = Formation(cfg)
    L = run_closed_loop(cfg, M1Controller(), leader_law=_Breathing(F), high_level_uses="virtual",
                        follower_law=law, log_every=10, disturbance=False)
    fol = np.asarray(F.followers) - 1
    lag = np.linalg.norm(L["p_d"] - L["p_star"][:, fol], axis=-1).max(axis=1)
    return lag[L["t"] >= t_from].max()


def test_exact_tracking_vs_bff_and_lag_of_eq13():
    lag = {law: _lag(law) for law in ("vs", "bff", "b13")}
    assert lag["vs"] <= 1e-3, lag
    assert lag["bff"] <= 1e-3, lag
    assert lag["b13"] >= 0.05, lag          # Eq. (13) has no feed-forward: steady lag
