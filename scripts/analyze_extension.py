"""Primary analysis from PROTOCOL.md, computed from a run directory's rows.jsonl and mechanism.json."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T11_975 = 2.200985  # t quantile, 11 degrees of freedom, two-sided 95%
MARGIN, TARGET, SIGN_FLOOR = 0.3, 0.3, 9


def interval(d):
    m, sd = float(d.mean()), float(d.std(ddof=1))
    hw = T11_975 * sd / np.sqrt(len(d))
    return {"mean": m, "sd": sd, "lo": m - hw, "hi": m + hw, "n": len(d)}


def ranks(x):
    return np.argsort(np.argsort(x)).astype(float)


def main(run_name):
    run_dir = os.path.join(PKG, "results", "runs", run_name)
    rows = [json.loads(line) for line in open(os.path.join(run_dir, "rows.jsonl"))]
    mech = json.load(open(os.path.join(run_dir, "mechanism.json")))
    psnr = {(r["image"], r["kind"], r["angle"]): r["test_psnr"] for r in rows}
    images = sorted({r["image"] for r in rows})
    dp = np.array([psnr[(i, "posenc", 0.0)] - psnr[(i, "posenc", 45.0)] for i in images])
    dg = np.array([psnr[(i, "gaussian", 0.0)] - psnr[(i, "gaussian", 45.0)] for i in images])
    ip, ig, idiff = interval(dp), interval(dg), interval(dp - dg)
    pos, neg = int((dp > 0).sum()), int((dp < 0).sum())
    sign_met = max(pos, neg) >= SIGN_FLOOR
    ratio = np.array([mech[str(i)] for i in images])
    rho = float(np.corrcoef(ranks(dp), ranks(ratio))[0, 1])
    dg_inside = -MARGIN < ig["lo"] and ig["hi"] < MARGIN
    if ip["mean"] > TARGET and ip["lo"] > 0 and pos >= SIGN_FLOOR and dg_inside:
        label = "supported"
    elif not dg_inside:
        label = "inconclusive (confounded: control interval leaves the margin)"
    elif -MARGIN < ip["lo"] and ip["hi"] < MARGIN:
        label = "tie"
    elif ip["hi"] < 0 and ip["mean"] < -TARGET:
        label = "reversed"
    else:
        label = "inconclusive"
    out = {
        "run": run_name, "n_images": len(images), "D_p": ip, "D_g": ig, "D_p_minus_D_g": idiff,
        "D_p_per_image": dp.round(4).tolist(), "D_g_per_image": dg.round(4).tolist(),
        "sign_positive": pos, "sign_negative": neg, "sign_floor_met": sign_met,
        "spearman_D_p_vs_axis_ratio": rho, "target_met": bool(ip["mean"] > TARGET and ip["lo"] > 0),
        "outcome": label,
        "seconds_per_fit_mean": float(np.mean([r["seconds"] for r in rows])),
        "train_psnr_mean": {f"{k}_{int(a)}": float(np.mean([r["train_psnr"] for r in rows if r["kind"] == k and r["angle"] == a]))
                            for k, a in [("posenc", 0.0), ("posenc", 45.0), ("gaussian", 0.0), ("gaussian", 45.0)]},
    }
    path = os.path.join(PKG, "results", f"extension-{run_name}-analysis.json")
    with open(path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "primary")
