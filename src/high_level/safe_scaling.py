"""Leader laws for Mốc 9: scaling decided by safety (contribution Đ1, docs/contribution_statement.md).

All laws are called once per control step (ZOH) and return the leader velocities.
Leaders are kinematic points (Paper A, item 13); the target formation p* = T p_l is linear in the
leader positions, so with  p_l_dot = kappa v_c + beta (p_l - c)  every target agent obeys the same
law  p*_k_dot = kappa v_c + beta (p*_k - c)  and  s_dot = beta s.

SafeScalingQP (ours), decision x = (beta, kappa), kappa in [0, 1] = forward-speed factor:
    min (beta - beta_nom)^2 + w_k (kappa - 1)^2
    s.t. g.(kappa v_c + beta r_k) >= -alpha h     every target k, every bank/obstacle (first_order)
         beta s >= -alpha_s (s - s_min),  beta s <= alpha_s (s_max - s),  |beta| <= beta_max
(beta, kappa) = (0, 0) is feasible whenever all h >= 0 (team at rest) -> the QP never fails;
a deadlock shows up as kappa -> 0. Escape (escape=True): kappa < kappa_th for T_dl s triggers an
active shrink beta_nom = -beta_esc for at most T_esc s, stopped as soon as kappa > kappa_ok;
two triggers are at least T_dwell s apart (no Zeno).
Rate limits |beta_dot| <= rate_beta, |kappa_dot| <= rate_kappa bound the leader acceleration
(||a_l|| <= rate_kappa ||v_c|| + rate_beta ||r|| + |beta| ||r_dot||), which enters the follower
HOCBF with the leaders (without them a bang-bang (beta, kappa) gave leader accelerations of
25–35 m/s^2 and 90 infeasible follower QPs in S2, findings 1/12 lượt 4–5). They are dropped
for one step if they conflict with the safety rows (counted in n_rate_dropped).
Coupling condition found numerically (findings 1/12 lượt 6): alpha <= rate_kappa. The first-order
CBF lets a leader approach an obstacle head-on until h ~ ||v_c||/alpha, then asks for a braking
deceleration ~ alpha ||v_c||; kappa can deliver rate_kappa ||v_c||. Defaults alpha = rate_kappa = 1,
rate_beta = 0.4 gave 0 dropped steps and 0 infeasible follower QPs in S1, S2.

PerLeaderCBF (baseline): fixed scale; each leader filters its own velocity,
min ||v - v_c||^2 s.t. g.v >= -alpha h (command-governor style, Jiang24b / Wang17 without the
deadlock perturbation), default parameters, no tuning.
FixedScale: beta = beta_fixed, kappa = 1 (Paper A with a constant schedule).
"""
import numpy as np
import quadprog

from src.high_level.leaders import formation_scale, target_formation


class _LeaderLaw:
    def __init__(self, F, items, D):
        """F: Formation; items: banks/obstacles with first_order(p, D); D: margin per agent
        (index 0..n-1, leaders first)."""
        self.F, self.items, self.D = F, items, D
        self.v_c = np.asarray(F.v_c, float)
        self.s_nom = None
        self._v_prev, self._t_prev = None, None
        self.log = {"t": [], "beta": [], "kappa": [], "s": [], "esc": [], "v_l": []}
        self.events = []

    def _finish(self, t, v_l, beta, kappa, s, esc=False):
        a_l = np.zeros_like(v_l) if self._v_prev is None or t <= self._t_prev else \
            (v_l - self._v_prev) / (t - self._t_prev)
        self._v_prev, self._t_prev = v_l.copy(), t
        for k, v in zip(("t", "beta", "kappa", "s", "esc", "v_l"), (t, beta, kappa, s, esc, v_l.copy())):
            self.log[k].append(v)
        return v_l, a_l

    def _geom(self, p_l):
        p_star = target_formation(p_l, self.F.B_fl, self.F.B_ff)
        c = self.F.C @ p_l.ravel()
        s = formation_scale(p_star)
        if self.s_nom is None:
            self.s_nom = s
        return p_star, c, s


class FixedScale(_LeaderLaw):
    def __init__(self, F, items, D, beta_fixed=0.0):
        super().__init__(F, items, D)
        self.beta_fixed = beta_fixed

    def __call__(self, p_l, t):
        _, c, s = self._geom(p_l)
        v_l = self.v_c[None, :] + self.beta_fixed * (p_l - c)
        return self._finish(t, v_l, self.beta_fixed, 1.0, s)


