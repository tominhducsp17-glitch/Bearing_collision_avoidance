"""Sharp l1 gains of the sampled exact-tracking loop (src/analysis/sampling.py, prop:exact).
Brute-force check: simulate the sampled error model for input sequences a_hat_n with |a_hat_n| <= 1
(random, and the worst-case sign pattern), compare with G_e, G_y."""
import numpy as np
import pytest

from src.analysis.sampling import sharp_gains


def simulate(kp, kv, dL, df, a_seq):
    m = int(round(dL / df))
    e, ed = 0.0, 0.0
    E, Y = [], []
    for n, a in enumerate(a_seq):
        ed -= dL * a                       # target velocity jump at the leader instant
        for _ in range(m):
            y = kp * e + kv * ed
            Pi = a - y
            Y.append(abs(y))
            E.append(max(abs(e), abs(e + 0.5 * df * ed + 0.125 * df * df * Pi)))
            e, ed = e + df * ed + 0.5 * df * df * Pi, ed + df * Pi
    return max(E), max(Y)


@pytest.mark.parametrize("kp,kv,dL", [(30.0, 20.0, 1e-3), (30.0, 40.0, 1e-3), (30.0, 20.0, 1e-2)])
def test_gains_bound_and_tight(kp, kv, dL):
    df = 1e-3
    Ge, Gy = sharp_gains(kp, kv, dL, df, T=15.0)
    rng = np.random.default_rng(0)
    N = int(round(8.0 / dL))
    for _ in range(3):
        se, sy = simulate(kp, kv, dL, df, rng.uniform(-1, 1, N))
        assert se <= Ge * (1 + 1e-6) and sy <= Gy * (1 + 1e-6)
    # worst case for e at the last sample: a_hat_n = sign of the kernel, reversed in time
    m = int(round(dL / df))
    K = []
    e, ed = 0.0, -dL
    for k in range(int(round(8.0 / df))):
        a = 1.0 if k < m else 0.0
        Pi = a - (kp * e + kv * ed)
        if k % m == 0:
            K.append(e)
        e, ed = e + df * ed + 0.5 * df * df * Pi, ed + df * Pi
    signs = np.sign(K[::-1])
    se, _ = simulate(kp, kv, dL, df, signs)
    assert se >= 0.9 * Ge            # the bound is attained up to the in-step/phase refinements
