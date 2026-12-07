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


# ----------------------------------------------------------------------------------------------
# Rate-limited leader law with a braking certificate (tuần 3–10/12, findings 4/12).
#
# (beta, kappa) are STATES with |beta_dot| <= rb, |kappa_dot| <= rk (never dropped). Braking plan
# from a choice x = (beta, kappa) at step n: from step n+1 on, |beta| and kappa decrease at the
# maximal rates to 0. Under this plan the centroid moves by v_c * a and the scale by the factor b,
#     a in [0, Kd(kappa)],   b in conv{1, exp(Bd(beta))},
# with Kd, Bd the discrete sums of the plan (current step included). Hence every target point
# p_k = c + lambda r_bar_k stays in the parallelogram
#     Q_k(x) = { p_k + a v_c + (b - 1) lambda r_bar_k },
# in CONTINUOUS time, between samples too. Certificate: every Q_k(x) is hazard-free (margin D_k)
# and the final scale lies in [s_min, s_max].
# Recursive feasibility: the brake successor x_b of the previous choice is rate-admissible, and
# its plan is the tail of the previous plan, so Q_k(x_b) at step n is contained in Q_k(x_prev) at
# step n-1 (both a- and b-ranges nest) -> certified. The law is therefore always defined, never
# drops the rate limits, and needs no slack. Choice: the QP proposal of SafeScalingQP restricted
# to the rate box; if it is not certified, the largest certified point on the segment
# [x_b, proposal] (bisection).
# Certification on a grid with a Lipschitz margin: min over Q of h >= min over the grid - L * diam/2,
# with L = item.lip (lateral clearance of the bank) or 1 (circle); exact, not an approximation.
# ----------------------------------------------------------------------------------------------
def _plan_sum(x, rate, dt):
    """dt * sum_{j>=0} max(|x| - j rate dt, 0), signed like x: the integral of the braking plan."""
    ax = abs(x)
    if ax == 0.0:
        return 0.0
    m = int(np.floor(ax / (rate * dt) + 1e-12))
    return float(np.sign(x) * dt * ((m + 1) * ax - rate * dt * m * (m + 1) / 2.0))


def _plan_scale(beta, rate, dt):
    """Scale factor of the braking plan under the ZOH leader update of the runner (the leader
    VELOCITY is held over a step, so the scale is multiplied by (1 + beta_j dt) per step, not by
    exp(beta_j dt)):  prod_{j>=0} (1 + beta_j dt),  beta_j = sign(beta) max(|beta| - j rate dt, 0)."""
    ab = abs(beta)
    if ab == 0.0:
        return 1.0
    m = int(np.floor(ab / (rate * dt) + 1e-12))
    bj = np.sign(beta) * (ab - rate * dt * np.arange(m + 1))
    return float(np.exp(np.log1p(bj * dt).sum()))


def _hmin(item, P, D):
    """Vectorised clearance minus margin of points P (N, 2) to a bank pair or a circle."""
    if hasattr(item, "w"):
        r = P - item.o
        xi, eta = r @ item.u, r @ item.n
        return item.w(xi)[0] - np.abs(eta) - D
    return np.linalg.norm(P - item.o, axis=1) - item.R - D


def _dist_point_parallelogram(o, p0, e1, e2):
    """Euclidean distance from o to the parallelogram {p0 + a e1 + b e2 : a, b in [0, 1]}
    (0 if inside). e2 may point either way; degenerate edges are handled."""
    # plain-float 2-D arithmetic (this is the hot spot of the leader law; numpy overhead dominated)
    ox, oy = float(o[0]) - float(p0[0]), float(o[1]) - float(p0[1])
    ux, uy, vx, vy = float(e1[0]), float(e1[1]), float(e2[0]), float(e2[1])
    det = ux * vy - uy * vx
    if abs(det) > 1e-12:
        a = (ox * vy - oy * vx) / det
        b = (ux * oy - uy * ox) / det
        if -1e-12 <= a <= 1 + 1e-12 and -1e-12 <= b <= 1 + 1e-12:
            return 0.0
    d2 = np.inf
    for (sx, sy, dx, dy) in ((0.0, 0.0, ux, uy), (ux, uy, vx, vy), (ux + vx, uy + vy, -ux, -uy), (vx, vy, -vx, -vy)):
        L2 = dx * dx + dy * dy
        wx, wy = ox - sx, oy - sy
        tt = 0.0 if L2 < 1e-18 else min(max((wx * dx + wy * dy) / L2, 0.0), 1.0)
        qx, qy = wx - tt * dx, wy - tt * dy
        d2 = min(d2, qx * qx + qy * qy)
    return float(np.sqrt(d2))


