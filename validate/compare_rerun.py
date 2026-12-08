"""Compare the clean rerun with the primary run by PROTOCOL.md's rerun tolerance.

Each test PSNR within 0.05 dB and the same outcome label. Standard library only; reuses the
validator's recompute (validate/, not producer code). Writes results/rerun.json once.

Usage: python3 -B validate/compare_rerun.py <rerun_run_name> <started> <finished> <exit_code>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

TOL_DB = 0.05


def main(run, started, finished, exit_code):
    a_rows, a_prog, a_mech = v.load("primary")
    b_rows, b_prog, b_mech = v.load(run)
    diffs = []
    key = lambda r: (r["image"], r["kind"], r["angle"])
    a = {key(r): r for r in a_rows}
    b = {key(r): r for r in b_rows}
    if set(a) != set(b) or len(b_rows) != len(a_rows):
        diffs.append({"field": "membership", "primary": len(a_rows), "rerun": len(b_rows)})
    max_test = max_train = 0.0
    for k in sorted(set(a) & set(b)):
        dt = abs(a[k]["test_psnr"] - b[k]["test_psnr"])
        max_test = max(max_test, dt)
        max_train = max(max_train, abs(a[k]["train_psnr"] - b[k]["train_psnr"]))
        if dt > TOL_DB:
            diffs.append({"field": f"test_psnr{list(k)}", "primary": a[k]["test_psnr"], "rerun": b[k]["test_psnr"]})
    mech_max = max(abs(a_mech[i] - b_mech[i]) for i in a_mech) if set(a_mech) == set(b_mech) else None
    if mech_max is None or mech_max > 1e-9:
        diffs.append({"field": "mechanism.json", "max_abs_diff": mech_max})
    ra, rb = v.recompute(a_rows, a_mech), v.recompute(b_rows, b_mech)
    if ra["outcome"] != rb["outcome"]:
        diffs.append({"field": "outcome", "primary": ra["outcome"], "rerun": rb["outcome"]})
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (no new build); python -B -s, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, "
                       "TORCHINDUCTOR_CACHE_DIR and XDG_CACHE_HOME pointed at empty /tmp dirs; new run directory results/runs/" + run,
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONNOUSERSITE=1 TORCHINDUCTOR_CACHE_DIR=/tmp/s102-noinductor XDG_CACHE_HOME=/tmp/s102-nocache "
            "./environment/.venv/bin/python -B -s "
            "./scripts/run_extension.py " + run,
            "python3 -B validate/compare_rerun.py " + run + " ...",
        ],
        "started": started, "finished": finished, "exit_code": int(exit_code),
        "conditions_rerun": "all 4 conditions (posenc 0 and 45, Gaussian control 0 and 45) on test images 0 to 11, 48 fits",
        "compared": ["rows[*].test_psnr", "mechanism.json", "outcome label"],
        "reported_not_gated": {"max_abs_test_psnr_diff_db": max_test, "max_abs_train_psnr_diff_db": max_train,
                               "primary": {k: ra[k] for k in ("D_p", "D_g", "sign_positive", "sign_negative", "outcome")},
                               "rerun": {k: rb[k] for k in ("D_p", "D_g", "sign_positive", "sign_negative", "outcome")}},
        "excluded_fields": ["seconds", "train_psnr (not in the protocol tolerance; max diff reported above)"],
        "tolerances": {"test_psnr": TOL_DB, "mechanism.json": 1e-9, "outcome": "exact"},
        "caveat": "existing __pycache__ folders were not deleted; -B stops new bytecode writes but Python may still read a pyc whose source stamp matches",
        "matched": not diffs and int(exit_code) == 0,
        "differences": diffs,
    }
    path = os.path.join(v.PKG, "results", "rerun.json")
    if os.path.exists(path):
        sys.exit("results/rerun.json exists; the first rerun record is never edited")
    with open(path, "w") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']} max_test_diff={max_test:.2e} dB differences={len(diffs)}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
