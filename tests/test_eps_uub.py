"""ε from the UUB region (src/analysis/eps_uub.py, docs/math_drafts/eps_uub.md) on toy linear H∞ problems
with the exact P of the discounted game ARE: the dissipation inequality (D) holds along the closed loop,
||z(t)|| stays below b, μ <= b, and the residual ρ is <= 0."""
import numpy as np
import pytest

from src.analysis.eps_uub import blocks, dissipation_residual, uub_radii
from src.analysis.hinf_reference import game_are

Q_W, ALPHA, GAMMA = 10.0, 0.1, 5.0


def toy(with_ref):
    """z in R², optional exogenous constant reference w in R (dw/dt = 0) entering dz/dt through F w."""
    A = np.array([[0.0, 1.0], [-1.0, -0.5]])
    B = np.array([[0.0], [1.0]])
    E = np.array([[0.0], [1.0]])
    if not with_ref:
        return A, B, E, Q_W * np.eye(2), 2
    Fw = np.array([[0.0], [0.7]])
    Af = np.block([[A, Fw], [np.zeros((1, 3))]])
    Bf, Ef = np.vstack([B, [[0.0]]]), np.vstack([E, [[0.0]]])
    Qf = np.diag([Q_W, Q_W, 0.0])
    return Af, Bf, Ef, Qf, 2


@pytest.mark.parametrize("with_ref", [False, True])
def test_bound_holds(with_ref):
    A, B, E, Qf, nz = toy(with_ref)
    R = np.eye(1)
    P = game_are(A, B, E, Qf, R, GAMMA, ALPHA)
    K = np.linalg.solve(R, B.T @ P)
    Pzz, Pzu, Puu = blocks(P, nz)
    Dbar, U = 1.0, 2.0
    r = uub_radii(Pzz, Pzu, Puu, U if with_ref else 0.0, Q_W, ALPHA, GAMMA, Dbar ** 2, n_pos=1)
    assert r["ok"] and r["mu"] <= r["b"] + 1e-12
    if with_ref:
        assert r["norm_Pzu"] > 1e-6                    # the cross term is really exercised
    rng = np.random.default_rng(1)
    dt, N = 1e-3, 60000
    worst = worst_pos = 0.0
    for trial in range(4):
        x = np.zeros(A.shape[0])
        if with_ref:
            x[-1] = U * (1 if trial % 2 == 0 else -1)
        hold = rng.uniform(-Dbar, Dbar, N // 200 + 1)          # bounded, piecewise-constant disturbance
        Xs, Ds = [], []
        for k in range(N):
            d = np.array([hold[k // 200]])
            Xs.append(x.copy()), Ds.append(d)
            x = x + dt * (A @ x - B @ (K @ x) + E @ d)
        Xs, Ds = np.array(Xs), np.array(Ds)
        worst = max(worst, np.linalg.norm(Xs[:, :nz], axis=1).max())
        worst_pos = max(worst_pos, np.abs(Xs[:, 0]).max())
        rho, _ = dissipation_residual(P, Xs, Xs[:, :nz], Ds, dt, Q_W, ALPHA, GAMMA)
        assert rho.max() <= 1e-3 * GAMMA ** 2 * Dbar ** 2   # (D) up to the Euler/difference error
    assert worst <= r["b"]
    assert r["b_pos"] <= r["b"] + 1e-9
    assert worst_pos <= r["b_pos"]
    assert worst_pos <= r["b_pos_H1"] <= r["b_pos"] + 1e-9      # reference constant here, so H1 applies
