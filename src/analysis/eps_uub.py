"""ε from the UUB region of Theorem 1 of Paper A, for a quadratic critic (docs/math_drafts/eps_uub.md).

V(X) = ξ^T P ξ, ξ = [z (n_z); υ (n_u)], P = [[P_zz, P_zυ], [P_υz, P_υυ]], used in the dissipation inequality
    dV/dt <= -z^T Q z + α V(X) + γ² ||d||²,   Q = q I                                   (D)
with ||υ|| <= U and ||d||² <= D2. Two radii (section 4 of the draft):
    μ  Paper A form: dV/dt < 0 whenever ||z|| > μ, μ = sqrt(c1 / ((1 - θ1) q)), θ1 chosen as small as allowed
       (r0(θ1) <= μ(θ1), i.e. {||z|| >= μ} ⊆ Φ);
    b  ultimate bound on ||z|| through the affine sandwich l(r) <= V <= u(r) (Khalil Thm 4.18).
"""
import numpy as np


def blocks(P, n_z):
    P = 0.5 * (P + P.T)
    return P[:n_z, :n_z], P[:n_z, n_z:], P[n_z:, n_z:]


def uub_radii(Pzz, Pzu, Puu, U, q, alpha, gamma, D2, rho_bar=0.0, n_pos=2, n_theta=200001):
    """rho_bar: measured sup of the positive part of the residual of (D) for the learned critic, added to c1
    as a bounded approximation error (DECISIONS.md K5). n_pos: the first n_pos components of z are the
    position error (b_pos: projection of the sublevel set on them, the tighter bound of K2 (1))."""
    lz = np.linalg.eigvalsh(Pzz)
    lu = np.linalg.eigvalsh(Puu) if Puu.size else np.zeros(1)
    lzmin, lzmax = float(lz[0]), float(lz[-1])
    k = 2.0 * (np.linalg.norm(Pzu, 2) if Pzu.size else 0.0) * U           # L_V(0) = 2 ||P_zυ|| U
    V0p, V0m = max(float(lu[-1]), 0.0) * U ** 2, min(float(lu[0]), 0.0) * U ** 2
    c1 = alpha * V0p + gamma ** 2 * D2 + rho_bar
    lzp = max(lzmax, 0.0)
    out = {"lam_min_Pzz": lzmin, "lam_max_Pzz": lzmax, "norm_Pzu": k / (2 * U) if U > 0 else 0.0,
           "lam_min_Puu": float(lu[0]), "lam_max_Puu": float(lu[-1]), "U": U, "k": k,
           "V0_plus": V0p, "V0_minus": V0m, "c1": c1, "c1_dist": gamma ** 2 * D2, "c1_value": alpha * V0p, "c1_rho": rho_bar}
    a = q - alpha * lzp
    if a <= 0:
        return out | {"theta1": np.nan, "mu": np.nan, "r_star": np.nan, "b": np.nan, "b_pos": np.nan, "ok": False,
                      "why": "q <= α λ_max(P_zz): (D) gives no decrease"}
    # exact root of -a r² + α k r + c1 = 0 (no θ1 split)
    out["r_star"] = (alpha * k + np.sqrt((alpha * k) ** 2 + 4 * a * c1)) / (2 * a)
    th = np.linspace(alpha * lzp / q, 1.0, n_theta)[1:-1]
    mu = np.sqrt(c1 / ((1.0 - th) * q))
    r0 = k * alpha / (th * q - alpha * lzp)
    okk = r0 <= mu
    if not okk.any():
        return out | {"theta1": np.nan, "mu": np.nan, "b": np.nan, "b_pos": np.nan, "ok": False, "why": "no θ1 with r0 <= μ"}
    j = int(np.argmin(np.where(okk, mu, np.inf)))
    out["theta1"], out["mu"] = float(th[j]), float(mu[j])
    out["u_mu"] = lzmax * out["mu"] ** 2 + k * out["mu"] + V0p        # sublevel value 𝓊(μ)
    if lzmin <= 0:
        return out | {"b": np.nan, "b_pos": np.nan, "b_pos_H1": np.nan, "ok": False, "why": "P_zz not positive definite"}
    out["b"] = (k + np.sqrt(k ** 2 + 4 * lzmin * (out["u_mu"] - V0m))) / (2 * lzmin)
    # tighter (K2 (1)): threshold r* instead of μ(θ1), and the position part of the sublevel set {V <= 𝓊(r*)}:
    # z'Pz + 2z'w <= 𝓊 - V0⁻, w = P_zυ υ  =>  (z + P⁻¹w)'P(z + P⁻¹w) <= 𝓊 - V0⁻ + U² λ_max(P_υz P⁻¹ P_zυ) =: ϱ²
    # =>  ||χ z|| <= U ||χ P⁻¹ P_zυ|| + ϱ sqrt(λ_max(χ P⁻¹ χ'))
    Pi = np.linalg.inv(Pzz)
    u_r = lzmax * out["r_star"] ** 2 + k * out["r_star"] + V0p
    cross = float(np.linalg.eigvalsh(Pzu.T @ Pi @ Pzu)[-1]) if Pzu.size else 0.0
    rho2 = u_r - V0m + U ** 2 * cross
    chi = np.eye(len(Pzz))[:n_pos]
    shift = U * (np.linalg.norm(chi @ Pi @ Pzu, 2) if Pzu.size else 0.0)
    out["u_rstar"] = u_r
    lam_chi = float(np.linalg.eigvalsh(chi @ Pi @ chi.T)[-1])
    out["b_pos"] = float(shift + np.sqrt(rho2 * lam_chi))
    # Under Assumption 1 of Paper A (υ_d constant after T1; DECISIONS.md Q5) the offset υ'P_υυυ is constant
    # along the trajectory, so it cancels: W = V - V([0, Ω]) = z'Pz + 2z'w has dW/dt = dV/dt and
    # W <= λ_max r² + k r =: 𝓊_W(r) whenever ||z|| <= r. Ultimately W <= 𝓊_W(r*), hence
    # ||χ z|| <= U ||χ P⁻¹ P_zυ|| + sqrt((𝓊_W(r*) + U² λ_max(P_υz P⁻¹ P_zυ)) λ_max(χ P⁻¹ χ')).
    uW = lzmax * out["r_star"] ** 2 + k * out["r_star"]
    out["b_pos_H1"] = float(shift + np.sqrt((uW + U ** 2 * cross) * lam_chi))
    out["ok"], out["why"] = True, ""
    return out


def quad_value(P, xi):
    """V = ξ^T P ξ for xi of shape (..., n)."""
    return np.einsum("...i,ij,...j->...", xi, P, xi)


def dissipation_residual(P, Xi, Z, delta, dt, q, alpha, gamma):
    """ρ_k = (V_{k+1} - V_k)/dt + q||z_k||² - α V_k - γ²||δ_k||² along a recorded trajectory. Forward
    differences, because δ (and τ, Π) are held over [t_k, t_k+1) (ZOH of the simulator), so the step from
    k to k+1 is driven by δ_k. Xi: (N, n) basis coordinates ξ, Z: (N, n_z), delta: (N, m). Returns
    (ρ of length N-1, V). (D) holds iff ρ <= 0 (up to O(dt))."""
    V = quad_value(P, Xi)
    dV = np.diff(V) / dt
    return dV + q * np.sum(Z[:-1] ** 2, axis=-1) - alpha * V[:-1] - gamma ** 2 * np.sum(delta[:-1] ** 2, axis=-1), V
