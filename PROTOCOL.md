# Protocol: orientation of the positional encoding frequency set on Natural images

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `prt seal`. The runner also refuses to start until the baseline discrepancy in BASELINE_FIDELITY.md (3 dB margin missed on 1 of 2 development images) is cleared by `AMENDMENT-1.md` or `results/baseline-decision.json` with `"accepted": true`.

## Question

Does positional encoding, whose frequencies lie only on the two coordinate axes, fit Natural images better than the same frequency set rotated by 45 degrees?

## Hypothesis

Axis-aligned positional encoding reaches a higher test PSNR than its 45 degree rotation, because natural image spectra concentrate along the horizontal and vertical axes. Isotropic Gaussian features rotated by 45 degrees change by less, because their frequency set is isotropic in distribution. Paper basis: Tancik et al. 2020, Section 6.1 and Appendix A.5 (https://arxiv.org/abs/2006.10739).

## Data

`data_div2k.npz`, sha256 f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841, `test_data` split (16 Natural images, 512 x 512 x 3 uint8, center crops of DIV2K), the paper's reporting half. Each image is center cropped to 128 x 128; train on the 64 x 64 even subgrid, test on the 64 x 64 odd subgrid.

## Evaluation cohort

Rule fixed now: `test_data` images 0 to 11 in file order (12 of 16). The development slice was `train_data` images 0 to 3, the paper's sweep half; `test_data` has not been loaded before the seal (results/exposure-ledger.md). Images 12 to 15 stay unused.

## Methods

`scripts/run_extension.py` with `src/fourfeat.py`: 4-layer, 256-wide ReLU MLP with sigmoid output, 256 Fourier features, Adam (0.9, 0.999, 1e-8), learning rate 1e-3, 400 full-batch steps, seed 0 for B and for the network. Conditions per image: positional encoding (code form 2^linspace(0, 4, 128) - 1 per axis) at 0 and 45 degrees; Gaussian sigma 2.5 at 0 and 45 degrees. Rotation is applied to B, which equals rotating the input coordinates, so no image is resampled.

Mechanism check: for each cohort image, the runner writes the ratio of grayscale spectral energy within 10 degrees of the axes to energy within 10 degrees of the diagonals (radius 2 to 64 cycles per crop) to `mechanism.json`.

## Control

Gaussian features at 0 and 45 degrees with the same seed, scale, steps and learning rate. Its 0 minus 45 difference measures how much a rotation moves PSNR when the frequency set has no preferred direction, which includes frequency-sample noise.

## Primary endpoint

Mean over the 12 images of the paired difference D_p = PSNR(posenc, 0 degrees) minus PSNR(posenc, 45 degrees), test grid, in dB. Numerical target for "supported": D_p above +0.3 dB with its 95% interval above 0.

## Analysis plan

- Independent unit: the image (12). No clustering beyond the image.
- Development slice (4 images, scripts/power_dev.py): D_p = -0.11, -0.17, +0.12, -0.27 dB (mean -0.11, SD 0.17); Gaussian control mean -0.08, SD 0.22. Taking SD 0.22, a 95% interval half-width of t(11) x 0.22 / sqrt(12) = 0.14 dB, under the 0.15 dB precision floor (half the equivalence margin); 8 images would give 0.18 dB and miss it. Minimum detectable effect at 80% power, two-sided alpha 0.05: about 2.8 x 0.22 / sqrt(12) = 0.18 dB.
- Discordant-pair floor: at least 9 of 12 images must share the sign of D_p for a directional claim.
- Equivalence margin for a tie: plus or minus 0.3 dB, the range of the Gaussian control on the development slice.
- Method: paired t interval on D_p and on the control difference D_g; also the interval of D_p minus D_g. Sign test count reported alongside. Spearman correlation between D_p and the mechanism ratio, reported as secondary.
- Seeds: one seed (0), fixed; seed variance is not measured.
- Outcomes: supported if mean D_p exceeds 0.3 dB, D_p's 95% interval lies above 0, the sign floor is met and D_g's interval sits inside plus or minus 0.3 dB; tie if D_p's interval lies inside plus or minus 0.3 dB; reversed if D_p's interval lies below 0 and mean D_p is below -0.3 dB; inconclusive otherwise, or if D_g's interval leaves the margin (confounded).

## Secondary measures

Train PSNR per condition; mechanism ratio per image and its correlation with D_p; seconds per fit.

## Costs

48 fits at about 16 s each, about 13 minutes on CPU through `prt heavy`; no paid service.

## Rerun tolerance

A clean rerun with the same seed should reproduce each test PSNR within 0.05 dB (CPU float nondeterminism) and the same outcome label.

## Failure handling

A crash or timeout keeps its run directory and receipt; the next attempt uses a new run name. Any change to code, cohort or settings after the seal is an `AMENDMENT-<n>.md` with a new seal record. A data hash mismatch stops the run.

## Validation scope

A separate validator recomputes D_p, D_g, intervals and sign counts from `rows.jsonl` without importing `src/fourfeat.py` or the runner. It does not retrain.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py primary` (blocked on the baseline decision).
- A sigma re-sweep at the 128 crop; scales were converted from the paper's values, not tuned.
- The basic mapping, the Text set, more seeds, and the 512 x 512 setting.