class SafeScalingBrake(SafeScalingQP):
    def __init__(self, F, items, D, grid=7, cert="para", n_box=12, **kw):
        kw.setdefault("rate_beta", 0.4)
        kw.setdefault("rate_kappa", 1.0)
        super().__init__(F, items, D, **kw)
        self.grid = grid
        self.cert, self.n_box = cert, n_box   # "para": one parallelogram; "stair": n_box boxes along the path
        self.n_blend = 0            # steps where the proposal was not certified (blended)
        self.n_prop_relaxed = 0     # steps where the QP proposal had to drop its CBF rows
        self.n_cert_fail = 0        # grid bound of the brake successor < 0 (it is still safe: its box is
                                    # inside the previous certified box; the grid bound is only sufficient)
        self.cert_margin_min = np.inf

    def _plan_points(self, x, dt):
        """(a_j, b_j), j = 0..M, of the braking plan (ZOH): a = dt sum kappa^(i), b = prod (1 + dt beta^(i))."""
        beta, kappa = x
        mk = int(np.floor(kappa / (self.rate_kappa * dt) + 1e-12)) + 1
        mb = int(np.floor(abs(beta) / (self.rate_beta * dt) + 1e-12)) + 1
        M = max(mk, mb)
        j = np.arange(M)
        kj = np.maximum(kappa - j * self.rate_kappa * dt, 0.0)
        bj = np.sign(beta) * np.maximum(abs(beta) - j * self.rate_beta * dt, 0.0)
        a = np.r_[0.0, np.cumsum(dt * kj)]
        b = np.r_[1.0, np.exp(np.cumsum(np.log1p(dt * bj)))]
        return a, b

    def _certificate(self, x, p_star, c, s, dt):
        if self.cert == "stair":
            return self._certificate_stair(x, p_star, c, s, dt)
        return self._certificate_para(x, p_star, c, s, dt)

    def _certificate_stair(self, x, p_star, c, s, dt):
        """Union of n_box boxes along the braking path: a, b are monotone, so the path between two
        sampled plan points lies in the (a, b)-box they span; each box is a small parallelogram."""
        a, b = self._plan_points(x, dt)
        q = self.p
        s_end = s * b[-1]
        worst = min(s_end - q["s_min_frac"] * self.s_nom, q["s_max_frac"] * self.s_nom - s_end + 1e-9)
        idx = np.unique(np.linspace(0, len(a) - 1, self.n_box + 1).round().astype(int))
        a0, a1, b0, b1 = a[idx[:-1]], a[idx[1:]], b[idx[:-1]], b[idx[1:]]
        g = np.linspace(0.0, 1.0, 3)
        GA, GB = np.meshgrid(g, g)
        GA, GB = GA.ravel(), GB.ravel()
        for k, pk in enumerate(p_star):
            r = pk - c
            for it in self.items:
                if hasattr(it, "R"):
                    for i in range(len(a0)):
                        o = pk + a0[i] * self.v_c + (b0[i] - 1.0) * r
                        m = _dist_point_parallelogram(it.o, o, (a1[i] - a0[i]) * self.v_c, (b1[i] - b0[i]) * r)
                        worst = min(worst, m - it.R - self.D[k])
                else:
                    A = a0[:, None] + GA[None, :] * (a1 - a0)[:, None]
                    B = b0[:, None] + GB[None, :] * (b1 - b0)[:, None]
                    P = pk[None, None, :] + A[..., None] * self.v_c + (B[..., None] - 1.0) * r
                    h = _hmin(it, P.reshape(-1, 2), self.D[k]).reshape(A.shape).min(axis=1)
                    diam = 0.5 * (np.abs(a1 - a0) * np.linalg.norm(self.v_c) + np.abs(b1 - b0) * np.linalg.norm(r))
                    worst = min(worst, float((h - getattr(it, "lip", 1.0) * diam / 2.0).min()))
        return worst

    def _certificate_para(self, x, p_star, c, s, dt):
        """min over targets and hazards of (certified clearance of Q_k(x)); scale check."""
        beta, kappa = x
        q = self.p
        Kd = _plan_sum(kappa, self.rate_kappa, dt)
        E = _plan_scale(beta, self.rate_beta, dt)
        s_end = s * E
        lo = s_end - q["s_min_frac"] * self.s_nom
        hi = q["s_max_frac"] * self.s_nom - s_end
        worst = min(lo, hi + 1e-9)
        if getattr(self, "_grid_AB", None) is None:
            g = np.linspace(0.0, 1.0, self.grid)
            A, B = np.meshgrid(g, g)
            self._grid_AB = (A.ravel(), B.ravel())
        A, B = self._grid_AB
        cell = 1.0 / (self.grid - 1)
        for k, pk in enumerate(p_star):
            r = pk - c
            ea, eb = Kd * self.v_c, (E - 1.0) * r
            P = pk[None, :] + A[:, None] * ea[None, :] + B[:, None] * eb[None, :]
            diam = cell * (np.linalg.norm(ea) + np.linalg.norm(eb))
            for it in self.items:
                if hasattr(it, "R"):                    # circle: exact distance centre -> Q_k
                    m = _dist_point_parallelogram(it.o, pk, ea, eb) - it.R - self.D[k]
                else:                                   # bank: grid + Lipschitz margin
                    m = float(_hmin(it, P, self.D[k]).min()) - getattr(it, "lip", 1.0) * diam / 2.0
                worst = min(worst, m)
        return worst

    def __call__(self, p_l, t):
        p_star, c, s = self._geom(p_l)
        esc = t < self._esc_until
        bm = self.p["beta_max"]
        beta_nom = -self.beta_esc if esc else float(np.clip(self.p["k_s"] * (self.s_nom - s) / self.s_nom, -bm, bm))
        if self._x_prev is None:                      # t = 0: previous state (0, 1) (A2-like)
            self._x_prev, self._tq = (0.0, 1.0), t - 1e-3
        dt = max(t - self._tq, 1e-9)
        bp, kp = self._x_prev
        rb, rk = self.rate_beta * dt, self.rate_kappa * dt
        lo_b, hi_b = max(bp - rb, -bm), min(bp + rb, bm)
        lo_k, hi_k = max(kp - rk, 0.0), min(kp + rk, 1.0)
        x_prop = self._proposal(p_star, c, s, beta_nom, (lo_b, hi_b, lo_k, hi_k))
        x_b = (float(np.sign(bp) * max(abs(bp) - rb, 0.0)), max(kp - rk, 0.0))
        if self._certificate(x_prop, p_star, c, s, dt) >= 0.0:
            x = x_prop
        else:
            self.n_blend += 1
            mb = self._certificate(x_b, p_star, c, s, dt)
            if mb < 0.0:
                self.n_cert_fail += 1
            lo, hi = 0.0, 1.0
            for _ in range(14):
                mid = 0.5 * (lo + hi)
                xm = tuple(np.asarray(x_b) + mid * (np.asarray(x_prop) - np.asarray(x_b)))
                if self._certificate(xm, p_star, c, s, dt) >= 0.0:
                    lo = mid
                else:
                    hi = mid
            x = tuple(float(v) for v in np.asarray(x_b) + lo * (np.asarray(x_prop) - np.asarray(x_b)))
        self.cert_margin_min = min(self.cert_margin_min, self._certificate(x, p_star, c, s, dt))
        beta, kappa = x
        self._x_prev, self._tq = (beta, kappa), t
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

    def _proposal(self, p_star, c, s, beta_nom, box):
        """QP of SafeScalingQP (first-order CBF rows, s rows) restricted to the rate box; if
        infeasible, the same QP without the CBF rows (always feasible: the box is non-empty)."""
        q = self.p
        lo_b, hi_b, lo_k, hi_k = box
        s_min, s_max = q["s_min_frac"] * self.s_nom, q["s_max_frac"] * self.s_nom
        C, b = [], []
        for k, pk in enumerate(p_star):
            r = pk - c
            for it in self.items:
                for h, g in it.first_order(pk, self.D[k]):
                    C.append([g @ r, g @ self.v_c]), b.append(-q["alpha"] * h)
        Cs = [[s, 0.0], [-s, 0.0]]
        bs = [-q["alpha_s"] * (s - s_min), -q["alpha_s"] * (s_max - s)]
        Cb = [[1, 0], [-1, 0], [0, 1], [0, -1]]
        bb = [lo_b, -hi_b, lo_k, -hi_k]
        G, a0 = np.diag([1.0, q["w_k"]]), np.array([beta_nom, q["w_k"]])
        for rows, rhs in ((C + Cs + Cb, b + bs + bb), (Cb, bb)):
            try:
                return tuple(float(v) for v in quadprog.solve_qp(G, a0, np.array(rows, float).T, np.array(rhs, float))[0])
            except ValueError:
                self.n_prop_relaxed += 1
        return (min(max(0.0, lo_b), hi_b), hi_k)
