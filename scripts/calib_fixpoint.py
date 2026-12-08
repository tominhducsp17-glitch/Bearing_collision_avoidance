"""One fixed-point round of the ε calibration (DECISIONS.md K7; findings 7/12): for every key
(case|scen|ctrl|method) of results/paper/calib/eps.json whose runs in the verification experiment `exp` violate
A3 (‖p − p_d‖ > ε_cal for some t >= T0), set ε ← max(ε_cal, 1.1 × max ε measured in `exp`)
(= 1.1 × max over the two steps, since ε_cal = 1.1 × max of step 1).

  .venv/bin/python scripts/calib_fixpoint.py calib_verify --methods <...>     # print + update eps.json
  .venv/bin/python scripts/calib_fixpoint.py final --rerun                   # also delete the runs of the raised keys in
                                                                            # results/paper/final so that run_paper reruns them
Log of raised keys: results/paper/calib/eps_fixpoint.json (a key raised twice is reported, not raised again).
"""
import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAL = ROOT / "results" / "paper" / "calib"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp")
    ap.add_argument("--methods", nargs="*", default=None)
    ap.add_argument("--rerun", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    eps = json.loads((CAL / "eps.json").read_text())
    logf = CAL / "eps_fixpoint.json"
    log = json.loads(logf.read_text()) if logf.exists() else {}
    runs = ROOT / "results" / "paper" / a.exp / "runs"
    acc = {}
    for f in runs.glob("*.json"):
        m = json.loads(f.read_text())
        if "diverged" in m or (a.methods and m["method"] not in a.methods):
            continue
        k = f"{m['case']}|{m['scen']}|{m['ctrl']}|{m['method']}"
        d = acc.setdefault(k, {"max": 0.0, "fail": 0, "n": 0, "files": []})
        d["max"] = max(d["max"], m["eps_T0"])
        d["fail"] += (not m["eps_ok"])
        d["n"] += 1
        d["files"].append(f)
    raised, again = {}, {}
    for k, d in sorted(acc.items()):
        if d["fail"] == 0:
            continue
        if k in log:
            again[k] = {"eps": eps[k], "max": d["max"], "fail": d["fail"], "n": d["n"]}
            continue
        new = max(eps[k], round(1.1 * d["max"], 3))
        raised[k] = {"old": eps[k], "new": new, "max_measured": d["max"], "fail": d["fail"], "n": d["n"], "source": a.exp}
    for k, r in raised.items():
        print(f"RAISE {k}: {r['old']} -> {r['new']}  (A3 failed {r['fail']}/{r['n']}, max {r['max_measured']:.3f})")
    for k, r in again.items():
        print(f"STILL FAILING after the fixed-point round {k}: ε {r['eps']} < max {r['max']:.3f} ({r['fail']}/{r['n']})")
    if a.dry or not raised:
        print("no change" if not raised else "(dry)")
        return
    shutil.copy(CAL / "eps.json", CAL / f"eps_before_fixpoint_{a.exp}.json")
    for k, r in raised.items():
        eps[k] = r["new"]
        log[k] = r
        if a.rerun:
            for f in acc[k]["files"]:
                f.unlink()
                npz = f.parent.parent / "npz" / (f.stem + ".npz")
                if npz.exists():
                    npz.unlink()
    (CAL / "eps.json").write_text(json.dumps(dict(sorted(eps.items())), indent=1))
    logf.write_text(json.dumps(log, indent=1))
    print(f"{len(raised)} keys raised" + (", their runs deleted for rerun" if a.rerun else ""))


if __name__ == "__main__":
    main()
