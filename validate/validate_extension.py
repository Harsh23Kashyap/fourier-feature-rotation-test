"""Independent validator for the extension run, written from PROTOCOL.md and the raw run outputs.

Standard library only. Does not import src/ or scripts/. Recomputes D_p, D_g, D_p - D_g, paired t
intervals, sign counts, Spearman with the mechanism ratio and the outcome label, then checks them
against results/extension-primary-analysis.json. Also runs planted corruptions that must be rejected.

Usage: python3 -B validate/validate_extension.py [run_name] [out_name]
"""
import copy
import hashlib
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "fourfeat", "data_div2k.npz")
DATA_SHA256 = "f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841"  # PROTOCOL.md, Data
COHORT = list(range(12))  # PROTOCOL.md, Evaluation cohort
CONDITIONS = [("posenc", 4.0, 0.0), ("posenc", 4.0, 45.0), ("gaussian", 2.5, 0.0), ("gaussian", 2.5, 45.0)]
T_975_DF11 = 2.200985160082949  # two-sided 95% t quantile, 11 degrees of freedom
MARGIN, TARGET, SIGN_FLOOR = 0.3, 0.3, 9
TOL = 1e-9
# The report used t = 2.200985 (6 dp), which moves its interval bounds by about 3e-8 dB.
INTERVAL_TOL = 1e-6


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def paired(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    half = T_975_DF11 * sd / math.sqrt(n)
    return {"mean": m, "sd": sd, "lo": m - half, "hi": m + half, "n": n}


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


def outcome(dp, dg, pos, neg):
    if dg["lo"] < -MARGIN or dg["hi"] > MARGIN:
        return "inconclusive (confounded: control interval leaves the margin)"
    if dp["mean"] > TARGET and dp["lo"] > 0 and max(pos, neg) >= SIGN_FLOOR and pos >= neg:
        return "supported"
    if dp["lo"] >= -MARGIN and dp["hi"] <= MARGIN:
        return "tie"
    if dp["hi"] < 0 and dp["mean"] < -MARGIN:
        return "reversed"
    return "inconclusive"


def recompute(rows, mech):
    key = {(r["image"], r["kind"], r["angle"]): r["test_psnr"] for r in rows}
    dp = [key[(i, "posenc", 0.0)] - key[(i, "posenc", 45.0)] for i in COHORT]
    dg = [key[(i, "gaussian", 0.0)] - key[(i, "gaussian", 45.0)] for i in COHORT]
    sp, sg = paired(dp), paired(dg)
    pos, neg = sum(d > 0 for d in dp), sum(d < 0 for d in dp)
    train = {}
    for kind, _, angle in CONDITIONS:
        vals = [r["train_psnr"] for r in rows if r["kind"] == kind and r["angle"] == angle]
        train[f"{kind}_{int(angle)}"] = sum(vals) / len(vals)
    return {
        "n_images": len(COHORT), "D_p": sp, "D_g": sg, "D_p_minus_D_g": paired([a - b for a, b in zip(dp, dg)]),
        "D_p_per_image": dp, "D_g_per_image": dg, "sign_positive": pos, "sign_negative": neg,
        "sign_floor_met": max(pos, neg) >= SIGN_FLOOR,
        "spearman_D_p_vs_axis_ratio": spearman(dp, [mech[str(i)] for i in COHORT]),
        "target_met": sp["mean"] > TARGET and sp["lo"] > 0,
        "outcome": outcome(sp, sg, pos, neg),
        "seconds_per_fit_mean": sum(r["seconds"] for r in rows) / len(rows),
        "train_psnr_mean": train,
    }


def validate(rows, progress, mech, reported):
    """Return a list of {name, ok, detail}. Inputs are parsed objects so corruptions can be planted."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = [(i, k, s, a) for i in COHORT for k, s, a in CONDITIONS]
    got = [(r.get("image"), r.get("kind"), r.get("scale"), r.get("angle")) for r in rows]
    add("row count 48 = 12 images x 4 conditions", len(rows) == 48, f"{len(rows)} rows")
    add("each (image, condition) exactly once", sorted(set(got)) == sorted(expected) and len(set(got)) == len(got),
        f"{len(set(got))} distinct of {len(got)}")
    add("cohort is test images 0 to 11", {r.get("image") for r in rows} == set(COHORT) and all(r.get("split") == "test" for r in rows))
    add("scale fixed per kind (posenc 4, gaussian 2.5)", all((r["kind"], r["scale"]) in {("posenc", 4.0), ("gaussian", 2.5)} for r in rows))
    add("row order equals protocol run order", got == expected)
    prog = [(p.get("image"), p.get("kind"), p.get("angle")) for p in progress]
    add("rows match progress log labels and order", prog == [(i, k, a) for i, k, _, a in got], f"{len(prog)} progress entries")
    add("PSNR values finite and in 5 to 80 dB",
        all(math.isfinite(r[f]) and 5 < r[f] < 80 for r in rows for f in ("train_psnr", "test_psnr")))
    add("mechanism ratio for every cohort image, positive", set(mech) == {str(i) for i in COHORT} and all(v > 0 for v in mech.values()))
    if not all(c["ok"] for c in checks[:2]):
        add("recompute", False, "skipped: membership broken")
        return checks, None
    rc = recompute(rows, mech)
    for field in ("D_p", "D_g", "D_p_minus_D_g"):
        d_ms = max(abs(rc[field][k] - reported[field][k]) for k in ("mean", "sd"))
        d_iv = max(abs(rc[field][k] - reported[field][k]) for k in ("lo", "hi"))
        add(f"{field} mean, sd, interval match report", d_ms < TOL and d_iv < INTERVAL_TOL and rc[field]["n"] == reported[field]["n"],
            f"mean/sd max abs diff {d_ms:.2e} (tol {TOL}); interval {d_iv:.2e} (tol {INTERVAL_TOL})")
    for field in ("D_p_per_image", "D_g_per_image"):
        add(f"{field} match report (4 dp)", all(abs(a - b) <= 5.1e-5 for a, b in zip(rc[field], reported[field])) and len(reported[field]) == 12)
    for field in ("n_images", "sign_positive", "sign_negative", "sign_floor_met", "target_met", "outcome"):
        add(f"{field} matches report", rc[field] == reported[field], f"{rc[field]!r} vs {reported[field]!r}")
    add("sign identity: positive + negative + zero = 12", rc["sign_positive"] + rc["sign_negative"] + sum(d == 0 for d in rc["D_p_per_image"]) == 12)
    add("identity: mean(D_p - D_g) = mean D_p - mean D_g",
        abs(rc["D_p_minus_D_g"]["mean"] - (rc["D_p"]["mean"] - rc["D_g"]["mean"])) < TOL)
    add("spearman matches report", abs(rc["spearman_D_p_vs_axis_ratio"] - reported["spearman_D_p_vs_axis_ratio"]) < TOL)
    add("seconds per fit mean matches report", abs(rc["seconds_per_fit_mean"] - reported["seconds_per_fit_mean"]) < TOL)
    add("train PSNR means match report", all(abs(rc["train_psnr_mean"][k] - reported["train_psnr_mean"][k]) < TOL for k in rc["train_psnr_mean"]))
    return checks, rc


def corruptions(rows, progress, mech, reported):
    tests = []

    def run(name, r, p=progress):
        checks, _ = validate(r, p, mech, reported)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    r = copy.deepcopy(rows)
    random.Random(0).shuffle(r)
    run("reorder rows (seeded shuffle)", r)
    r = copy.deepcopy(rows)
    r[0], r[1] = r[1], r[0]
    run("swap two adjacent rows", r)
    r = copy.deepcopy(rows)
    r[0]["test_psnr"] += 0.05
    run("score change +0.05 dB on image 0 posenc 0 degrees", r)
    r = copy.deepcopy(rows)
    for x in r:
        if x["image"] == 11:
            x["image"] = 12
    run("membership change: image 11 replaced by 12", r)
    r = copy.deepcopy(rows)
    r = [x for x in r if x["image"] != 5]
    run("membership change: image 5 dropped", r)
    r = copy.deepcopy(rows)
    r[0]["angle"], r[1]["angle"] = 45.0, 0.0
    run("label flip: posenc 0 and 45 degrees swapped on image 0", r)
    r = copy.deepcopy(rows)
    r[2]["kind"] = "posenc"
    run("label flip: gaussian row relabelled posenc", r)
    return tests


def load(run):
    d = os.path.join(PKG, "results", "runs", run)
    with open(os.path.join(d, "rows.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(d, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(d, "mechanism.json")) as f:
        mech = json.load(f)
    return rows, progress, mech


def main(run="primary", out="extension-validation.json"):
    rows, progress, mech = load(run)
    rep_path = os.path.join(PKG, "results", "extension-primary-analysis.json")
    with open(rep_path) as f:
        reported = json.load(f)
    rel = lambda p: os.path.relpath(p, PKG)
    run_dir = os.path.join(PKG, "results", "runs", run)
    inputs = {rel(os.path.join(run_dir, n)): sha256(os.path.join(run_dir, n)) for n in ("rows.jsonl", "progress.jsonl", "mechanism.json")}
    inputs[rel(rep_path)] = sha256(rep_path)
    checks, rc = validate(rows, progress, mech, reported)
    data_hash = sha256(DATA) if os.path.exists(DATA) else None
    checks.append({"name": "dataset sha256 equals PROTOCOL.md", "ok": data_hash == DATA_SHA256, "detail": data_hash or "data file missing"})
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    changed = [p for p, h in seal.items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files unchanged", "ok": not changed, "detail": f"{len(changed)} changed of {len(seal)}"})
    tests = corruptions(rows, progress, mech, reported)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    rec = {
        "validator": "validate/validate_extension.py", "label": "separately implemented local validation",
        "inputs": inputs, "passed": passed, "checks": checks, "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rc["D_p"]["mean"] if rc else None, **(rc or {})},
    }
    path = os.path.join(PKG, "results", out)
    if os.path.exists(path):
        sys.exit(f"{rel(path)} exists; a validation record is never overwritten")
    with open(path, "w") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={passed} checks_ok={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions_rejected={sum(t['rejected'] for t in tests)}/{len(tests)}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
