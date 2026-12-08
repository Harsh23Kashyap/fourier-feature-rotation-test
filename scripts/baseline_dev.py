"""Development-slice baseline: no mapping, positional encoding and Gaussian on 2 sweep-half images."""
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
SETTINGS = [("none", 0.0, 1e-2), ("posenc", 4.0, 1e-3), ("gaussian", 2.5, 1e-3)]


def main():
    assert integrity.sha256_file(DATA) == ff.DATA_SHA256
    images = ff.load_split(DATA, "train")[:2]
    out = os.path.join(PKG, "results", "baseline", "dev_baseline.jsonl")
    with integrity.open_new(out) as f:
        for i, img in enumerate(images):
            for kind, scale, lr in SETTINGS:
                t = time.time()
                r = ff.fit(img, kind, scale, lr, steps=400, crop=128)
                rec = {"split": "train", "image": i, "kind": kind, "scale": scale, "lr": lr, "steps": 400,
                       "crop": 128, "seconds": round(time.time() - t, 1), **r}
                f.write(json.dumps(rec) + "\n")
                f.flush()
                print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
