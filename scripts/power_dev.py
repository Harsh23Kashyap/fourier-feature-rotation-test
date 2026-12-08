"""Discriminating-power check on the development slice (train split images 0 to 3), run before the seal."""
import json
import os
import statistics
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import fourfeat as ff  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "fourfeat", "data_div2k.npz")
CONDITIONS = [("posenc", 4.0, 0.0), ("posenc", 4.0, 45.0), ("gaussian", 2.5, 0.0), ("gaussian", 2.5, 45.0)]


def main():
    assert integrity.sha256_file(DATA) == ff.DATA_SHA256
    images = ff.load_split(DATA, "train")[:4]
    out = os.path.join(PKG, "results", "dev", "power_dev.jsonl")
    rows = []
    with integrity.open_new(out) as f:
        for i, img in enumerate(images):
            for kind, scale, angle in CONDITIONS:
                t = time.time()
                r = ff.fit(img, kind, scale, 1e-3, steps=400, crop=128, angle_deg=angle)
                rec = {"split": "train", "image": i, "kind": kind, "scale": scale, "angle": angle,
                       "seconds": round(time.time() - t, 1), **r}
                rows.append(rec)
                f.write(json.dumps(rec) + "\n")
                f.flush()
    summary = {}
    for kind in ("posenc", "gaussian"):
        d = [next(r["test_psnr"] for r in rows if r["image"] == i and r["kind"] == kind and r["angle"] == 0.0)
             - next(r["test_psnr"] for r in rows if r["image"] == i and r["kind"] == kind and r["angle"] == 45.0)
             for i in range(len(images))]
        summary[kind] = {"diffs_0_minus_45": d, "mean": statistics.mean(d), "sd": statistics.stdev(d)}
    with integrity.open_new(os.path.join(PKG, "results", "dev", "power_dev_summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
