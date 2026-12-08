"""Check an exported image comparison against the bundled data.json. Usage: python3 tools/check_export.py <export.json> [data.json]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("test_psnr", "D_p", "D_g", "axis_ratio")


def check(export_path, data_path):
    exp = json.load(open(export_path))
    data = json.load(open(data_path))
    problems = []
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data.get(key):
            problems.append(f"{key} does not match the bundled data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in the bundled claims")
    by_id = {img["image"]: img for img in data["images"]}
    cases = exp.get("images", [])
    if not 1 <= len(cases) <= 2:
        problems.append("an export holds one or two images")
    for case in cases:
        src = by_id.get(case.get("image"))
        if src is None:
            problems.append(f"image {case.get('image')} is not a test image in the data")
            continue
        for f in FIELDS:
            if case.get(f) != src[f]:
                problems.append(f"image {case['image']}: {f} differs from the data")
    return problems


if __name__ == "__main__":
    data_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "public", "data.json")
    found = check(sys.argv[1], data_path)
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
