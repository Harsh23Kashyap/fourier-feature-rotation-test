# scripts

- `baseline_dev.py`: the reduced baseline on development (train) images 0 and 1.
- `power_dev.py`: the development estimate of the standard deviation of D_p and D_g on train images 0 to 3.
- `run_extension.py <run-name>`: the sealed extension, 4 conditions on test images 0 to 11, written to `results/runs/<run-name>/`. Refuses to start without results/freeze.json, a baseline clearance and the expected dataset hash.
- `analyze_extension.py <run-name>`: means, paired t intervals, sign counts and Spearman, written to `results/extension-<run-name>-analysis.json`.
- `receipt_run.py <receipt path> <timeout s> -- <cmd...>`: runs one command under the toolkit's receipt wrapper and writes a gzip receipt.

All need `environment/.venv` and the dataset described in `environment/README.md`.
