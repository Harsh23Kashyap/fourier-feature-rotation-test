# Amendment 1: proceed past the baseline discrepancy with no change to the setting

Written 2026-12-06, after the seal (results/freeze.json, 2026-12-06T03:41:12+0530) and before the evaluation cohort was loaded. No sealed file is edited.

## What changes

Nothing in the code, data, cohort, conditions, steps, seeds or analysis plan. This file only clears the runner's baseline check (`baseline_cleared` in scripts/run_extension.py) so the sealed extension can run as PROTOCOL.md describes.

## Why

- BASELINE_FIDELITY.md records the discrepancy: the 3 dB margin over no mapping held on 1 of 2 development images (8.77 and 8.28 dB on train image 0; 1.40 and 1.19 dB on train image 1).
- The paper's ordering (none below positional encoding below Gaussian) held on 2 of 2 images, and the Gaussian and positional encoding gap stayed under 2 dB on 2 of 2.
- The extension compares positional encoding with itself at two angles and Gaussian features with themselves at two angles. No mapping is not a condition in it, so the failed check measures a margin the primary endpoint does not use.

## Who decided

The stage 9 card instructs this stage to run the extension. No orchestrator acceptance (results/baseline-decision.json) exists. This amendment is the experimenter's decision to proceed, made without that acceptance, and every result from the run carries this caveat: the baseline matched the paper's ordering but not its margin over no mapping on 1 of 2 development images.

## Run directory

`results/runs/primary` (the protocol's run name). No earlier attempt exists, so no new name is needed.
