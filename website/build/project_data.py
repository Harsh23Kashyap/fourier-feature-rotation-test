"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def project_images():
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "runs", "primary", "rows.jsonl")) if line.strip()]
    ratio = json.load(open(os.path.join(PKG, "results", "runs", "primary", "mechanism.json")))
    analysis = json.load(open(os.path.join(PKG, "results", "extension-primary-analysis.json")))
    images = []
    for i in sorted({r["image"] for r in rows if r["split"] == "test"}):
        cell = {f"{r['kind']}_{int(r['angle'])}": round(r["test_psnr"], 2) for r in rows if r["split"] == "test" and r["image"] == i}
        images.append({"image": i, "test_psnr": cell, "D_p": analysis["D_p_per_image"][i], "D_g": analysis["D_g_per_image"][i],
                       "axis_ratio": round(ratio[str(i)], 2)})
    assert len(images) == analysis["n_images"] == 12
    return images


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["images"] = project_images()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
