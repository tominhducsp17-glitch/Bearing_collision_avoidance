"""Constants of prop:exact (docs/math_drafts/prop_exact_tracking.md, mục "c₂ tường minh", 7/12).

Error loop (per axis, isotropic): e'' + k_v e' + k_p e = w + d, with
  w : sampling of the target (velocity jump delta_L * a_hat at t_n, feed-forward a_hat held over the
      leader step) -> W = integral of w is a sawtooth, ||W||_inf <= abar * delta_L;
  d : the feedback part held over a follower step delta_f,
      d(t) = k_p (e(t) - e(t_n)) + k_v (e'(t) - e'(t_n+)),  ||d||_inf <= delta_f (k_p ebar_dot + k_v Pi_bar),
      Pi_bar = abar + m  (the input is unsaturated by (C1)).
Bounds (L1 norms of impulse responses, computed numerically here):
  c1   = || L^-1[ s/(s^2+k_v s+k_p) ] ||_1            e_w   <= c1 * abar * delta_L
  h0   = || L^-1[ 1/(s^2+k_v s+k_p) ] ||_1 (= 1/k_p if k_v^2 >= 4 k_p)
  g1   = || L^-1[ (k_v s+k_p)/(s^2+k_v s+k_p) ] ||_1  e'_w  <= (1 + g1) abar delta_L
  c2   = h0 * (k_p ebar_dot + k_v Pi_bar) / 1         e_d   <= c2 * delta_f
  mu   = k_p delta_Z + k_v delta_Z_dot  (extra ||k_p e + k_v e'|| due to sampling; must fit in m)
Run: .venv/bin/python scripts/compute_prop_constants.py   ->  results/prop_constants.md
"""
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PI_MAX, M = 5.0, 0.5
CASES = {  # k_p, k_v, max ||r_bar|| (s(0) = s_nom), ||v_c||
    "case1": (30.0, 20.0, 6.36, 5.657),
    "case2": (30.0, 40.0, 10.06, 5.657),
}
PSETS = {"BV2": dict(beta_max=0.3, rate_beta=0.18, rate_kappa=0.3),
         "BV3": dict(beta_max=0.2, rate_beta=0.23, rate_kappa=0.3),
         "def": dict(beta_max=0.6, rate_beta=0.4, rate_kappa=1.0)}


def l1(num, kp, kv, T=40.0, n=400_001):
    """L1 norm of the impulse response of num(s)/(s^2 + kv s + kp), num = (b1, b0) strictly proper."""
    r = np.roots([1.0, kv, kp])
    t = np.linspace(0.0, T, n)
    b1, b0 = num
    # partial fractions (distinct real or complex roots)
    h = sum(((b1 * ri + b0) / (ri - rj)) * np.exp(ri * t) for ri, rj in ((r[0], r[1]), (r[1], r[0]))).real
    return float(np.trapezoid(np.abs(h), t))


