"""Prototype Mốc 9, lượt 3: S2 (vật cản đúng trên đường đi của một tàu) và thoát deadlock bằng co.

QP của leader, 2 biến x = (β, κ), với κ ∈ [0, 1] là hệ số giảm tốc tiến:
    p*_k_dot = κ v_c + β (p*_k - c)        (mọi tàu đích; ċ = κ v_c)
    min (β - β_nom)^2 + w_κ (κ - 1)^2
    s.t. g.(κ v_c + β r_k) >= -α h       (mọi đích k, mọi vật cản hoặc bờ; first_order của environment)
         β s >= -α_s (s - s_min),  β s <= α_s (s_max - s),  |β| <= β_max,  0 <= κ <= 1
(β, κ) = (0, 0) luôn khả thi khi các h >= 0 và s ∈ [s_min, s_max] (đội đứng yên). Như vậy QP này
không bao giờ vô nghiệm; deadlock lộ ra dưới dạng κ -> 0 (đội dừng trước vật cản).

Thoát deadlock (đề xuất của ta): nếu κ < κ_th liên tục T_dl giây thì kích hoạt "co chủ động" trong
tối đa T_esc giây (β_nom = -β_esc); dừng co sớm khi κ > κ_ok (đội tiến lại được); hai lần kích
hoạt cách nhau ít nhất T_dwell giây (không Zeno).

Baseline "percbf": kích thước cố định; mỗi leader lọc vận tốc riêng (min ||v - v_c||^2, CBF bậc 1
với vật cản), follower lọc HOCBF như cũ. Đây là kiểu lớp lọc CBF từng tàu (Jiang24b, Wang17 mà
không có nhiễu loạn thoát kẹt), chạy với tham số mặc định, không tinh chỉnh.

Kịch bản S2 (chọn để làm rõ deadlock đối xứng): mặt nước rộng, một vật cản tròn đặt ĐÚNG trên
đường đi của đích follower 3 (tàu ở mép đội hình, lệch ngang +6.36 m so với trục).
Chạy:  .venv/bin/python scripts/proto_moc9_s2.py  ->  results/proto_moc9/
"""
import sys
from pathlib import Path

import numpy as np
import quadprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import load_case                                            # noqa: E402
from src.graph.bearing import bearing                                       # noqa: E402
from src.high_level.followers import compute_nominal_accel, saturate_accel  # noqa: E402
from src.high_level.leaders import formation_scale, target_formation       # noqa: E402
from src.safety.base import Environment                                     # noqa: E402
from src.safety.environment import CircleObstacle                           # noqa: E402
from src.safety.qp_filter import CBFFilter                                  # noqa: E402
from src.sim.runner import Formation                                        # noqa: E402

OUT = ROOT / "results" / "proto_moc9"


def leader_qp(p_star, c, v_c, s, items, D, s_min, s_max, beta_nom, alpha=1.0, alpha_s=1.0,
              beta_max=0.6, w_k=10.0):
    C, b = [], []
    for k, pk in enumerate(p_star):
        r = pk - c
        for it in items:
            for h, g in it.first_order(pk, D[k]):
                C.append([g @ r, g @ v_c]), b.append(-alpha * h)
    C += [[s, 0.0], [-s, 0.0], [1, 0], [-1, 0], [0, 1], [0, -1]]
    b += [-alpha_s * (s - s_min), -alpha_s * (s_max - s), -beta_max, -beta_max, 0.0, -1.0]
    G = np.diag([1.0, w_k])
    a = np.array([beta_nom, w_k])
    try:
        x = quadprog.solve_qp(G, a, np.array(C).T, np.array(b))[0]
        return float(x[0]), float(x[1]), True
    except ValueError:                       # chỉ xảy ra nếu đã ở ngoài tập an toàn
        return 0.0, 0.0, False


def leader_velocity_cbf(p, v_nom, items, D, alpha=1.0):
    """Baseline: min ||v - v_nom||^2 s.t. g.v >= -α h (từng leader, độc lập)."""
    C, b = [], []
    for it in items:
        for h, g in it.first_order(p, D):
            C.append(g), b.append(-alpha * h)
    if not C:
        return v_nom
    try:
        return quadprog.solve_qp(np.eye(2), v_nom, np.array(C).T, np.array(b))[0]
    except ValueError:
        return np.zeros(2)


