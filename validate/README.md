# validate

- `validate_extension.py [run] [output-name]`: standard library only, imports nothing from `src/` or `scripts/`. Recomputes every reported statistic from `results/runs/<run>/` and compares it with `results/extension-primary-analysis.json`; also checks cohort, run order, dataset hash and the seal. Writes `results/<output-name>`; the default name overwrites the first validation record, so pass a new name.
- `compare_rerun.py <run> <started> <finished> <exit-code>`: compares a rerun directory with `results/runs/primary` and writes `results/rerun.json`.