def main():
    lines = ["# Hằng số của prop:exact (sinh bởi scripts/compute_prop_constants.py)", "",
             "δ_L = chu kỳ leader (giữ vận tốc đích và tiếp dẫn), δ_f = chu kỳ follower (giữ Π). "
             "Khởi tạo tàu ảo tại đích (δ_c = 0, ė_hom = 0). Π̄ = ā + m, m = 0.5.", "",
             "| case | bộ | k_p, k_v | ā | c₁ | ‖h₀‖₁ (1/k_p) | g₁ | c₂ | δ_L, δ_f (ms) | c₁āδ_L (mm) | c₂δ_f (mm) | δ_e (mm) | μ (m/s²) | ā + μ ≤ Π_max |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for case, (kp, kv, rbar, V) in CASES.items():
        c1 = l1((1.0, 0.0), kp, kv)
        h0 = l1((0.0, 1.0), kp, kv)
        g1 = l1((kv, kp), kp, kv)
        for ps, P in PSETS.items():
            abar = P["rate_kappa"] * V + (P["rate_beta"] + P["beta_max"] ** 2) * rbar
            pibar = abar + M
            for dL, df in ((1e-3, 1e-3), (1e-2, 1e-3)):
                # fixed point in ebar_dot: ebar_dot = (1+g1) abar dL + c1 * ||d||, ||d|| = df (kp ebar_dot + kv pibar)
                ed = ((1 + g1) * abar * dL + c1 * df * kv * pibar) / (1 - c1 * df * kp)
                dnorm = df * (kp * ed + kv * pibar)
                c2 = h0 * (kp * ed + kv * pibar)
                dZ = c1 * abar * dL + c2 * df
                mu = kp * dZ + kv * ed
                ok = abar + mu <= PI_MAX
                lines.append(f"| {case} | {ps} | {kp:g}, {kv:g} | {abar:.2f} | {c1:.4f} | {h0:.4f} ({1 / kp:.4f}) | {g1:.3f} | {c2:.2f} | "
                             f"{dL * 1e3:g}, {df * 1e3:g} | {1e3 * c1 * abar * dL:.2f} | {1e3 * c2 * df:.2f} | {1e3 * dZ:.2f} | "
                             f"{mu:.3f} | {'đạt' if ok else '**không**'} (dư {PI_MAX - abar - mu:.2f}) |")
    lines += ["", "Ghi chú: ‖h₀‖₁ = 1/k_p vì k_v² ≥ 4k_p (cản quá tới hạn, đáp ứng xung không âm). "
              "μ là phần ‖k_p e + k_v ė‖ do lấy mẫu; điều kiện không bão hòa khi khởi tạo tại đích là ā + μ ≤ Π_max "
              "(thay cho ā + m ≤ Π_max với m ≥ μ). Bộ 'def' không thỏa (C1) ở cả hai case, đúng như đã biết."]
    out = ROOT / "results" / "prop_constants.md"
    out.write_text("\n".join(lines) + "\n")
    print(out.read_text())


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------------------------------------
# Sharp version (7/12): exact l1 gain of the sampled loop. The sampled error system is linear in the
# sequence a_hat_n (one value per leader step, ||a_hat_n|| <= abar by thm:rate (iv)), so
#   sup ||y|| = abar * sum_j |kernel_y(j)|    (per axis; for vectors ||sum_j k_j a_j|| <= sum |k_j| abar).
# Model (exactly what the runner does, follower_law="vs", virtual vessel on the target at T0):
#   at a leader instant the target velocity jumps by delta_L a_hat (e_dot jumps by -delta_L a_hat),
#   over each follower step Pi = a_hat - k_p e(t_k) - k_v e_dot(t_k+) is held, e_ddot = Pi.
# Outputs: e (sampled at follower instants and mid-steps), y = k_p e + k_v e_dot at t_k+ (enters Pi).
# ------------------------------------------------------------------------------------------------
def sharp_gains(kp, kv, dL, df, T=30.0):
    m = int(round(dL / df))
    nk = int(round(T / df))
    worst_e = worst_y = 0.0
    for phase in range(m):                      # output phase inside a leader period
        e, ed = 0.0, -dL * 1.0                  # unit a_hat at leader step 0: jump, then feed-forward
        Ke, Ky = [], []
        for k in range(nk):
            a = 1.0 if k < m else 0.0
            if k > 0 and k % m == 0:            # later leader instants: no further input (a_hat = 0)
                pass
            y = kp * e + kv * ed
            Pi = a - y
            if k % m == phase:
                Ky.append(abs(y))
            e_mid = e + 0.5 * df * ed + 0.125 * df * df * Pi
            e_new = e + df * ed + 0.5 * df * df * Pi
            if k % m == phase:
                Ke.append(max(abs(e), abs(e_mid)))
            # extremum of the quadratic inside the step
            if Pi != 0.0:
                ts = -ed / Pi
                if 0.0 < ts < df and k % m == phase:
                    Ke[-1] = max(Ke[-1], abs(e + ts * ed + 0.5 * ts * ts * Pi))
            e, ed = e_new, ed + df * Pi
        # shifting the impulse by whole leader periods = summing the kernel at this phase
        worst_e, worst_y = max(worst_e, sum(Ke)), max(worst_y, sum(Ky))
    return worst_e, worst_y


def main_sharp():
    lines = ["", "## Bản chặt (7/12): chuẩn ℓ¹ chính xác của vòng lấy mẫu", "",
             "G_e = sup Σ|nhân của e|, G_y = sup Σ|nhân của k_p e + k_v ė| (theo mọi pha trong chu kỳ leader). "
             "δ_e,lấy mẫu = G_e ā; μ = G_y ā. Không tách w và d nên không mất phần triệt tiêu.", "",
             "| case | bộ | ā | δ_L, δ_f (ms) | G_e (mm per m/s²) | δ_e lấy mẫu (mm) | G_y | μ (m/s²) | ā + μ ≤ Π_max | dư (m/s²) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for case, (kp, kv, rbar, V) in CASES.items():
        for ps, P in PSETS.items():
            abar = P["rate_kappa"] * V + (P["rate_beta"] + P["beta_max"] ** 2) * rbar
            for dL, df in ((1e-3, 1e-3), (1e-2, 1e-3)):
                Ge, Gy = sharp_gains(kp, kv, dL, df)
                mu = Gy * abar
                lines.append(f"| {case} | {ps} | {abar:.2f} | {dL * 1e3:g}, {df * 1e3:g} | {1e3 * Ge:.3f} | {1e3 * Ge * abar:.2f} | "
                             f"{Gy:.4f} | {mu:.3f} | {'đạt' if abar + mu <= PI_MAX else '**không**'} | {PI_MAX - abar - mu:.2f} |")
    return lines


if __name__ == "__main__":
    out = ROOT / "results" / "prop_constants.md"
    out.write_text(out.read_text() + "\n".join(main_sharp()) + "\n")
    print("\n".join(main_sharp()))
