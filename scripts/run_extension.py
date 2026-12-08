"""Sealed extension runner: positional encoding and Gaussian features at 0 and 45 degrees on the test split."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import fourfeat as ff  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "fourfeat", "data_div2k.npz")
COHORT = list(range(12))
CONDITIONS = [("posenc", 4.0, 0.0), ("posenc", 4.0, 45.0), ("gaussian", 2.5, 0.0), ("gaussian", 2.5, 45.0)]
STEPS, CROP, LR, SEED = 400, 128, 1e-3, 0


def axis_energy_ratio(img_u8, crop=CROP, half_width_deg=10.0):
    """Mechanism check: spectral energy in wedges around the axes divided by energy in wedges around the diagonals."""
    import numpy as np
    h, w, _ = img_u8.shape
    top, left = (h - crop) // 2, (w - crop) // 2
    g = img_u8[top:top + crop, left:left + crop].astype(np.float64).mean(-1)
    p = np.abs(np.fft.fftshift(np.fft.fft2(g - g.mean()))) ** 2
    k = np.arange(crop) - crop // 2
    ky, kx = np.meshgrid(k, k, indexing="ij")
    ang = np.degrees(np.arctan2(ky, kx)) % 90.0
    ring = (np.hypot(kx, ky) >= 2) & (np.hypot(kx, ky) <= crop // 2)
    axis = ring & ((ang <= half_width_deg) | (ang >= 90.0 - half_width_deg))
    diag = ring & (np.abs(ang - 45.0) <= half_width_deg)
    return float(p[axis].sum() / p[diag].sum())


def seal_problems(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal"]
    return integrity.check_seal(pkg)


def baseline_cleared(pkg):
    path = os.path.join(pkg, "results", "baseline-decision.json")
    if os.path.exists(os.path.join(pkg, "AMENDMENT-1.md")):
        return True
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f).get("accepted") is True
    return False


def open_output(path):
    return integrity.open_new(path)


def main(run_name):
    problems = seal_problems(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if not baseline_cleared(PKG):
        sys.exit("baseline discrepancy not cleared: needs AMENDMENT-1.md or results/baseline-decision.json")
    if integrity.sha256_file(DATA) != ff.DATA_SHA256:
        sys.exit("data hash mismatch")
    images = ff.load_split(DATA, "test")
    run_dir = os.path.join(PKG, "results", "runs", run_name)
    with open_output(os.path.join(run_dir, "mechanism.json")) as f:
        json.dump({str(i): axis_energy_ratio(images[i]) for i in COHORT}, f, indent=1)
    with open_output(os.path.join(run_dir, "rows.jsonl")) as f:
        for i in COHORT:
            for kind, scale, angle in CONDITIONS:
                t = time.time()
                r = ff.fit(images[i], kind, scale, LR, steps=STEPS, crop=CROP, seed=SEED, angle_deg=angle)
                rec = {"split": "test", "image": i, "kind": kind, "scale": scale, "angle": angle,
                       "seconds": round(time.time() - t, 1), **r}
                f.write(json.dumps(rec) + "\n")
                f.flush()
                integrity.append_progress(os.path.join(run_dir, "progress.jsonl"), {"image": i, "kind": kind, "angle": angle})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "primary")
