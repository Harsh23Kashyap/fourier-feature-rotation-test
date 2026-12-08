# Axis-aligned frequencies in Fourier feature networks: a rotation test

This project reruns a small piece of Tancik et al. 2020, "Fourier Features Let Networks Learn High Frequency Functions in Low Dimensional Domains" (https://arxiv.org/abs/2006.10739), on a CPU, and adds one test the paper does not report.

## Question

Positional encoding places all of its frequencies on the two image axes. Does it fit Natural images better than the same frequency set rotated by 45 degrees? Isotropic Gaussian features, rotated by the same angle, serve as the control, because a rotation should not change them on average.

## Finding

The result is inconclusive. On 12 test images, axis-aligned positional encoding scored a mean of 0.21 dB lower test PSNR than its 45 degree rotation (95% interval -0.52 to +0.11 dB), positive on 5 of 12 images. The target for a supported effect (mean above +0.3 dB, interval above 0) was missed. The Gaussian control moved by -0.11 dB (95% interval -0.55 to +0.33 dB), which leaves the plus or minus 0.3 dB margin, so the protocol labels the result confounded: rotation noise is about as large as the effect under test. Full numbers are in FINDINGS.md and CLAIMS.md.

## What was done

- Reproduced (reduced setting): the paper's 2D image regression on the Natural set, 128 x 128 center crops, 64 x 64 training grid, 400 steps, one seed. The paper's ordering (no mapping below positional encoding below Gaussian) held on 2 of 2 development images; its margin over no mapping held on 1 of 2 (BASELINE_FIDELITY.md, AMENDMENT-1.md).
- Extended and measured: positional encoding and Gaussian features, each at 0 and 45 degrees, on test images 0 to 11 (48 fits). The protocol was sealed before the run (PROTOCOL.md, results/freeze.json).
- Checked: a separate standard-library validator recomputed every statistic from the raw rows (26 of 26 checks passed, 7 of 7 planted corruptions rejected), and a clean rerun of all 48 fits matched with a maximum test PSNR difference of 0.0 dB.
- The website shows the result, the control, a per-image chart and an image bench with a checked JSON export.

## Layout

- `src/`: the Fourier feature mapping, network and training loop.
- `scripts/`: baseline, power check, the sealed extension runner and its analysis.
- `tests/`: unit tests for `src/`.
- `validate/`: the independent validator and the rerun comparison.
- `results/`: run rows, analysis, validation and rerun records.
- `environment/`: `pyproject.toml` and `uv.lock`.
- `website/`: the static site (Vite and TypeScript).

## Install and run

Python 3.12 with uv (tested on macOS arm64, CPU only):

```
cd environment && uv sync --frozen && cd ..
```

Download `data_div2k.npz` as described in `environment/README.md` and check its sha256 (`f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841`).

- Tests: `environment/.venv/bin/python -m pytest tests -q`
- Extension run (about 6 minutes on one laptop CPU): `environment/.venv/bin/python scripts/run_extension.py <run-name>`
- Analysis of a run: `environment/.venv/bin/python scripts/analyze_extension.py <run-name>` (writes `results/extension-<run-name>-analysis.json`)
- Validator on saved outputs: `python3 -B validate/validate_extension.py primary <output-name>.json`
- Rerun comparison: `python3 -B validate/compare_rerun.py <run-name> <started> <finished> <exit-code>`

The runner refuses to start if the dataset hash differs from PROTOCOL.md.

## Site

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). The build writes `website/dist/`.

## Evidence labels

Each claim in CLAIMS.md carries one label: `actual local execution` (the primary run), `separately implemented local validation` (the validator), `clean rerun` (the rerun), `locally frozen` (the sealed protocol), `locally QA checked` (the site), or `unrun`.

## Limits

- Reduced setting: 128 pixel crops instead of 512, 400 steps instead of 2000, scales converted from the paper (Gaussian sigma 2.5, positional encoding scale 4) and not re-swept.
- One seed for the network and the frequency samples, so seed variance is not separated from the rotation effect.
- 12 of the 16 Natural test images were used; 4 were held back.
- The observed standard deviations were 2 to 3 times the development estimates, so the 95% interval half-width was 0.31 dB, above the planned 0.15 dB floor.
- The DIV2K terms of use have not been read, so no dataset images are published here.

## Licenses and credits

Our code is under the MIT license (LICENSE). The fitting setup follows the authors' notebook at https://github.com/tancik/fourier-feature-networks (MIT); the code here is a fresh implementation. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

## Assistance and affiliation

This work was carried out with AI assistance for code and writing, and every number was produced by the scripts in this repository. It is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
