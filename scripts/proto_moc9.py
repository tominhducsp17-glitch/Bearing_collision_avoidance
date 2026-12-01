"""Prototype rẻ cho Mốc 9 (lượt 1): co giãn do an toàn quyết định, bám hoàn hảo.

Câu hỏi cần trả lời trước khi code đầy đủ: nếu β của leader là biến quyết định của một QP
chịu ràng buộc HOCBF bậc 1 với bờ kênh cho TOÀN BỘ đội hình đích, đội có qua chỗ thắt mà
không chạm bờ, không vô nghiệm, và đội hình co rồi giãn lại không?

Giả thiết của prototype (ghi rõ, sẽ bỏ dần ở các lượt sau):
- Bám hoàn hảo: tàu thật = tàu ảo, follower là tích phân kép p_ddot = Pi (đúng như tầng cao).
- Kênh thẳng theo hướng v_c, tâm là quỹ đạo c(t) = c0 + v_c t của tâm đội hình (thỏa B1).
- Follower chỉ có CBF tàu–tàu (CBFFilter của Mốc 7), CHƯA có CBF bờ: khoảng cách follower–bờ
  chỉ được đo, để thấy cỡ của chỗ chưa chắc U5 (tàu ảo lệch khỏi đích trong quá độ bearing).
- Gia tốc leader đưa vào CBFFilter bỏ qua số hạng beta_dot (p - c).

So sánh ba cách chọn β: (a) β = 0 (giữ kích thước), (b) lịch (63) của Paper A, (c) QP.
Chạy:  .venv/bin/python scripts/proto_moc9.py   ->  results/proto_moc9/
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import load_case                                           # noqa: E402
from src.graph.bearing import bearing                                      # noqa: E402
from src.high_level.followers import compute_nominal_accel, saturate_accel  # noqa: E402
from src.high_level.leaders import formation_scale, target_formation       # noqa: E402
from src.safety.base import Environment                                    # noqa: E402
from src.safety.environment import StraightChannel                         # noqa: E402
from src.safety.qp_filter import CBFFilter                                 # noqa: E402
from src.sim.runner import Formation                                       # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "proto_moc9"


# ------------------------------------------------------------------------ QP chọn β (vô hướng)
def beta_qp(p_star, c, v_c, s, ch, D, s_nom, s_min, alpha_w=1.0, alpha_s=1.0, beta_max=0.3,
            k_s=0.3):
    """min (β - β_nom)^2  s.t.  a_k β >= b_k (bờ, mọi điểm đích k, hai bờ), cận kích thước, |β|<=β_max.
    Ràng buộc bờ: h = w(xi(p*)) - σ eta(p*) - D_k,  p*_dot = v_c + β (p* - c),
    h_dot = (w'(xi) u - σ n) . p*_dot  >= -alpha_w h  ->  (g.r) β >= -alpha_w h - g.v_c.
    Trả về (β, khả thi?, h_min của đội hình đích)."""
    lo, hi = -beta_max, beta_max
    lo = max(lo, -alpha_s * (s - s_min) / s)                         # s_dot = β s >= -α_s (s - s_min)
    hi = min(hi, alpha_s * (s_nom - s) / s + 1e-12)                  # không giãn quá s_nom
    h_min = np.inf
    for k, pk in enumerate(p_star):
        xi, eta = ch.coords(pk)
        w, dw, _ = ch.w(xi)
        r = pk - c
        for sg in (+1.0, -1.0):
            h = w - sg * eta - D[k]
            h_min = min(h_min, h)
            g = dw * ch.u - sg * ch.n
            a, b = g @ r, -alpha_w * h - g @ v_c
            if abs(a) < 1e-12:
                if b > 1e-9:
                    lo = np.inf                                      # không β nào cứu được
                continue
            if a > 0:
                lo = max(lo, b / a)
            else:
                hi = min(hi, b / a)
    beta_nom = np.clip(k_s * (s_nom - s) / s_nom, -beta_max, beta_max)
    if lo <= hi:
        return float(np.clip(beta_nom, lo, hi)), True, h_min
    return float(np.clip(lo, -beta_max, beta_max)), False, h_min     # vô nghiệm: ưu tiên co


# ------------------------------------------------------------------------------- mô phỏng
def run(cfg, mode, ch, eps_f=0.9, d_safe=1.0, s_min_frac=0.35, t_end=40.0, dt=0.01, beta_max=0.3,
        bank_cbf=False):
    F = Formation(cfg)
    nl, fol = F.nl, F.followers
    v_c = np.asarray(F.v_c, float)
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    pf = {i: np.array(eta0[i][:2], float) for i in fol}
    vf = {i: np.zeros(2) for i in fol}
    s_nom = formation_scale(target_formation(p_l, F.B_fl, F.B_ff))
    s_min = s_min_frac * s_nom
    D = [d_safe] * nl + [d_safe + eps_f] * len(fol)
    filt = CBFFilter(cfg["safety"]["d_min"], eps=eps_f, a1=cfg["safety"]["alpha1"],
                     a2=cfg["safety"]["alpha2"], a_max=F.a_max, d_safe=d_safe)
    env = Environment(banks=[ch]) if bank_cbf else None
    log = {k: [] for k in ("t", "p", "p_star", "beta", "s", "feas", "h_target", "clr", "dpair",
                           "e_bear")}
    for k in range(int(round(t_end / dt)) + 1):
        t = k * dt
        p_star = target_formation(p_l, F.B_fl, F.B_ff)
        c = F.C @ p_l.ravel()
        s = formation_scale(p_star)
        feas, h_t = True, np.nan
        if mode == "qp":
            beta, feas, h_t = beta_qp(p_star, c, v_c, s, ch, D, s_nom, s_min, beta_max=beta_max)
        elif mode == "paperA":
            beta = F.schedule.beta_s(t)
        else:
            beta = 0.0
        v_l = v_c[None, :] + beta * (p_l - c)
        p = {i: p_l[a] for a, i in enumerate(F.leaders)} | pf
        pd = {i: v_l[a] for a, i in enumerate(F.leaders)} | vf
        Pi_nom = {i: saturate_accel(compute_nominal_accel(i, p, pd, F.nb, F.k_p, F.k_v), F.a_max)
                  for i in fol}
        others = {i: (p_l[a], v_l[a], beta * (v_l[a] - v_c)) for a, i in enumerate(F.leaders)}
        Pi, _ = filt.filter(Pi_nom, {i: (pf[i], vf[i]) for i in fol}, env, t, others=others)

        if k % 10 == 0:
            P = np.array([p[i] for i in range(1, F.n + 1)])
            dpair = min(np.linalg.norm(P[a] - P[b]) for a in range(F.n) for b in range(a + 1, F.n))
            e = [np.linalg.norm(bearing(P[i - 1], P[j - 1]) - g) for (i, j), g in F.bearings.items()]
            log["t"].append(t), log["p"].append(P), log["p_star"].append(p_star)
            log["beta"].append(beta), log["s"].append(s), log["feas"].append(feas)
            log["h_target"].append(h_t), log["clr"].append([ch.clearance(q) for q in P])
            log["dpair"].append(dpair), log["e_bear"].append(np.sqrt(np.mean(np.square(e))))
        # tích phân Euler bán ẩn (Pi, β giữ hằng trong bước)
        p_l = p_l + dt * v_l
        for i in fol:
            vf[i] = vf[i] + dt * Pi[i]
            pf[i] = pf[i] + dt * vf[i]
    out = {k: np.array(v) for k, v in log.items()}
    out.update(s_nom=s_nom, s_min=s_min, stats=filt.stats)
    return out


def make_channel(cfg, L_taper=25.0, extra_W0=8.0):
    """Kênh trên trục của c(t); chỗ thắt vừa đội hình ở khoảng 0.5 s_nom (rộng hơn s_min)."""
    F = Formation(cfg)
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    p_star = target_formation(p_l, F.B_fl, F.B_ff)
    c0 = F.C @ p_l.ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    n = np.array([-u[1], u[0]])
    half_lat = np.max(np.abs((p_star - c0) @ n))                     # nửa bề ngang danh định
    W0 = half_lat + 1.0 + 0.9 + extra_W0
    Wn = 0.5 * half_lat + 1.0 + 0.9 + 0.3
    return StraightChannel(c0, u, W0, Wn, xi_in=50.0, L_taper=L_taper, L_narrow=30.0), half_lat


def summarize(name, r, ch):
    clr = r["clr"]
    nl = 2
    lines = [f"## {name}",
             f"- clearance nhỏ nhất tới bờ: leader {clr[:, :nl].min():.2f} m, follower {clr[:, nl:].min():.2f} m",
             f"- khoảng cách cặp nhỏ nhất: {r['dpair'].min():.2f} m (d_min = 2)",
             f"- kích thước: s_nom {r['s_nom']:.2f}, s nhỏ nhất {r['s'].min():.2f}, s cuối {r['s'][-1]:.2f}",
             f"- bước QP leader vô nghiệm: {int((~r['feas']).sum())} / {len(r['feas'])}",
             f"- RMSE bearing (t > 10 s): {np.sqrt(np.mean(r['e_bear'][r['t'] > 10] ** 2)):.4f}",
             f"- QP follower: {r['stats']}"]
    return "\n".join(lines)


def plot(results, ch, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    xi = np.linspace(-30, 260, 600)
    wl, wr = ch.walls(xi)
    for name, r in results.items():
        a = ax[0, 0]
        a.plot(*wl.T, "k-", lw=1), a.plot(*wr.T, "k-", lw=1)
        P = r["p"]
        for q in range(P.shape[1]):
            a.plot(P[:, q, 0], P[:, q, 1], lw=0.8, label=f"{name}" if q == 0 else None)
        ax[0, 1].plot(r["t"], r["s"], label=name)
        ax[1, 0].plot(r["t"], r["clr"].min(axis=1), label=name)
        ax[1, 1].plot(r["t"], r["beta"], label=name)
    ax[0, 0].set_aspect("equal"), ax[0, 0].set_title("quỹ đạo (mọi tàu)"), ax[0, 0].legend(fontsize=7)
    ax[0, 1].set_title("kích thước s(t)"), ax[0, 1].legend()
    ax[1, 0].axhline(0, color="r", lw=0.8), ax[1, 0].set_title("clearance nhỏ nhất tới bờ (m)")
    ax[1, 0].legend()
    ax[1, 1].set_title("β(t)"), ax[1, 1].legend()
    for a in ax.ravel()[1:]:
        a.set_xlabel("t (s)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)


def main():
    cfg = load_case(Path(__file__).resolve().parents[1] / "config" / "case1.yaml")
    OUT.mkdir(parents=True, exist_ok=True)
    txt = ["# Prototype Mốc 9, Case 1, bám hoàn hảo\n"]
    # S1: kênh thắt, đầu kênh rộng (lượt 1) + lượt 2 (CBF bờ cho follower)
    ch, half_lat = make_channel(cfg, L_taper=40.0, extra_W0=14.0)
    cases = {"fixed": dict(mode="fixed"), "paperA": dict(mode="paperA"),
             "fixed+bankCBF": dict(mode="fixed", bank_cbf=True),
             "qp": dict(mode="qp"), "qp+bankCBF": dict(mode="qp", bank_cbf=True)}
    res = {k: run(cfg, ch=ch, beta_max=0.6, **v) for k, v in cases.items()}
    txt.append(f"## S1: W0 = {ch.W0:.2f}, Wn = {ch.Wn:.2f}, nửa bề ngang đội hình {half_lat:.2f} m, "
               f"thắt ở xi ∈ [{ch.a:.0f}, {ch.d:.0f}] m\n")
    txt += [summarize(m, r, ch) for m, r in res.items()]
    plot({k: res[k] for k in ("fixed", "fixed+bankCBF", "qp+bankCBF")}, ch, OUT / "proto_moc9_S1.png")
    # S1-hẹp-đầu: đầu kênh sát; follower lệch đích lúc đầu ăn vào biên D nếu không có CBF bờ (U5).
    # Lúc t = 0 mọi tàu ở trong tập an toàn (A2): clearance ban đầu của follower 3 là 2.71 > D = 1.9.
    ch2, _ = make_channel(cfg, L_taper=40.0, extra_W0=10.0)
    res2 = {k: run(cfg, ch=ch2, beta_max=0.6, **v) for k, v in
            {"qp": dict(mode="qp"), "qp+bankCBF": dict(mode="qp", bank_cbf=True)}.items()}
    txt.append(f"## S1-hẹp-đầu: W0 = {ch2.W0:.2f}\n")
    txt += [summarize(m, r, ch2) for m, r in res2.items()]
    plot(res2, ch2, OUT / "proto_moc9_S1_tight.png")
    (OUT / "summary.md").write_text("\n\n".join(txt) + "\n")
    print("\n\n".join(txt))


if __name__ == "__main__":
    main()
