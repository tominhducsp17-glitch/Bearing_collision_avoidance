"""Bước c (WORKFLOW_PAPER.md) cho lem:target_dynamics và thm:feasibility (Định lý 2).

Kiểm bằng số từng bước của bản phác thảo (Paper_1_draft/math/theorems/thm_feasibility.tex):
  [L]  Bổ đề: với ṗ_l = κ v_c + β (p_l - c): ṗ*_k = κ v_c + β (p*_k - c), ċ = κ v_c, ṡ = β s.
  [i]  (β, κ) = (0, 0) khả thi tại mọi trạng thái có h ≥ 0, s ∈ [s_min, s_max]; QP không bao giờ
       vô nghiệm; h của mọi đích và s giữ trong tập an toàn (luật leader KHÔNG có giới hạn tốc độ
       đổi, đúng như phát biểu; tích phân ZOH nên cho phép sai số O(dt)).
  [ii] Khi (β_f, 1) khả thi: κ* ≥ 1 - |β_f - β_nom| / sqrt(w_κ) ≥ 1 - 2 β_max / sqrt(w_κ).
  [iii] Kênh thẳng: điều kiện B2, B3 (tính trên lưới ξ) suy ra κ = 1 khả thi; đối chiếu với tần
       suất κ = 1 khả thi thật dọc quỹ đạo, cho nhiều độ dài đoạn vát L.
Script tự sinh dữ liệu (chỉ mô phỏng tầng cao, đích, không cần results/).
Chạy:  .venv/bin/python scripts/check_thm_feasibility.py   (khoảng 1–2 phút)
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from src.config import load_case                                     # noqa: E402
from src.high_level.leaders import formation_scale, target_formation  # noqa: E402
from src.high_level.safe_scaling import SafeScalingQP                 # noqa: E402
from src.sim.runner import Formation                                  # noqa: E402
from proto_moc9 import make_channel                                   # noqa: E402
from proto_moc9_s2 import make_s2                                     # noqa: E402

TOL = 1e-6
D_SAFE, EPS = 1.0, 0.485                                              # ε_cal S1, IRL (calib.md)


def margins(F):
    return [D_SAFE] * F.nl + [D_SAFE + EPS] * len(F.followers)


# ------------------------------------------------------------------------------------ [L]
def check_lemma(F, rng, n=200, h=1e-6):
    err = 0.0
    for _ in range(n):
        p_l = rng.normal(0, 10, (F.nl, 2))
        beta, kappa = rng.uniform(-0.6, 0.6), rng.uniform(0, 1)
        v_c = np.asarray(F.v_c, float)
        c = F.C @ p_l.ravel()
        v_l = kappa * v_c + beta * (p_l - c)
        P0, P1 = target_formation(p_l, F.B_fl, F.B_ff), target_formation(p_l + h * v_l, F.B_fl, F.B_ff)
        dP = (P1 - P0) / h
        pred = kappa * v_c + beta * (P0 - c)
        dc = (F.C @ (p_l + h * v_l).ravel() - c) / h
        ds = (formation_scale(P1) - formation_scale(P0)) / h
        err = max(err, np.abs(dP - pred).max(), np.abs(dc - kappa * v_c).max(),
                  abs(ds - beta * formation_scale(P0)))
        assert np.allclose(P0.mean(axis=0), c), "c phải là trọng tâm của đội hình đích"
    return err


# --------------------------------------------------------------------------- QP rows (như code)
def rows(law, p_star, c, s):
    q = law.p
    s_min, s_max = q["s_min_frac"] * law.s_nom, q["s_max_frac"] * law.s_nom
    C, b, H = [], [], []
    for k, pk in enumerate(p_star):
        r = pk - c
        for it in law.items:
            for hh, g in it.first_order(pk, law.D[k]):
                C.append([g @ r, g @ law.v_c]), b.append(-q["alpha"] * hh), H.append(hh)
    C += [[s, 0.0], [-s, 0.0], [1, 0], [-1, 0], [0, 1], [0, -1]]
    b += [-q["alpha_s"] * (s - s_min), -q["alpha_s"] * (s_max - s), -q["beta_max"], -q["beta_max"], 0.0, -1.0]
    return np.array(C), np.array(b), np.array(H)


def beta_interval_kappa1(C, b):
    """{β : C [β, 1] >= b} (rows có hệ số κ được thế κ = 1; hai hàng chặn κ bỏ qua)."""
    lo, hi = -np.inf, np.inf
    for (cb, ck), bb in zip(C[:-2], b[:-2]):
        rhs = bb - ck
        if abs(cb) < 1e-12:
            if rhs > TOL:
                return None
        elif cb > 0:
            lo = max(lo, rhs / cb)
        else:
            hi = min(hi, rhs / cb)
    return (lo, hi) if lo <= hi + TOL else None


def simulate(cfg, items, T=40.0, dt=0.005):
    """Chỉ tầng cao (đội hình đích), luật leader của ta, KHÔNG có giới hạn tốc độ đổi."""
    F = Formation(cfg)
    law = SafeScalingQP(F, items, margins(F), rate_beta=None)
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    q, w = law.p, law.p["w_k"]
    out = {"zero_ok": True, "h_min": np.inf, "s_ok": True, "k1_feasible": 0, "steps": 0,
           "kappa_bound_ok": True, "kappa_min": 1.0, "kappa_bound_worst": np.inf}
    for k in range(int(T / dt)):
        t = k * dt
        p_star = target_formation(p_l, F.B_fl, F.B_ff)
        c, s = F.C @ p_l.ravel(), formation_scale(p_star)
        if law.s_nom is None:
            law.s_nom = s
        C, b, H = rows(law, p_star, c, s)
        out["h_min"] = min(out["h_min"], H.min())
        out["s_ok"] &= (q["s_min_frac"] * law.s_nom - 1e-3 <= s <= q["s_max_frac"] * law.s_nom + 1e-3)
        out["zero_ok"] &= bool(np.all(C @ np.zeros(2) - b >= -TOL)) if H.min() >= 0 else True
        I1 = beta_interval_kappa1(C, b)
        v_l, _ = law(p_l, t)
        beta, kappa = law.log["beta"][-1], law.log["kappa"][-1]
        beta_nom = (-law.beta_esc if law.log["esc"][-1] else
                    float(np.clip(q["k_s"] * (law.s_nom - s) / law.s_nom, -q["beta_max"], q["beta_max"])))
        if I1 is not None:
            out["k1_feasible"] += 1
            bf = float(np.clip(beta_nom, *I1))
            bound = 1 - abs(bf - beta_nom) / np.sqrt(w)
            out["kappa_bound_ok"] &= kappa >= bound - 1e-6
            out["kappa_bound_worst"] = min(out["kappa_bound_worst"], kappa - bound)
        out["kappa_min"] = min(out["kappa_min"], kappa)
        out["steps"] += 1
        p_l = p_l + dt * v_l
    out["n_fail"] = law.n_fail
    out["global_kappa_bound"] = 1 - 2 * q["beta_max"] / np.sqrt(w)
    return out


# ------------------------------------------------------------------------------------ [iii]
def channel_conditions(cfg, ch, alpha=1.0, alpha_s=1.0, beta_max=0.6, lam_min=0.35, n=4000):
    """B2: m(ξ) = α(w - D_max) + w' V - β_max |w'| a_max >= 0 ∀ξ, và α >= β_max.
    B3 (mỗi tàu k ở mép gần, b_k != 0, và mỗi ξ có w'(ξ) < 0):
       slope |w'(ξ)| |a_k| < |b_k| với MỌI ξ (B3a);  F_k(λ) = min(β_max λ, α_s(λ - λ_min)) (|b_k| - |w'||a_k|) - α(λ|b_k| - φ_k) >= 0
       tại hai đầu λ_lo = max(λ_min, φ_k/|b_k|), λ_hi = min(1, (w - D_k)/|b_k|),  φ_k = w - D_k + w' V/α.
    (a_k, b_k): độ lệch dọc/ngang của đích k so với tâm, ở kích thước danh định."""
    F = Formation(cfg)
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    P = target_formation(p_l, F.B_fl, F.B_ff)
    c0 = F.C @ p_l.ravel()
    ab = np.array([[(pk - c0) @ ch.u, (pk - c0) @ ch.n] for pk in P])
    D = np.array(margins(F))
    V = np.linalg.norm(F.v_c)
    a_max, D_max = np.abs(ab[:, 0]).max(), D.max()
    xi = np.linspace(ch.a - 1, ch.d + 1, n)
    w, dw, _ = ch.w(xi)
    m = alpha * (w - D_max) + dw * V - beta_max * np.abs(dw) * a_max
    B2 = bool(m.min() >= -1e-9 and alpha >= beta_max)
    worst = np.inf
    slope_ok = True
    exempt = []
    for k in range(len(P)):
        ak, bk = abs(ab[k, 0]), abs(ab[k, 1])
        if bk < 1e-9:
            continue
        # Bước 2' (1/12): tàu gần trục, mọi hàng phía gần đúng với mọi β ∈ [-β_max, 0] nếu
        # m_k(ξ) = α(w - |b_k| - D_k) + w' V - β_max max(0, |w'||a_k| - |b_k|) >= 0 với mọi ξ.
        mk = alpha * (w - bk - D[k]) + dw * V - beta_max * np.maximum(0.0, np.abs(dw) * ak - bk)
        if mk.min() >= -1e-9:
            exempt.append(k + 1)
            continue
        if np.any(np.abs(dw) * ak >= bk):          # B3(a): mọi ξ, cả đoạn hẹp dần lẫn rộng ra
            slope_ok = False
        for wi, dwi in zip(w, dw):
            if dwi >= 0 or abs(dwi) * ak >= bk:
                continue
            phi = wi - D[k] + dwi * V / alpha
            lo, hi = max(lam_min, phi / bk), min(1.0, (wi - D[k]) / bk)
            if hi < lo:
                continue
            Fk = lambda lam: (min(beta_max * lam, alpha_s * (lam - lam_min)) * (bk - abs(dwi) * ak)
                              - alpha * (lam * bk - phi))
            worst = min(worst, Fk(lo), Fk(hi))
    B3 = bool(slope_ok and worst >= -1e-9)
    return {"B2": B2, "m_min": float(m.min()), "B3": B3, "F_min": float(worst) if np.isfinite(worst) else np.nan,
            "slope_ok": slope_ok, "exempt": exempt}


def main():
    rng = np.random.default_rng(0)
    lines = ["# Kiểm bằng số cho lem:target_dynamics và thm:feasibility\n"]
    for case in ("case1", "case2"):
        cfg = load_case(ROOT / "config" / f"{case}.yaml")
        F = Formation(cfg)
        e = check_lemma(F, rng)
        lines.append(f"## {case}\n\n[L] sai số lớn nhất (sai phân h = 1e-6) giữa đạo hàm số và công thức của bổ đề: {e:.2e} "
                     f"→ {'ĐẠT' if e < 1e-4 else 'TRƯỢT'}\n")
        lines.append("| kịch bản | [i] QP vô nghiệm | [i] (0,0) khả thi khi h ≥ 0 | [i] h_min đích | [i] s trong [s_min, s_max] | "
                     "[ii] κ* ≥ cận (mọi bước có (β,1) khả thi) | κ min / cận toàn cục | κ = 1 khả thi (% bước) | B2 | B3 |")
        lines.append("|" + "---|" * 10)
        scen = []
        for L in (15.0, 25.0, 40.0, 60.0):
            ch, _ = make_channel(cfg, L_taper=L, extra_W0=14.0)
            scen.append((f"S1, vát {L:.0f} m", [ch], ch))
        obs, _ = make_s2(cfg, agent=2)
        scen.append(("S2 (vật cản, leader 2)", obs, None))
        for name, items, ch in scen:
            r = simulate(cfg, items)
            cond = channel_conditions(cfg, ch) if ch is not None else None
            b2 = "—" if cond is None else (f"{'✅' if cond['B2'] else '❌'} (m_min {cond['m_min']:.2f})")
            b3 = "—" if cond is None else (f"{'✅' if cond['B3'] else '❌'} (F_min {cond['F_min']:.2f}; "
                                           f"miễn B3: tàu {cond['exempt']})")
            lines.append(f"| {name} | {r['n_fail']} | {'✅' if r['zero_ok'] else '❌'} | {r['h_min']:.3f} | "
                         f"{'✅' if r['s_ok'] else '❌'} | {'✅' if r['kappa_bound_ok'] else '❌'} | "
                         f"{r['kappa_min']:.2f} / {r['global_kappa_bound']:.2f} | "
                         f"{100 * r['k1_feasible'] / r['steps']:.1f} | {b2} | {b3} |")
            if cond is not None and cond["B2"] and cond["B3"] and r["k1_feasible"] < r["steps"]:
                lines.append(f"\n**PHẢN BÁC [iii]**: {name} thỏa B2, B3 nhưng có bước κ = 1 không khả thi.\n")
        lines.append("")
    txt = "\n".join(lines)
    out = ROOT / "results" / "check_thm_feasibility.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
