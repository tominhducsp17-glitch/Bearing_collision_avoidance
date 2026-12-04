"""Bước c (WORKFLOW_PAPER mục 2): kiểm bằng số Định lý R (docs/math_drafts/thm_rate_feasibility.md) và
mệnh đề bám chính xác (docs/math_drafts/prop_exact_tracking.md). Tự sinh lại dữ liệu.

Lượt chạy: leader SafeScalingBrake với bộ BV2 (β_max 0.3, β̇ 0.18, κ̇ = α = 0.3); follower bám chính
xác (follower_law="vs", tương đương luật (10) Zhao–Zelazo giải tập trung), bộ lọc follower KHÔNG có hàng
bờ/vật cản; tầng thấp M1 (ε = 0.144). Kịch bản: Case 1 S1, S2, S2b; Case 2 S1, S2.

Kiểm:
 [R-ii]  |Δβ| ≤ δβ̇_max, |Δκ| ≤ δκ̇_max ở MỌI bước (không bao giờ bỏ giới hạn).
 [R-iii] mọi đích: clearance − D_k ≥ 0 ở mọi bước, tại t_n và tại điểm giữa bước (quỹ đạo trong bước là
         đoạn thẳng); s ∈ [s_min, s_max].
 [R-iv]  gia tốc rời rạc của đích ‖Δṗ*_k‖/δ ≤ ā = κ̇‖v_c‖ + (β̇ + β_max²)(s_max/s_nom) max‖r̄_k‖, và
         đẳng thức Δṗ*_k = Δκ v_c + (Δβ + δβ_nβ_{n+1}) r_k(t_n) (sai số máy).
 [P-C1]  ā ≤ a_max − m (m = 0.5).
 [P-i]   ‖Π_nom‖ ≤ a_max (không bão hòa) với t ≥ T0; ‖e‖ (t ≥ 20 s, sau quá độ) ≤ c₁āδ + phần dư.
 [P-ii,iii] tàu thật: clearance ≥ d_safe, giữa tàu ≥ d_min với t ≥ T0.
Chạy: .venv/bin/python scripts/check_thm_rate.py   (~2 phút, 5 lượt song song)
Kết quả: results/check_thm_rate.md
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from src.baselines.m1_model_based import M1Controller                    # noqa: E402
from src.config import load_case                                         # noqa: E402
from src.high_level.safe_scaling import SafeScalingBrake                 # noqa: E402
from src.safety.base import Environment                                  # noqa: E402
from src.safety.qp_filter import CBFFilter                               # noqa: E402
from src.sim.runner import Formation, run_closed_loop                    # noqa: E402
import run_week_bvs as W                                                 # noqa: E402

BV2 = dict(beta_max=0.3, rate_beta=0.18, rate_kappa=0.3, alpha=0.3)
M_MARGIN, T0, D_SAFE = 0.5, 8.0, 1.0
C1 = {"case1": 0.086, "case2": 0.047}          # ‖L⁻¹[s/(s²+k_v s+k_p)]‖_L1, docs/math_drafts/prop_exact_tracking.md


class Probe(SafeScalingBrake):
    """Ghi thêm ở MỌI bước: (β, κ), clearance − D của mọi đích tại t_n và tại điểm giữa bước, ṗ* và r."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.rec = {"t": [], "x": [], "clr": [], "clr_mid": [], "vstar": [], "r": [], "s": []}

    def __call__(self, p_l, t):
        v_l, a_l = super().__call__(p_l, t)
        p_star, c, s = self._geom(p_l)
        beta, kappa = self._x_prev
        vstar = kappa * self.v_c[None, :] + beta * (p_star - c)
        dt = 1e-3
        mid = p_star + 0.5 * dt * vstar
        f = lambda P: [min(it.clearance(q) - self.D[k] for it in self.items) for k, q in enumerate(P)]
        for key, val in (("t", t), ("x", (beta, kappa)), ("clr", f(p_star)), ("clr_mid", f(mid)),
                         ("vstar", vstar), ("r", p_star - c), ("s", s)):
            self.rec[key].append(val)
        return v_l, a_l