def run(cfg, mode, obstacles, eps_f=0.9, d_safe=1.0, t_end=60.0, dt=0.01, s_min_frac=0.35,
        s_max_frac=1.0, kappa_th=0.2, T_dl=1.0, T_esc=4.0, T_dwell=3.0, beta_esc=0.15, k_s=0.3,
        kappa_ok=0.9):
    F = Formation(cfg)
    nl, fol = F.nl, F.followers
    v_c = np.asarray(F.v_c, float)
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    pf = {i: np.array(eta0[i][:2], float) for i in fol}
    vf = {i: np.zeros(2) for i in fol}
    s_nom = formation_scale(target_formation(p_l, F.B_fl, F.B_ff))
    s_min, s_max = s_min_frac * s_nom, s_max_frac * s_nom
    D = [d_safe] * nl + [d_safe + eps_f] * len(fol)
    filt = CBFFilter(cfg["safety"]["d_min"], eps=eps_f, a1=cfg["safety"]["alpha1"],
                     a2=cfg["safety"]["alpha2"], a_max=F.a_max, d_safe=d_safe)
    env = Environment(obstacles=obstacles)
    u = v_c / np.linalg.norm(v_c)
    c0 = F.C @ p_l.ravel()
    low_since, esc_until, last_event, events = None, -np.inf, -np.inf, []
    log = {k: [] for k in ("t", "p", "beta", "kappa", "s", "clr", "dpair", "e_bear", "xi_c", "esc")}
    for k in range(int(round(t_end / dt)) + 1):
        t = k * dt
        p_star = target_formation(p_l, F.B_fl, F.B_ff)
        c = F.C @ p_l.ravel()
        s = formation_scale(p_star)
        escaping = t < esc_until
        if mode == "percbf":
            beta, kappa = 0.0, 1.0
            v_l = np.array([leader_velocity_cbf(p_l[a], v_c, obstacles, D[a]) for a in range(nl)])
        else:
            beta_nom = -beta_esc if escaping else float(np.clip(k_s * (s_nom - s) / s_nom, -0.6, 0.6))
            beta, kappa, _ = leader_qp(p_star, c, v_c, s, obstacles, D, s_min, s_max, beta_nom)
            v_l = kappa * v_c[None, :] + beta * (p_l - c)
            if mode == "qp_esc" and escaping and kappa > kappa_ok:  # đã tiến lại được: dừng co
                esc_until = t
            if mode == "qp_esc":                                   # phát hiện theo sự kiện
                if kappa < kappa_th and not escaping:
                    low_since = t if low_since is None else low_since
                    if t - low_since >= T_dl and t - last_event >= T_dwell:
                        esc_until, last_event, low_since = t + T_esc, t, None
                        events.append(t)
                else:
                    low_since = None
        p = {i: p_l[a] for a, i in enumerate(F.leaders)} | pf
        pd = {i: v_l[a] for a, i in enumerate(F.leaders)} | vf
        Pi_nom = {i: saturate_accel(compute_nominal_accel(i, p, pd, F.nb, F.k_p, F.k_v), F.a_max)
                  for i in fol}
        c_dot = F.C @ v_l.ravel()
        others = {i: (p_l[a], v_l[a], beta * (v_l[a] - c_dot)) for a, i in enumerate(F.leaders)}
        Pi, _ = filt.filter(Pi_nom, {i: (pf[i], vf[i]) for i in fol}, env, t, others=others)
        if k % 10 == 0:
            P = np.array([p[i] for i in range(1, F.n + 1)])
            e = [np.linalg.norm(bearing(P[i - 1], P[j - 1]) - g) for (i, j), g in F.bearings.items()]
            log["t"].append(t), log["p"].append(P), log["beta"].append(beta)
            log["kappa"].append(kappa), log["s"].append(s)
            log["clr"].append([min(o.clearance(q) for o in obstacles) for q in P])
            log["dpair"].append(min(np.linalg.norm(P[a] - P[b])
                                    for a in range(F.n) for b in range(a + 1, F.n)))
            log["e_bear"].append(np.sqrt(np.mean(np.square(e))))
            log["xi_c"].append((P.mean(axis=0) - c0) @ u), log["esc"].append(escaping)
        p_l = p_l + dt * v_l
        for i in fol:
            vf[i] = vf[i] + dt * Pi[i]
            pf[i] = pf[i] + dt * vf[i]
    out = {k: np.array(v) for k, v in log.items()}
    out.update(s_nom=s_nom, events=events, stats=dict(filt.stats))
    return out


