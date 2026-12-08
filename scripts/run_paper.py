"""Đường ống thí nghiệm của bài (lập 7/12/2026). Phương pháp: config/experiments/methods.yaml.

Chạy:
  .venv/bin/python scripts/run_paper.py config/experiments/calib.yaml           # bước 1: ε theo cấu hình (0.15 / 0.9)
  .venv/bin/python scripts/run_paper.py config/experiments/calib.yaml --calib   # chỉ dựng lại eps.json từ kết quả
  .venv/bin/python scripts/run_paper.py config/experiments/calib_verify.yaml    # bước 2: chạy lại với ε_cal, kiểm A3
  .venv/bin/python scripts/run_paper.py config/experiments/main.yaml            # thí nghiệm chính
  thêm --table (chỉ dựng bảng), --workers N, --dry (in danh sách lượt), --only <chuỗi con của tag>

Chạy tiếp được: mỗi lượt ghi results/paper/<name>/runs/<tag>.json; lượt đã có thì bỏ qua.
ε: "config" = safety.eps của config; "calib" = results/paper/calib/eps.json, hiệu chuẩn theo
(case, kịch bản, tầng thấp, phương pháp): ε_cal = margin × max_seed ε đo được (t ≥ T0), margin = 1.1 như Mốc 9.
"""
import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import load_case                     # noqa: E402
from src.experiments import load_methods, run_one    # noqa: E402

REP_SEED = {"case1": 6, "case2": 5}
EPS_FILE = ROOT / "results" / "paper" / "calib" / "eps.json"
CAL_MARGIN = 1.1


def seeds_of(case, spec):
    if spec == "rep":
        return [REP_SEED[case]]
    if spec == "all":
        return list(range(10))
    return list(spec)


def jobs_of(E, M):
    J = []
    for case, scens in E["cases"].items():
        for scen in scens:
            for meth in E["methods"]:
                assert meth in M, f"unknown method {meth}"
                for ctrl, sspec in E["lowlevel"].items():
                    for seed in (seeds_of(case, sspec) if ctrl == "IRL" else [0]):
                        J.append((case, scen, meth, ctrl, seed))
    return J


def tag_of(job):
    case, scen, meth, ctrl, seed = job
    return f"{case}_{scen}_{meth}_{ctrl}" + (f"_s{seed}" if ctrl == "IRL" else "")


def eps_for(E, job):
    case, scen, meth, ctrl, _ = job
    if E.get("eps", "calib") == "config":
        return float(load_case(ROOT / "config" / f"{case}.yaml")["safety"]["eps"][ctrl]), "config"
    if E["eps"] == "uub":                                          # (K1, replaced by K7)       # DECISIONS.md K1, K3: one ε_UUB per case for every method (results/eps_uub.json)
        U = json.loads((ROOT / "results" / "eps_uub.json").read_text())
        return float(U["eps_final"][case]), "uub"
    C = json.loads(EPS_FILE.read_text())          # "calib" / "cal": ε_cal of the method (K7)
    key = f"{case}|{scen}|{ctrl}|{E.get('eps_method_map', {}).get(meth, meth)}"
    return float(C[key]), "calib"


def _work(args):
    job, spec, eps, eps_src, t_end, save, out_json = args
    t0 = time.time()
    case, scen, meth, ctrl, seed = job
    m = run_one(case, scen, meth, spec, ctrl, seed, eps, t_end=t_end, save=save)
    m.update({"case": case, "scen": scen, "method": meth, "ctrl": ctrl, "seed": seed,
              "eps_source": eps_src, "wall_s": round(time.time() - t0, 1)})
    Path(out_json).write_text(json.dumps(m, indent=1, default=float))
    return tag_of(job), m


def build_eps(R):
    """eps.json from a calibration run (ε of the config, all IRL seeds + M1)."""
    acc = {}
    for m in R.values():
        if "diverged" in m:
            continue
        k = f"{m['case']}|{m['scen']}|{m['ctrl']}|{m['method']}"
        acc[k] = max(acc.get(k, 0.0), m["eps_T0"])
    old = json.loads(EPS_FILE.read_text()) if EPS_FILE.exists() else {}
    new = {k: round(CAL_MARGIN * v, 3) for k, v in acc.items()}
    for k in new:                                   # keys raised by the fixed-point step keep their value
        if k in old and old[k] > new[k] and k in FIXPOINT_KEYS():
            new[k] = old[k]
    C = dict(sorted({**old, **new}.items()))        # merge (8/12): calibrations of subsets add keys
    EPS_FILE.parent.mkdir(parents=True, exist_ok=True)
    EPS_FILE.write_text(json.dumps(C, indent=1))
    return C


def FIXPOINT_KEYS():
    f = EPS_FILE.parent / "eps_fixpoint.json"
    return set(json.loads(f.read_text())) if f.exists() else set()


def _f(x, fmt=".2f"):
    return "—" if x is None else format(x, fmt)


