"""Exact l1 gains of the sampled exact-tracking loop (prop:exact; docs/math_drafts/prop_exact_tracking.md,
mục "c₂ tường minh", 7/12).

Model (what src/sim/runner.py does with follower_law="vs", virtual vessel on the target at T0):
  at each leader instant (period delta_L) the target velocity jumps by delta_L * a_hat (e_dot jumps by
  -delta_L a_hat); over each follower step (period delta_f) Pi = a_hat - k_p e(t_k) - k_v e_dot(t_k+) is
  held, e_ddot = Pi. The system is linear and periodic in the sequence a_hat_n with ||a_hat_n|| <= abar
  (thm:rate (iv)), hence
      sup ||e|| <= G_e abar,     sup ||k_p e + k_v e_dot|| (enters Pi) <= G_y abar,
  with G = max over the phase inside a leader period of sum |kernel|. These bounds are tight.
"""
from functools import lru_cache


@lru_cache(maxsize=64)
def sharp_gains(kp, kv, dL, df, T=30.0):
    m = int(round(dL / df))
    assert m >= 1 and abs(m * df - dL) < 1e-12, "delta_L must be a multiple of delta_f"
    nk = int(round(T / df))
    worst_e = worst_y = 0.0
    for phase in range(m):
        e, ed = 0.0, -dL
        se = sy = 0.0
        for k in range(nk):
            a = 1.0 if k < m else 0.0
            y = kp * e + kv * ed
            Pi = a - y
            if k % m == phase:
                sy += abs(y)
                v = max(abs(e), abs(e + df * ed + 0.5 * df * df * Pi))
                if Pi != 0.0:
                    ts = -ed / Pi
                    if 0.0 < ts < df:
                        v = max(v, abs(e + ts * ed + 0.5 * ts * ts * Pi))
                se += v
            e, ed = e + df * ed + 0.5 * df * df * Pi, ed + df * Pi
        worst_e, worst_y = max(worst_e, se), max(worst_y, sy)
    return worst_e, worst_y


def abar(rate_kappa, rate_beta, beta_max, v_c_norm, rbar_max, s_ratio=1.0):
    """eq:abar of thm:rate: kappa_dot ||v_c|| + (beta_dot + beta_max^2) (s_max/s_nom) max ||r_bar||."""
    return rate_kappa * v_c_norm + (rate_beta + beta_max ** 2) * s_ratio * rbar_max