class PerLeaderCBF(_LeaderLaw):
    def __init__(self, F, items, D, alpha=1.0):
        super().__init__(F, items, D)
        self.alpha = alpha

    def __call__(self, p_l, t):
        _, _, s = self._geom(p_l)
        v_l = []
        for a, p in enumerate(p_l):
            C, b = [], []
            for it in self.items:
                for h, g in it.first_order(p, self.D[a]):
                    C.append(g), b.append(-self.alpha * h)
            if not C:
                v_l.append(self.v_c.copy())
                continue
            try:
                v_l.append(quadprog.solve_qp(np.eye(2), self.v_c.copy(), np.array(C).T, np.array(b))[0])
            except ValueError:
                v_l.append(np.zeros(2))
        return self._finish(t, np.array(v_l), 0.0, 1.0, s)


class SafeScalingQP(_LeaderLaw):
    def __init__(self, F, items, D, s_min_frac=0.35, s_max_frac=1.0, alpha=1.0, alpha_s=1.0,
                 beta_max=0.6, w_k=10.0, k_s=0.3, escape=True, kappa_th=0.2, T_dl=1.0,
                 T_esc=4.0, T_dwell=3.0, beta_esc=0.15, kappa_ok=0.9, rate_beta=0.4, rate_kappa=1.0):
        super().__init__(F, items, D)
        self.rate_beta, self.rate_kappa = rate_beta, rate_kappa   # 1/s^2 and 1/s; None = no limit
        self._x_prev, self._tq = None, None
        self.n_rate_dropped = 0
        self.p = dict(s_min_frac=s_min_frac, s_max_frac=s_max_frac, alpha=alpha, alpha_s=alpha_s,
                      beta_max=beta_max, w_k=w_k, k_s=k_s)
        self.escape, self.kappa_th, self.T_dl = escape, kappa_th, T_dl
        self.T_esc, self.T_dwell, self.beta_esc, self.kappa_ok = T_esc, T_dwell, beta_esc, kappa_ok
        self._low_since, self._esc_until, self._last = None, -np.inf, -np.inf
        self.n_fail = 0

    def solve(self, p_star, c, s, beta_nom, t=None):
        q = self.p
        s_min, s_max = q["s_min_frac"] * self.s_nom, q["s_max_frac"] * self.s_nom
        C, b = [], []
        for k, pk in enumerate(p_star):
            r = pk - c
            for it in self.items:
                for h, g in it.first_order(pk, self.D[k]):
                    C.append([g @ r, g @ self.v_c]), b.append(-q["alpha"] * h)
        C += [[s, 0.0], [-s, 0.0], [1, 0], [-1, 0], [0, 1], [0, -1]]
        b += [-q["alpha_s"] * (s - s_min), -q["alpha_s"] * (s_max - s), -q["beta_max"], -q["beta_max"],
              0.0, -1.0]
        G, a0 = np.diag([1.0, q["w_k"]]), np.array([beta_nom, q["w_k"]])
        if self._x_prev is not None and self.rate_beta is not None and t is not None and t > self._tq:
            dt = t - self._tq                   # rate limits -> bounded leader acceleration
            bp, kp = self._x_prev
            Cr = C + [[1, 0], [-1, 0], [0, 1], [0, -1]]
            br = b + [bp - self.rate_beta * dt, -bp - self.rate_beta * dt,
                      kp - self.rate_kappa * dt, -kp - self.rate_kappa * dt]
            try:
                x = quadprog.solve_qp(G, a0, np.array(Cr).T, np.array(br))[0]
                return self._keep(t, x)
            except ValueError:                   # safety first: drop the rate limits this step
                self.n_rate_dropped += 1
        try:
            x = quadprog.solve_qp(G, a0, np.array(C).T, np.array(b))[0]
            return self._keep(t, x)
        except ValueError:                       # only outside the safe set
            self.n_fail += 1
            return self._keep(t, np.zeros(2))

    def _keep(self, t, x):
        self._x_prev, self._tq = (float(x[0]), float(x[1])), t
        return float(x[0]), float(x[1])

    def __call__(self, p_l, t):
        p_star, c, s = self._geom(p_l)
        esc = t < self._esc_until
        bm = self.p["beta_max"]
        beta_nom = -self.beta_esc if esc else float(np.clip(self.p["k_s"] * (self.s_nom - s) / self.s_nom, -bm, bm))
        beta, kappa = self.solve(p_star, c, s, beta_nom, t)
        if self.escape:
            if esc and kappa > self.kappa_ok:
                self._esc_until, esc = t, False
            if kappa < self.kappa_th and not esc:
                self._low_since = t if self._low_since is None else self._low_since
                if t - self._low_since >= self.T_dl and t - self._last >= self.T_dwell:
                    self._esc_until, self._last, self._low_since = t + self.T_esc, t, None
                    self.events.append(t)
            else:
                self._low_since = None
        v_l = kappa * self.v_c[None, :] + beta * (p_l - c)
        return self._finish(t, v_l, beta, kappa, s, esc)
