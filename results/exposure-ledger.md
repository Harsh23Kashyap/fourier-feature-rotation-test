# Exposure ledger

Which images each stage has looked at, so the sealed evaluation cohort stays unseen.

| Date | Stage | Split | Images | What was computed |
|---|---|---|---|---|
| 2026-12-06 | preflight timing | train | 0 | 20-step timing at two crop sizes |
| 2026-12-06 | baseline | train | 0, 1 | test PSNR for no mapping, positional encoding, Gaussian |
| 2026-12-06 | power check | train | 0 to 3 | test PSNR for positional encoding and Gaussian at 0 and 45 degrees |
| 2026-12-06 | extension (sealed run, after the seal) | test | 0 to 11 | test PSNR for positional encoding and Gaussian at 0 and 45 degrees; axis energy ratio |

The `test_data` split (16 images) has not been loaded by any script before the seal.
