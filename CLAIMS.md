# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointer. Machine copy: claims.json.

## C1
- Text: On 12 test images, axis-aligned positional encoding scored a mean of 0.21 dB lower test PSNR than its 45 degree rotation (95% interval -0.52 to +0.11 dB), so the result is inconclusive.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/D_p/mean, results/extension-primary-analysis.json#/D_p/lo, results/extension-primary-analysis.json#/D_p/hi, results/extension-primary-analysis.json#/n_images, results/extension-primary-analysis.json#/outcome

## C2
- Text: D_p was positive on 5 of 12 images and negative on 7 of 12; a directional claim needed 9 of 12.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/sign_positive, results/extension-primary-analysis.json#/sign_negative, results/extension-primary-analysis.json#/sign_floor_met, PROTOCOL.md

## C3
- Text: Rotating Gaussian features by 45 degrees moved test PSNR by a mean of -0.11 dB (95% interval -0.55 to +0.33 dB), which leaves the plus or minus 0.3 dB margin, so the outcome is confounded.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/D_g/mean, results/extension-primary-analysis.json#/D_g/lo, results/extension-primary-analysis.json#/D_g/hi, PROTOCOL.md

## C4
- Text: D_p minus D_g was -0.09 dB (95% interval -0.60 to +0.41 dB).
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/D_p_minus_D_g/mean, results/extension-primary-analysis.json#/D_p_minus_D_g/lo, results/extension-primary-analysis.json#/D_p_minus_D_g/hi

## C5
- Text: The target for supported (mean above +0.3 dB, interval above 0) was missed.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/target_met, PROTOCOL.md

## C6
- Text: Spearman correlation between D_p and the axis to diagonal spectral energy ratio: 0.27 over 12 images.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/spearman_D_p_vs_axis_ratio, results/runs/primary/mechanism.json

## C7
- Text: Mean train PSNR: positional encoding 37.21 dB at 0 degrees and 37.90 dB at 45 degrees; Gaussian 32.90 dB at 0 degrees and 32.84 dB at 45 degrees.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/train_psnr_mean

## C8
- Text: 48 of 48 fits completed in 328 s, about 6.8 s per fit.
- Label: actual local execution
- Evidence: results/extension-run.json, results/extension-primary-analysis.json#/seconds_per_fit_mean

## C9
- Text: Observed standard deviations (D_p 0.49 dB, D_g 0.69 dB) were 2 to 3 times the development estimates (0.17 and 0.22 dB); the planned 0.14 dB interval half-width became 0.31 dB, above the 0.15 dB precision floor.
- Label: actual local execution
- Evidence: results/extension-primary-analysis.json#/D_p/sd, results/extension-primary-analysis.json#/D_g/sd, PROTOCOL.md

## C10
- Text: The paper's ordering held on 2 of 2 development images, but the 3 dB margin over no mapping held on 1 of 2 (1.40 and 1.19 dB on the second).
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline/dev_baseline.jsonl

## C11
- Text: A separate validator recomputed every statistic from the raw rows, passed 26 of 26 checks and rejected 7 of 7 planted corruptions.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C12
- Text: A clean rerun of all 48 fits matched, with a maximum test PSNR difference of 0.0 dB against a 0.05 dB tolerance.
- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/reported_not_gated/max_abs_test_psnr_diff_db, results/rerun.json#/tolerances

## C13
- Text: Reduced setting: 128 pixel crops instead of 512, 400 steps instead of 2000, Gaussian sigma 2.5 and positional encoding scale 4, one seed, 12 of 16 test images.
- Label: locally frozen
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md

## C15
- Text: Unrun: more seeds, a scale re-sweep at the 128 pixel crop, the full 512 x 512 2000 step setting, the basic mapping and the Text set.
- Label: unrun
- Evidence: PROTOCOL.md
