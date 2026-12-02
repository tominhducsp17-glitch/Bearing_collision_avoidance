"""Channel banks for the safety layer (Mốc 8–9).

StraightChannel: axis through o with unit direction u, lateral unit n = R(+90°) u.
Half-width w(xi) narrows from W0 to Wn by a cosine taper (C1; w'' jumps at the taper ends,
which only makes h_ddot piecewise continuous, fine for the HOCBF), then widens back.
Coordinates of a point p: xi = u.(p - o) (along), eta = n.(p - o) (lateral).

Bank sigma in {+1 (left, +n), -1 (right)}, margin D (= d_safe + eps_i):
    h      = w(xi) - sigma eta - D                      (signed lateral clearance minus margin)
    h_dot  = g . v,          g = w'(xi) u - sigma n
    h_ddot = w''(xi) (u.v)^2 + g . Pi
HOCBF order 2 (same a1, a2 as the pair constraint, src/safety/cbf.py):
    g . Pi >= -w'' (u.v)^2 - (a1 + a2) h_dot - a1 a2 h                       (**)
The lateral clearance w - |eta| is the exact distance to the bank only for a straight bank;
on the taper it overestimates by a factor 1/cos(atan w') <= 1.05 for the slopes used here.
"""
import numpy as np


class StraightChannel:
    def __init__(self, o, u, W0, Wn, xi_in, L_taper, L_narrow):
        self.o = np.asarray(o, float)
        self.u = np.asarray(u, float) / np.linalg.norm(u)
        self.n = np.array([-self.u[1], self.u[0]])
        self.W0, self.Wn = float(W0), float(Wn)
        self.a, self.b = xi_in, xi_in + L_taper
        self.c, self.d = self.b + L_narrow, self.b + L_narrow + L_taper
        # Lipschitz constant of the lateral clearance q = w(xi) - sigma eta: sup sqrt(1 + w'^2);
        # the follower bank margin is d_safe + lip * eps_i (thm:safety, eq:h-fb).
        self.lip = float(np.sqrt(1.0 + (np.pi * (self.W0 - self.Wn) / (2.0 * L_taper)) ** 2))

    def coords(self, p):
        r = np.asarray(p, float) - self.o
        return r @ self.u, r @ self.n

    @staticmethod
    def _ramp(x, x0, x1):
        """0 -> 1 cosine ramp: value, first and second derivative (vectorised)."""
        L = x1 - x0
        s = np.clip((x - x0) / L, 0.0, 1.0)
        inside = (x > x0) & (x < x1)
        f = 0.5 - 0.5 * np.cos(np.pi * s)
        df = np.where(inside, 0.5 * np.pi * np.sin(np.pi * s) / L, 0.0)
        ddf = np.where(inside, 0.5 * np.pi ** 2 * np.cos(np.pi * s) / L ** 2, 0.0)
        return f, df, ddf

    def w(self, xi):
        """(w, w', w'') at xi."""
        f1, d1, dd1 = self._ramp(xi, self.a, self.b)
        f2, d2, dd2 = self._ramp(xi, self.c, self.d)
        k = self.W0 - self.Wn
        return self.W0 - k * (f1 - f2), -k * (d1 - d2), -k * (dd1 - dd2)

    def clearance(self, p):
        xi, eta = self.coords(p)
        return float(self.w(xi)[0] - abs(eta))

    def walls(self, xi):
        w = self.w(np.asarray(xi, float))[0]
        base = self.o[None, :] + np.asarray(xi)[:, None] * self.u[None, :]
        return base + w[:, None] * self.n, base - w[:, None] * self.n

    def first_order(self, p, D):
        """Leader QP (velocity level): [(h, g)] for both banks, h_dot = g . p_dot."""
        xi, eta = self.coords(p)
        w, dw, _ = self.w(xi)
        return [(float(w - sg * eta - D), dw * self.u - sg * self.n) for sg in (1.0, -1.0)]

    def hocbf_rows(self, p, v, D, a1, a2):
        """Follower filter: [(g, b, h, psi1)] with constraint g . Pi >= b, Eq. (**)."""
        xi, eta = self.coords(p)
        w, dw, ddw = self.w(xi)
        uv = self.u @ v
        out = []
        for sg in (1.0, -1.0):
            h = float(w - sg * eta - D)
            g = dw * self.u - sg * self.n
            hd = float(g @ v)
            b = -ddw * uv ** 2 - (a1 + a2) * hd - a1 * a2 * h
            out.append((g, float(b), h, hd + a1 * h))
        return out


class CircleObstacle:
    """Static circular obstacle (centre o, radius R). Same interface as StraightChannel.
    Leader QP (first order):  h = ||p - o|| - R - D,  h_dot = g . p_dot,  g = (p - o)/||p - o||.
    Follower HOCBF (second order, as the pair constraint of src/safety/cbf.py with the obstacle
    as a static agent):  h = ||p - o||^2 - (R + D)^2,  2 (p - o) . Pi >= -2||v||^2 - (a1+a2) h_dot - a1 a2 h."""

    def __init__(self, o, R):
        self.o, self.R = np.asarray(o, float), float(R)
        self.lip = 1.0                                  # ||p - o|| - R is 1-Lipschitz

    def clearance(self, p):
        return float(np.linalg.norm(np.asarray(p, float) - self.o) - self.R)

    def first_order(self, p, D):
        d = np.asarray(p, float) - self.o
        r = np.linalg.norm(d)
        return [(float(r - self.R - D), d / r)]

    def hocbf_rows(self, p, v, D, a1, a2):
        d = np.asarray(p, float) - self.o
        h = float(d @ d - (self.R + D) ** 2)
        hd = float(2.0 * d @ v)
        b = -2.0 * v @ v - (a1 + a2) * hd - a1 * a2 * h
        return [(2.0 * d, float(b), h, hd + a1 * h)]
