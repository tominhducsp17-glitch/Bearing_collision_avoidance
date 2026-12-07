"""Scenarios of the paper (S1 narrow channel, S2 obstacle on a leader's target path, S2b obstacle on a
follower's path). Moved here from scripts/proto_moc9*.py (same geometry, same numbers) so that the
experiment pipeline and the tests do not import prototype scripts.

S1: straight channel on the axis of the centroid path c(t); the narrow part fits about 0.5 s_nom.
    Paper geometry (findings 3/12 onwards): L_taper = 40 m, extra_W0 = 14 m.
S2: circle R = 2 m on the target path of vessel `agent` (2 = a leader in Case 1), xi_o = 70 m ahead.
S2b: same, agent = 3 (a follower).
"""
import numpy as np

from src.high_level.leaders import target_formation
from src.safety.base import Environment
from src.safety.environment import CircleObstacle, StraightChannel

# x-coordinate along v_c (from c(0)) that the centroid must pass to count as "through"
XI_PASS = {"S1": 160.0, "S2": 96.4, "S2b": 96.4}


def _nominal(F, cfg):
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    p_star = target_formation(p_l, F.B_fl, F.B_ff)
    c0 = F.C @ p_l.ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    return p_l, p_star, c0, u


def make_channel(F, cfg, L_taper=40.0, extra_W0=14.0):
    """S1. Returns (StraightChannel, nominal half lateral width)."""
    _, p_star, c0, u = _nominal(F, cfg)
    n = np.array([-u[1], u[0]])
    half_lat = np.max(np.abs((p_star - c0) @ n))
    W0 = half_lat + 1.0 + 0.9 + extra_W0
    Wn = 0.5 * half_lat + 1.0 + 0.9 + 0.3
    return StraightChannel(c0, u, W0, Wn, xi_in=50.0, L_taper=L_taper, L_narrow=30.0), half_lat


def make_obstacle(F, cfg, xi_o=70.0, R=2.0, agent=2):
    """S2 (agent = 2) / S2b (agent = 3): circle on the target path of vessel `agent`."""
    _, p_star, _, u = _nominal(F, cfg)
    return CircleObstacle(p_star[agent - 1] + xi_o * u, R)


def scenario(F, cfg, name):
    """name in {"S1", "S2", "S2b", "S0"} -> (Environment, main hazard item or None)."""
    if name == "S1":
        ch, _ = make_channel(F, cfg)
        return Environment(banks=[ch]), ch
    if name in ("S2", "S2b"):
        ob = make_obstacle(F, cfg, agent=2 if name == "S2" else 3)
        return Environment(obstacles=[ob]), ob
    if name == "S0":
        return Environment(), None
    raise ValueError(name)


def leader_initial(F, cfg):
    """Initial leader positions (n_l, 2)."""
    return _nominal(F, cfg)[0]
