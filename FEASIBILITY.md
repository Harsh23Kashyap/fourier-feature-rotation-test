# Feasibility

Checked 2026-12-06 on the local CPU laptop (macOS arm64, 10 torch threads reported).

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 from uv.
- numpy 2.1.3, torch 2.5.1 CPU, pytest 8.3.4; lockfile `environment/uv.lock`.
- Install commands used: `uv lock` and `uv sync` in `environment/`, with the shared uv cache. Both finished in under 3 seconds because the wheels were already cached.

## Inputs

| Input | Source | sha256 |
|---|---|---|
| `data_div2k.npz` (Natural set, 2 x 16 images, 512 x 512 x 3 uint8) | Google Drive id 1TtwlEDArhOMoH18aUyjIMSZ3WODFmUab, linked from the paper's notebook at commit 9c110c31ce3794222fff408ac27bbf74d8fe8993 | f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841 |

The npz holds plain `.npy` members (`train_data.npy`, `test_data.npy`, dtype `|u1`), checked by reading the zip headers; no pickle is loaded. The upstream notebook is not copied; `src/fourfeat.py` reimplements the training loop in torch from the paper and the notebook's method.

## Preflight

- Timing, 20 Adam steps, Gaussian mapping, paper architecture: 0.66 s per step on a 256 x 256 crop (128 x 128 training grid) and 0.12 s per step on a 128 x 128 crop (64 x 64 grid), measured while other jobs shared the machine. Inside the heavy slot the 128 crop ran 400 steps in 12 to 18 s per fit.
- Chosen scale: 128 x 128 crop, 400 steps, about 16 s per fit, so 4 fits on each of 16 images take about 18 minutes.
- DIV2K terms of use: not read this stage. No images or reconstructions are published until they are.

## Not feasible here

The 512 x 512 full-resolution table at 2000 steps (estimated 22 minutes per fit from the 0.66 s per step timing at half that resolution, so longer at full size), the Text set, and the 3D tasks.
