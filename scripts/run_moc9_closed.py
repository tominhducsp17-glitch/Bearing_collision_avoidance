"""Prototype Mốc 9, lượt 4: co giãn do an toàn quyết định với TÀU THẬT (tầng thấp M1 và IRL).

Kịch bản (chọn để làm rõ ưu điểm của Đ1, docs/findings.md lượt 1–3):
  S1  kênh thắt (đội hình danh định không lọt):  so "fixed" (β = 0, follower có CBF bờ) với "ours".
  S2  vật cản chặn đường leader 2:  so "percbf" (mỗi leader lọc vận tốc riêng) với "ours".
Mọi phương pháp: follower có CBF-QP (tàu–tàu, bờ hoặc vật cản), biên D = d + ε_i với ε giả định của
tầng thấp (config safety.eps). Tầng thấp: M1 và IRL seed đại diện (seed 6, Mốc 6).
Kiểm: (a) tàu thật cách nhau >= d_min, cách bờ/vật cản >= d_safe; (c) ε thật <= ε giả định.

Chạy:   .venv/bin/python scripts/run_moc9_closed.py          (khoảng 3–5 phút, 8 lượt song song)
        .venv/bin/python scripts/run_moc9_closed.py --plot   (chỉ vẽ lại từ results/moc9/*.npz)
        .venv/bin/python scripts/run_moc9_closed.py --calib  (hiệu chuẩn ε theo kịch bản, 44 lượt, ~4 phút;
                                                              sau đó chạy lại lệnh đầu để dùng ε_cal)
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from src.baselines.m1_model_based import M1Controller                    # noqa: E402
from src.config import load_case                                         # noqa: E402
from src.high_level.safe_scaling import FixedScale, PerLeaderCBF, SafeScalingQP  # noqa: E402
from src.low_level.augmented_state import BASIS                          # noqa: E402
from src.low_level.basis import LinearBasis                              # noqa: E402
from src.low_level.irl_controller import IRLController                   # noqa: E402
from src.metrics import bearing_error                                    # noqa: E402
from src.safety.base import Environment                                  # noqa: E402
from src.safety.qp_filter import CBFFilter                               # noqa: E402
from src.sim.runner import Formation, run_closed_loop                    # noqa: E402
from proto_moc9 import make_channel                                      # noqa: E402
from proto_moc9_s2 import make_s2                                        # noqa: E402

CASE = os.environ.get("MOC9_CASE", "case1")      # MOC9_CASE=case2 để chạy Case 2 (6 tàu)
OUT = ROOT / "results" / ("moc9" if CASE == "case1" else f"moc9_{CASE}")
W_DIR = ROOT / "results" / "moc5_irl"
SEED = {"case1": 6, "case2": 5}[CASE]          # seed IRL đại diện của Mốc 6
T0 = 8.0          # A3 đã hạ: ‖p - p_d‖ <= ε chỉ đòi cho t >= T0 (sau quá độ hội tụ ban đầu)
D_SAFE = 1.0
T_END = 40.0
RUNS = [("S1", "fixed"), ("S1", "ours"), ("S2", "percbf"), ("S2", "ours")]
CTRLS = ["M1", "IRL"]


CALIB = OUT / "calib.json"


def eps_from_calib(scen, ctrl, sc):
    """ε giả định: bản hiệu chuẩn theo kịch bản nếu có (results/moc9/calib.json), nếu không thì config."""
    if CALIB.exists():
        c = json.loads(CALIB.read_text())
        if scen in c.get("eps_cal", {}):
            return c["eps_cal"][scen][ctrl]
    return sc["eps"][ctrl]


def calibrate(margin=1.10):
    """Phương án 1 (Mốc 8, Đức chốt 27/11): ε_cal = (1 + 10 %) · sup ε thật trên mọi seed IRL (và M1),
    đo với phương pháp của ta ở ε của config; rồi chạy lại với ε_cal và kiểm (c) trên mọi seed."""
    cfg = load_case(ROOT / "config" / f"{CASE}.yaml")
    sc = cfg["safety"]
    scens = ("S1", "S2")
    jobs = [(sn, "ours", "IRL", sd, sc["eps"]["IRL"], False) for sn in scens for sd in range(10)]
    jobs += [(sn, "ours", "M1", SEED, sc["eps"]["M1"], False) for sn in scens]
    with ProcessPoolExecutor(min(len(jobs), 16)) as ex:
        stage_a = dict(ex.map(_one, jobs))
    eps_cal = {sn: {} for sn in scens}
    for sn in scens:
        for ctrl in ("M1", "IRL"):
            vals = [v["eps_settled"] for k, v in stage_a.items() if k.startswith(f"{sn}_ours_{ctrl}_") and "eps_settled" in v]
            eps_cal[sn][ctrl] = round(margin * max(vals), 3)
    jobs = [(sn, "ours", "IRL", sd, eps_cal[sn]["IRL"], False) for sn in scens for sd in range(10)]
    jobs += [(sn, "ours", "M1", SEED, eps_cal[sn]["M1"], False) for sn in scens]
    with ProcessPoolExecutor(min(len(jobs), 16)) as ex:
        stage_b = dict(ex.map(_one, jobs))
    CALIB.write_text(json.dumps({"margin": margin, "eps_config": sc["eps"], "eps_cal": eps_cal,
                                 "stage_a": stage_a, "stage_b": stage_b}, indent=1))
    lines = [f"# Hiệu chuẩn ε theo kịch bản (ε_cal = {margin:.2f} · sup_(t >= {T0:.0f} s) ε thật, 10 seed IRL + M1)\n",
             "A3 đã hạ: chỉ đòi ‖p - p_d‖ <= ε với t >= T0; trong [0, T0] đội ở xa bờ/vật cản (cột cuối).\n",
             "| kịch bản | tầng thấp | ε config | sup ε (A, t ≥ T0) | ε_cal | sup ε (B, t ≥ T0) | (c') B mọi seed | (a) B mọi seed | "
             "s min A → B (trung vị) | qua vật cản A → B (trung vị) | clearance min trong [0, T0] |", "|" + "---|" * 11]
    for sn in scens:
        for ctrl in ("M1", "IRL"):
            A = [v for k, v in stage_a.items() if k.startswith(f"{sn}_ours_{ctrl}_")]
            B = [v for k, v in stage_b.items() if k.startswith(f"{sn}_ours_{ctrl}_")]
            med = lambda R, key: np.median([r[key] for r in R if r.get(key) is not None]) if R else np.nan
            lines.append(f"| {sn} | {ctrl} | {sc['eps'][ctrl]} | {max(r['eps_settled'] for r in A):.3f} | {eps_cal[sn][ctrl]} | "
                         f"{max(r['eps_settled'] for r in B):.3f} | {'✅' if all(r['eps_ok_settled'] for r in B) else '❌'} | "
                         f"{'✅' if all(r['clear_ok'] and r['pair_ok'] for r in B) else '❌'} | "
                         f"{med(A, 's_min'):.2f} → {med(B, 's_min'):.2f} | {med(A, 't_pass'):.2f} → {med(B, 't_pass'):.2f} | "
                         f"{min(r['clear_min_before_T0'] for r in B):.1f} m |")
    (OUT / "calib.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def scenario(cfg, name):
    if name == "S1":
        ch, _ = make_channel(cfg, L_taper=40.0, extra_W0=14.0)
        return Environment(banks=[ch]), ch
    obs, _ = make_s2(cfg, agent=2)
    return Environment(obstacles=obs), obs[0]


def frame(cfg):
    """Hệ trục để vẽ: gốc c(0), trục u theo v_c, n vuông góc (trái)."""
    F = Formation(cfg)
    p_l = np.array([cfg["initial"]["eta"][i][:2] for i in F.leaders], float)
    c0 = F.C @ p_l.ravel()
    u = np.asarray(F.v_c, float) / np.linalg.norm(F.v_c)
    return c0, u, np.array([-u[1], u[0]])


def _one(job):
    """job = (scen, method, ctrl) or (scen, method, ctrl, seed, eps, save)."""
    scen, method, ctrl_name = job[:3]
    seed, eps_over, save = (job[3], job[4], job[5]) if len(job) > 3 else (SEED, None, True)
    cfg = load_case(ROOT / "config" / f"{CASE}.yaml")
    cfg["sim"]["t_end"] = T_END
    F = Formation(cfg)
    sc = cfg["safety"]
    eps = eps_from_calib(scen, ctrl_name, sc) if eps_over is None else eps_over
    env, item = scenario(cfg, scen)
    items = env.banks + env.obstacles
    D = [D_SAFE] * F.nl + [D_SAFE + eps] * len(F.followers)
    law = {"fixed": lambda: FixedScale(F, items, D), "percbf": lambda: PerLeaderCBF(F, items, D),
           "ours": lambda: SafeScalingQP(F, items, D)}[method]()
    if ctrl_name == "M1":
        ctrl = M1Controller()
    else:
        Wz = np.load(W_DIR / f"{CASE}_seed{seed}_W.npz")
        ctrl = IRLController({int(k[2:]): Wz[k] for k in Wz.files}, LinearBasis(BASIS["main"]),
                             cfg["low_level"]["beta_eta"])
    filt = CBFFilter(sc["d_min"], eps, sc["alpha1"], sc["alpha2"], cfg["high_level"]["a_max"], d_safe=D_SAFE)
    tag = f"{scen}_{method}_{ctrl_name}" + ("" if save else f"_seed{seed}_eps{eps:.3f}")
    try:
        L = run_closed_loop(cfg, ctrl, safety_filter=filt, env=env, leader_law=law, log_every=50)
    except FloatingPointError as ex:
        return tag, {"diverged": str(ex)}
    lg = {k: np.array(v)[::50] for k, v in law.log.items() if k != "v_l"}       # law được gọi mỗi bước
    if save:
        np.savez_compressed(OUT / f"{tag}.npz", t=L["t"], p=L["p"], psi=L["psi"], p_d=L["p_d"],
                            p_star=L["p_star"], law_t=lg["t"], beta=lg["beta"], kappa=lg["kappa"],
                            s=lg["s"], esc=lg["esc"])
    t, P = L["t"], L["p"]
    fol = np.asarray(F.followers) - 1
    clr = np.array([[item.clearance(q) for q in Pk] for Pk in P])
    iu = np.triu_indices(F.n, 1)
    dpair = np.linalg.norm(P[:, iu[0]] - P[:, iu[1]], axis=-1).min(axis=1)
    eps_t = np.linalg.norm(P[:, fol] - L["p_d"], axis=-1).max(axis=1)
    e = np.array([bearing_error(p, F.bearings) for p in P])
    c0, u, n = frame(cfg)
    xi = (P.mean(axis=1) - c0) @ u
    d12 = P[:, 1] - P[:, 0]
    ang = np.angle(np.exp(1j * (np.arctan2(d12[:, 1], d12[:, 0]) - np.arctan2(d12[0, 1], d12[0, 0]))))
    passed = t[xi > (160.0 if scen == "S1" else 96.4)]
    return tag, {
        "clear_real_min": float(clr.min()), "clear_ok": bool(clr.min() >= D_SAFE - 1e-6),
        "pair_real_min": float(dpair.min()), "pair_ok": bool(dpair.min() >= sc["d_min"]),
        "eps_max": float(eps_t.max()), "eps_assumed": eps, "eps_ok": bool(eps_t.max() <= eps),
        "eps_settled": float(eps_t[t >= T0].max()), "eps_ok_settled": bool(eps_t[t >= T0].max() <= eps),
        "clear_min_before_T0": float(clr[t < T0].min()),
        "pair_min_before_T0": float(dpair[t < T0].min()),
        "s_min": float(lg["s"].min()), "s_end": float(lg["s"][-1]), "kappa_min": float(lg["kappa"].min()),
        "t_pass": float(passed[0]) if len(passed) else None, "lead_angle_max_deg": float(np.degrees(np.abs(ang).max())),
        "bearing_rmse_t>10": float(np.sqrt(np.mean(e[t > 10] ** 2))),
        "qp_follower": L["cbf_counts"], "leader_qp_fail": getattr(law, "n_fail", 0),
        "leader_rate_dropped": getattr(law, "n_rate_dropped", 0),
        "leader_acc_max": float(np.linalg.norm(np.diff(np.array(law.log["v_l"]), axis=0), axis=-1).max() / cfg["sim"]["dt"]),
        "deadlock_events": [round(x, 2) for x in getattr(law, "events", [])]}


# --------------------------------------------------------------------------------- vẽ hình
LABEL = {"fixed": "Kích thước cố định + CBF", "percbf": "CBF từng tàu (cố định kích thước)",
         "ours": "Đề xuất: co giãn do an toàn quyết định"}
EDGE_C, LEAD_C, FOL_C = "#555555", "#d62728", "#1f77b4"


def _to_frame(X, c0, u, n):
    X = np.asarray(X) - c0
    return np.stack([X @ u, X @ n], axis=-1)


def _vessel(ax, xy, yaw, color, L=1.8):
    """Tàu vẽ thành mũi tên tam giác theo hướng mũi tàu."""
    c, s = np.cos(yaw), np.sin(yaw)
    R = np.array([[c, -s], [s, c]])
    tri = np.array([[L, 0], [-0.6 * L, 0.5 * L], [-0.6 * L, -0.5 * L]]) @ R.T + xy
    ax.fill(tri[:, 0], tri[:, 1], color=color, ec="k", lw=0.4, zorder=5)


def _map(ax, d, scen, item, c0, u, n, F, title, xlim):
    import matplotlib.patches as mp
    yaw0 = np.arctan2(u[1], u[0])
    if scen == "S1":
        xi = np.linspace(xlim[0], xlim[1], 400)
        w = item.w(xi)[0]
        top = 60
        ax.fill_between(xi, w, top, color="#c8b88a", zorder=1)                  # bờ (đất)
        ax.fill_between(xi, -top, -w, color="#c8b88a", zorder=1)
        ax.plot(xi, w - D_SAFE, ":", color="#8a7a4a", lw=0.8)
        ax.plot(xi, -w + D_SAFE, ":", color="#8a7a4a", lw=0.8)
        ylim = (-item.W0 - 2, item.W0 + 2)
    else:
        oc = _to_frame(item.o, c0, u, n)
        ax.add_patch(mp.Circle(oc, item.R, color="#4d4d4d", zorder=4))
        ax.add_patch(mp.Circle(oc, item.R + D_SAFE, fill=False, ls=":", ec="#4d4d4d", zorder=4))
        ylim = (-20, 20)
    ax.set_facecolor("#dbe9f6")                                                 # nước
    P = _to_frame(d["p"], c0, u, n)
    t = d["t"]
    for q in range(P.shape[1]):
        ax.plot(P[:, q, 0], P[:, q, 1], color=LEAD_C if q < F.nl else FOL_C, lw=0.6, alpha=0.5, zorder=2)
    edges = list(F.bearings)
    last_x = -np.inf
    for ts in np.arange(0, t[-1] + 1e-9, 3.0):
        k = int(np.argmin(np.abs(t - ts)))
        Pk = P[k]
        if not (xlim[0] - 5 <= Pk[:, 0].mean() <= xlim[1] + 5):
            continue
        for (i, j) in edges:
            ax.plot(*Pk[[i - 1, j - 1]].T, color=EDGE_C, lw=0.8, zorder=3)
        for q in range(P.shape[1]):
            _vessel(ax, Pk[q], d["psi"][k, q] - yaw0, LEAD_C if q < F.nl else FOL_C)
        xm = Pk[:, 0].mean()
        if xm - last_x > 9:                                   # nhãn thời gian không chồng nhau
            ax.text(xm, ylim[1] - 2.5, f"{ts:.0f}s", ha="center", fontsize=7, color="#333")
            last_x = xm
    # đánh dấu chỗ tàu thật vi phạm khoảng cách an toàn tới bờ/vật cản
    clr = np.array([[item.clearance(q) for q in Pk] for Pk in d["p"]])
    bad = clr < D_SAFE - 1e-6
    if bad.any():
        ax.scatter(P[bad][:, 0], P[bad][:, 1], s=10, color="red", zorder=6)
        kq = np.unravel_index(np.argmin(clr), clr.shape)
        ax.annotate(f"chạm bờ/vật cản\n(cách {clr[kq]:.2f} m)", P[kq], xytext=(P[kq][0] - 25, ylim[0] + 3),
                    fontsize=8, color="red", arrowprops=dict(arrowstyle="->", color="red"), zorder=7)
    ax.set_xlim(*xlim), ax.set_ylim(*ylim), ax.set_aspect("equal")
    ax.set_title(title, fontsize=10), ax.set_xlabel("dọc trục (m)"), ax.set_ylabel("ngang (m)")


def plot_all(metrics):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    cfg = load_case(ROOT / "config" / f"{CASE}.yaml")
    F = Formation(cfg)
    c0, u, n = frame(cfg)
    for scen, methods, xlim in (("S1", ("fixed", "ours"), (-5, 200)), ("S2", ("percbf", "ours"), (20, 150))):
        _, item = scenario(cfg, scen)
        fig = plt.figure(figsize=(15, 10.5))
        gs = fig.add_gridspec(3, 4, height_ratios=[1.15, 1.15, 1.0], hspace=0.45, wspace=0.32)
        for r, m in enumerate(methods):
            ax = fig.add_subplot(gs[r, :])
            d = np.load(OUT / f"{scen}_{m}_IRL.npz")
            mt = metrics.get(f"{scen}_{m}_IRL", {})
            ok = "AN TOÀN" if mt.get("clear_ok") and mt.get("pair_ok") else "VI PHẠM"
            _map(ax, d, scen, item, c0, u, n, F,
                 f"{LABEL[m]}  —  tầng thấp IRL  |  bờ/vật cản ≥ {mt.get('clear_real_min', np.nan):.2f} m, "
                 f"giữa tàu ≥ {mt.get('pair_real_min', np.nan):.1f} m: {ok}", xlim)
        panels = [("khoảng cách tàu thật tới bờ/vật cản (m)", "clr", D_SAFE),
                  ("kích thước đội hình s", "s", None),
                  ("khoảng cách nhỏ nhất giữa hai tàu thật (m)", "pair", cfg["safety"]["d_min"]),
                  ("sai số bám ε(t) = max‖p − p_d‖ (m); ngang: ε giả định", "eps", None)]
        for c, (ttl, key, thr) in enumerate(panels):
            ax = fig.add_subplot(gs[2, c])
            for m, col in zip(methods, ("#7f7f7f", "#2ca02c")):
                for ctrl, ls in (("IRL", "-"), ("M1", "--")):
                    f = OUT / f"{scen}_{m}_{ctrl}.npz"
                    if not f.exists():
                        continue
                    d = np.load(f)
                    t, P = d["t"], d["p"]
                    if key == "clr":
                        y = np.array([[item.clearance(q) for q in Pk] for Pk in P]).min(axis=1)
                    elif key == "s":
                        t, y = d["law_t"], d["s"]
                    elif key == "pair":
                        iu = np.triu_indices(P.shape[1], 1)
                        y = np.linalg.norm(P[:, iu[0]] - P[:, iu[1]], axis=-1).min(axis=1)
                    else:
                        y = np.linalg.norm(P[:, F.nl:] - d["p_d"], axis=-1).max(axis=1)
                    ax.plot(t, y, ls, color=col, lw=1.3)
            if thr is not None:
                ax.axhline(thr, color="r", lw=0.9, ls=":")
                ax.text(t[-1], thr, " ngưỡng", color="r", fontsize=7, va="bottom", ha="right")
            if key == "eps":
                for ctrl, ls in (("IRL", "-"), ("M1", "--")):
                    ax.axhline(eps_from_calib(scen, ctrl, cfg["safety"]), color="k", lw=0.7, ls=ls, alpha=0.5)
                ax.axvline(T0, color="k", lw=0.6, ls=":")
                ax.text(T0, ax.get_ylim()[1] * 0.95, " T0", fontsize=7)
            if key == "clr" and scen == "S1":
                ax.set_ylim(-3, 12)
            ax.set_title(ttl, fontsize=9), ax.set_xlabel("t (s)"), ax.grid(alpha=0.3)
        handles = [Line2D([], [], color="#7f7f7f", lw=1.5, label=LABEL[methods[0]]),
                   Line2D([], [], color="#2ca02c", lw=1.5, label=LABEL["ours"]),
                   Line2D([], [], color="k", ls="-", label="tầng thấp IRL"),
                   Line2D([], [], color="k", ls="--", label="tầng thấp M1"),
                   Line2D([], [], marker=">", color="w", markerfacecolor=LEAD_C, markersize=9, label="leader"),
                   Line2D([], [], marker=">", color="w", markerfacecolor=FOL_C, markersize=9, label="follower"),
                   Line2D([], [], marker="o", color="w", markerfacecolor="red", markersize=6, label="vi phạm")]
        fig.legend(handles=handles, loc="lower center", ncol=7, fontsize=9, frameon=False)
        name = {"S1": "S1: đi qua kênh thắt", "S2": "S2: vật cản chặn đường leader 2"}[scen]
        fig.suptitle(f"Mốc 9 (tàu thật, {CASE.replace('case', 'Case ')}, {F.n} tàu) — {name}", fontsize=13)
        fig.savefig(OUT / f"moc9_{scen}.png", dpi=130, bbox_inches="tight")
        plt.close(fig)


def table(metrics):
    rows = ["| kịch bản | phương pháp | tầng thấp | bờ/vật cản min (m) | giữa tàu min (m) | ε max (t ≥ T0) / giả định | "
            "s min → cuối | κ min | qua lúc (s) | góc leader max | (a) | (c') t ≥ T0 |", "|" + "---|" * 12]
    for (scen, m) in RUNS:
        for ctrl in CTRLS:
            r = metrics[f"{scen}_{m}_{ctrl}"]
            if "diverged" in r:
                rows.append(f"| {scen} | {m} | {ctrl} | phân kỳ: {r['diverged']} |" + " |" * 8)
                continue
            rows.append(f"| {scen} | {m} | {ctrl} | {r['clear_real_min']:.2f} | {r['pair_real_min']:.2f} | "
                        f"{r['eps_max']:.2f} ({r['eps_settled']:.2f}) / {r['eps_assumed']:.2f} | {r['s_min']:.2f} → {r['s_end']:.2f} | "
                        f"{r['kappa_min']:.2f} | {r['t_pass'] if r['t_pass'] is not None else 'không qua'} | "
                        f"{r['lead_angle_max_deg']:.0f}° | {'✅' if r['clear_ok'] and r['pair_ok'] else '❌'} | "
                        f"{'✅' if r['eps_ok_settled'] else '❌'} |")
    return "\n".join(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if "--calib" in sys.argv:
        calibrate()
        return
    if "--plot" in sys.argv or "--table" in sys.argv:
        metrics = json.loads((OUT / "metrics.json").read_text())
        (OUT / "table.md").write_text(table(metrics) + "\n")
        print(table(metrics))
    else:
        jobs = [(s, m, c) for (s, m) in RUNS for c in CTRLS]
        with ProcessPoolExecutor(len(jobs)) as ex:
            metrics = dict(ex.map(_one, jobs))
        (OUT / "metrics.json").write_text(json.dumps(metrics, indent=1))
        (OUT / "table.md").write_text(table(metrics) + "\n")
        print(table(metrics))
    plot_all(metrics)


if __name__ == "__main__":
    main()
