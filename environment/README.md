# Environment

Setup on a fresh macOS or Linux machine with uv installed (tested with uv 0.11.31 on macOS arm64, CPU only):

```
cd environment
uv sync --frozen
```

This creates `environment/.venv` with Python 3.12, numpy 2.1.3, torch 2.5.1 (CPU) and pytest 8.3.4, pinned in `uv.lock`. The `.venv` folder is local and not part of the package.

Data: download `data_div2k.npz` (25,166,348 bytes) from https://drive.google.com/uc?export=download&id=1TtwlEDArhOMoH18aUyjIMSZ3WODFmUab into `../../cache/datasets/fourfeat/` relative to the package, then check its sha256 is `f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841`. It holds two uint8 arrays, `train_data` and `test_data`, each 16 x 512 x 512 x 3, and loads with `allow_pickle=False`. The runners refuse to start if the hash differs.

Tests: `environment/.venv/bin/python -m pytest tests -q` from the package root.