def one(job):
    case, scen = job
    cfg = load_case(ROOT / "config" / f"{case}.yaml")
    cfg["sim"]["t_end"] = 40.0
    F = Formation(cfg)
    sc = cfg["safety"]
    eps = W.eps_cal(case, scen, "M1")
    env, item = W.scenario(cfg, scen)
    D = [D_SAFE] * F.nl + [D_SAFE + getattr(item, "lip", 1.0) * eps] * len(F.followers)
    law = Probe(F, env.banks + env.obstacles, D, **BV2)
    filt = CBFFilter(sc["d_min"], eps, sc["alpha1"], sc["alpha2"], cfg["high_level"]["a_max"], d_safe=D_SAFE)
    L = run_closed_loop(cfg, M1Controller(), safety_filter=filt, env=Environment(), leader_law=law,
                        log_every=10, high_level_uses="virtual", follower_law="vs")
    dt, a_max = cfg["sim"]["dt"], cfg["high_level"]["a_max"]
    R = {k: np.array(v) for k, v in law.rec.items()}
    x = R["x"]
    dbeta, dkap = np.abs(np.diff(x[:, 0])), np.abs(np.diff(x[:, 1]))
    rb, rk = BV2["rate_beta"] * dt, BV2["rate_kappa"] * dt
    # [R-iv]
    vs, r = R["vstar"], R["r"]
    dv = np.diff(vs, axis=0)
    pred = (np.diff(x[:, 1])[:, None, None] * law.v_c[None, None, :]
            + (np.diff(x[:, 0]) + dt * x[:-1, 0] * x[1:, 0])[:, None, None] * r[:-1])
    acc = np.linalg.norm(dv, axis=-1).max(axis=1) / dt
    rbar = np.linalg.norm(r[0], axis=1).max()                               # s(0) = s_nom
    abar = BV2["rate_kappa"] * np.linalg.norm(law.v_c) + (BV2["rate_beta"] + BV2["beta_max"] ** 2) * 1.0 * rbar
    # [P]
    t, P = L["t"], L["p"]
    fol = np.asarray(F.followers) - 1
    e = np.linalg.norm(L["p_d"] - L["p_star"][:, fol], axis=-1).max(axis=1)
    Pin = np.linalg.norm(L["Pi_nom"], axis=-1).max(axis=1)
    clr = np.array([[item.clearance(q) for q in Pk] for Pk in P])
    iu = np.triu_indices(F.n, 1)
    dpair = np.linalg.norm(P[:, iu[0]] - P[:, iu[1]], axis=-1).min(axis=1)
    late, tail = t >= T0, t >= 20.0
    s_nom = law.s_nom
    return f"{case}_{scen}", {
        "R-ii max|Δβ|/(δβ̇)": float(dbeta.max() / rb), "R-ii max|Δκ|/(δκ̇)": float(dkap.max() / rk),
        "R-ii ok": bool(dbeta.max() <= rb * (1 + 1e-9) and dkap.max() <= rk * (1 + 1e-9)),
        "R-ii bỏ giới hạn": int(law.n_rate_dropped),
        "R-iii min clearance−D (t_n)": float(R["clr"].min()), "R-iii min clearance−D (giữa bước)": float(R["clr_mid"].min()),
        "R-iii s/s_nom min, max": (float(R["s"].min() / s_nom), float(R["s"].max() / s_nom)),
        "R-iii ok": bool(R["clr"].min() >= -1e-9 and R["clr_mid"].min() >= -1e-9
                         and R["s"].min() >= 0.35 * s_nom * (1 - 1e-9) and R["s"].max() <= s_nom * (1 + 1e-9)),
        "R-iv max đồng nhất thức (m/s)": float(np.abs(dv - pred).max()),
        "R-iv acc max": float(acc.max()), "R-iv ā": float(abar), "R-iv ok": bool(acc.max() <= abar * (1 + 1e-9)),
        "P-C1 ā ≤ a_max − m": bool(abar <= a_max - M_MARGIN),
        "P-i max‖Π_nom‖ (t≥T0)": float(Pin[late].max()), "P-i không bão hòa": bool(Pin[late].max() < a_max),
        "P-i ‖e‖ max (t≥20)": float(e[tail].max()), "P-i c₁āδ": float(C1[case] * abar * dt),
        "P-ii clearance thật min (t≥T0)": float(clr[late].min()), "P-iii giữa tàu min (t≥T0)": float(dpair[late].min()),
        "P-ii,iii ok": bool(clr[late].min() >= D_SAFE and dpair[late].min() >= sc["d_min"]),
        "đề xuất bị chiếu (bước)": int(law.n_blend)}


if __name__ == "__main__":
    jobs = [("case1", "S1"), ("case1", "S2"), ("case1", "S2b"), ("case2", "S1"), ("case2", "S2")]
    with ProcessPoolExecutor(max_workers=5) as ex:
        M = dict(ex.map(one, jobs))
    out = ROOT / "results" / "check_thm_rate.md"
    keys = list(next(iter(M.values())).keys())
    lines = ["# Kiểm bằng số Định lý R và mệnh đề bám chính xác (bước c)", "",
             "BV2, follower bám chính xác, KHÔNG có hàng bờ/vật cản ở follower, M1. Sinh bởi scripts/check_thm_rate.py.", "",
             "| kiểm | " + " | ".join(M) + " |", "|---|" + "---|" * len(M)]
    for k in keys:
        cells = []
        for v in (M[j][k] for j in M):
            cells.append(("đạt" if v else "**TRƯỢT**") if isinstance(v, bool) else
                         (f"{v[0]:.3f}, {v[1]:.3f}" if isinstance(v, tuple) else
                          (f"{v:.3e}" if isinstance(v, float) and abs(v) < 1e-2 else (f"{v:.4f}" if isinstance(v, float) else str(v)))))
        lines.append(f"| {k} | " + " | ".join(cells) + " |")
    out.write_text("\n".join(lines) + "\n")
    (ROOT / "results" / "check_thm_rate.json").write_text(json.dumps(M, indent=1, default=str))
    print(out.read_text())