def table(E, M, R):
    uub = {}
    if E.get("eps_uub_column"):                    # K7: ε_UUB (own domain, b_pos under Assumption 1) for comparison
        U = json.loads((ROOT / "results" / "eps_uub.json").read_text())["summary"]
        uub = {c: U[c]["own"]["b_pos_H1"][1] for c in U}
    lines = [f"# Thí nghiệm `{E['name']}` (sinh bởi scripts/run_paper.py)", "",
             "Mỗi ô gộp qua các seed IRL (min / median / đếm). 'an toàn' = bờ/vật cản ≥ d_safe và giữa tàu ≥ d_min, "
             "t ≥ T0 = 8 s, tàu thật. 'A3' = ‖p − p_d‖ ≤ ε giả định với t ≥ T0. 'kẹt' = tâm không qua mốc trong thời gian chạy. "
             "'lọc %' = tỉ lệ bước bộ lọc follower đổi Π. s min tính theo s_nom.", ""]
    by = {}
    for tag, m in R.items():
        by.setdefault((m.get("case"), m.get("scen")), []).append((tag, m))
    for (case, scen) in sorted(by, key=str):
        lines += [f"## {case} {scen}", "",
                  "| phương pháp | tầng thấp | n | an toàn | A3 | bờ/vc min | giữa tàu min | ε giả định | ε đo max |"
                  + (" ε_UUB (riêng) |" if uub else "") +
                  " s min (med) | t qua (med) | kẹt | lọc % (med) | ‖Π_nom‖ max | lag max | bỏ rate | vô nghiệm f |",
                  "|" + "---|" * (18 if uub else 17)]
        groups = {}
        for tag, m in by[(case, scen)]:
            groups.setdefault((m["method"], m["ctrl"]), []).append(m)
        for meth in E["methods"]:
            for ctrl in E["lowlevel"]:
                G = groups.get((meth, ctrl))
                if not G:
                    continue
                ok = [g for g in G if "diverged" not in g]
                nd = len(G) - len(ok)
                if not ok:
                    lines.append(f"| {M[meth]['label']} | {ctrl} | {len(G)} | phân kỳ {nd} |" + " |" * 13)
                    continue
                med = lambda k: float(np.median([g[k] for g in ok if g[k] is not None])) if any(g[k] is not None for g in ok) else None
                safe = sum(g["clear_ok_T0"] and g["pair_ok_T0"] for g in ok)
                a3 = sum(g["eps_ok"] for g in ok)
                stuck = sum(g["t_pass"] is None for g in ok)
                lines.append(
                    f"| {M[meth]['label']} | {ctrl} | {len(G)} | {safe}/{len(ok)} | {a3}/{len(ok)} | "
                    f"{min(g['clear_min_T0'] for g in ok):.2f} | {min(g['pair_min_T0'] for g in ok):.2f} | "
                    f"{_f(max(g['eps_assumed'] for g in ok), '.3f')} | {max(g['eps_T0'] for g in ok):.3f} | "
                    + (f"{uub[case]:.1f} | " if uub and ctrl == "IRL" else ("— | " if uub else "")) +
                    f"{_f(med('s_min_rel'))} | {_f(med('t_pass'))} | {stuck} | {100 * med('filt_frac_T0'):.1f} | "
                    f"{max(g['Pi_nom_max_T0'] for g in ok):.2f} | {max(g['lag_T0'] for g in ok):.3f} | "
                    f"{sum(g['leader_rate_dropped'] for g in ok)} | {sum(g['qp_infeasible'] for g in ok)} |"
                    + (f" (phân kỳ {nd})" if nd else ""))
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--calib", action="store_true", help="chỉ dựng lại eps.json từ kết quả của thí nghiệm này")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    E = yaml.safe_load(Path(a.exp).read_text(encoding="utf-8"))
    M = load_methods()
    out = ROOT / "results" / "paper" / E["name"]
    (out / "runs").mkdir(parents=True, exist_ok=True)
    (out / "npz").mkdir(exist_ok=True)
    J = [j for j in jobs_of(E, M) if a.only is None or a.only in tag_of(j)]
    if a.dry:
        print("\n".join(tag_of(j) for j in J), f"\n{len(J)} lượt")
        return
    if not (a.table or a.calib):
        todo = [j for j in J if not (out / "runs" / f"{tag_of(j)}.json").exists()]
        print(f"{len(J)} lượt, còn {len(todo)}", flush=True)
        args = []
        for j in todo:
            eps, src = eps_for(E, j)
            save = str(out / "npz" / f"{tag_of(j)}.npz") if E.get("save_npz", True) else None
            args.append((j, M[j[2]], eps, src, E.get("t_end", 40.0), save, str(out / "runs" / f"{tag_of(j)}.json")))
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            futs = [ex.submit(_work, x) for x in args]
            for i, f in enumerate(as_completed(futs), 1):
                tag, m = f.result()
                print(f"[{i}/{len(futs)}] {tag} {m.get('wall_s')} s"
                      + (" PHÂN KỲ" if "diverged" in m else
                         f" an toàn={m['clear_ok_T0'] and m['pair_ok_T0']} A3={m['eps_ok']} qua={m['t_pass']}"), flush=True)
    R = {}
    for j in J:
        p = out / "runs" / f"{tag_of(j)}.json"
        if p.exists():
            R[tag_of(j)] = json.loads(p.read_text())
    (out / "metrics.json").write_text(json.dumps(R, indent=1))
    if E.get("calibration") or a.calib:
        C = build_eps(R)
        print(f"ε_cal ({len(C)} khóa) -> {EPS_FILE}")
    (out / "table.md").write_text(table(E, M, R))
    print((out / "table.md").read_text())


if __name__ == "__main__":
    main()