def make_s2(cfg, xi_o=70.0, R=2.0, agent=3):
    """Vật cản đặt đúng trên đường đi của đích của tàu `agent` (theo hướng v_c)."""
    F = Formation(cfg)
    eta0 = cfg["initial"]["eta"]
    p_l = np.array([eta0[i][:2] for i in F.leaders], float)
    p_star = target_formation(p_l, F.B_fl, F.B_ff)
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    o = p_star[agent - 1] + xi_o * u
    return [CircleObstacle(o, R)], o


def _lead_angle(r):
    d = r["p"][:, 1] - r["p"][:, 0]
    a = np.arctan2(d[:, 1], d[:, 0])
    return np.angle(np.exp(1j * (a - a[0])))


def summarize(name, r, xi_pass):
    passed = r["t"][r["xi_c"] > xi_pass]
    t_pass = f"{passed[0]:.1f} s" if len(passed) else "KHÔNG qua (kẹt)"
    eb = r["e_bear"][r["t"] > 10]
    return "\n".join([
        f"## {name}",
        f"- clearance nhỏ nhất tới vật cản: leader {r['clr'][:, :2].min():.2f} m, "
        f"follower {r['clr'][:, 2:].min():.2f} m",
        f"- khoảng cách cặp nhỏ nhất: {r['dpair'].min():.2f} m (d_min = 2)",
        f"- tâm đội hình qua vật cản + 20 m lúc: {t_pass}; quãng tiến cuối {r['xi_c'][-1]:.1f} m",
        f"- κ nhỏ nhất {r['kappa'].min():.2f}; s nhỏ nhất {r['s'].min():.2f} (s_nom {r['s_nom']:.2f}); "
        f"sự kiện deadlock: {[round(x, 1) for x in r['events']]}",
        f"- RMSE bearing (t > 10 s): {np.sqrt(np.mean(eb ** 2)):.4f}; max {eb.max():.3f}",
        f"- méo hình do leader (góc của p2 - p1 so với danh định): max {np.degrees(np.abs(_lead_angle(r)).max()):.1f}°",
        f"- QP follower: {r['stats']}"])


def plot(res, obstacles, o, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    for name, r in res.items():
        P = r["p"]
        for q in range(P.shape[1]):
            ax[0, 0].plot(P[:, q, 0], P[:, q, 1], lw=0.9, color={"percbf": "C0", "qp_noesc": "C1",
                          "qp_esc": "C2"}[name], label=name if q == 0 else None)
        ax[0, 1].plot(r["t"], r["xi_c"], label=name)
        ax[1, 0].plot(r["t"], r["s"], label=name)
        ax[1, 1].plot(r["t"], r["kappa"], label=name)
    for ob in obstacles:
        ax[0, 0].add_patch(plt.Circle(ob.o, ob.R, color="k", alpha=0.4))
    ax[0, 0].set_aspect("equal"), ax[0, 0].legend(fontsize=8), ax[0, 0].set_title("quỹ đạo")
    ax[0, 0].set_xlim(o[0] - 60, o[0] + 60), ax[0, 0].set_ylim(o[1] - 60, o[1] + 60)
    ax[0, 1].set_title("quãng tiến của tâm theo v_c (m)"), ax[0, 1].legend()
    ax[1, 0].set_title("kích thước s(t)"), ax[1, 0].legend()
    ax[1, 1].set_title("κ (hệ số tốc độ tiến)"), ax[1, 1].legend()
    fig.tight_layout()
    fig.savefig(path, dpi=120)


def main():
    cfg = load_case(ROOT / "config" / "case1.yaml")
    OUT.mkdir(parents=True, exist_ok=True)
    xi_pass = 70.0 + 20.0 + 6.36
    txt = []
    for tag, agent in (("S2", 2), ("S2b", 3)):
        obstacles, o = make_s2(cfg, agent=agent)
        res = {m: run(cfg, m, obstacles) for m in ("percbf", "qp_noesc", "qp_esc")}
        kind = "leader" if agent <= 2 else "follower"
        txt.append(f"# {tag}: vật cản R = {obstacles[0].R} m đặt đúng trên đường đi của đích tàu {agent} ({kind})\n")
        txt += [summarize(m, r, xi_pass) for m, r in res.items()]
        plot(res, obstacles, o, OUT / f"proto_moc9_{tag}.png")
    (OUT / "summary_S2.md").write_text("\n\n".join(txt) + "\n")
    print("\n\n".join(txt))


if __name__ == "__main__":
    main()
