# Baseline fidelity

Written 2026-12-06 before the baseline ran. The authors release code and data but no trained outputs, logs or checkpoints for the 2D image task, so this is the smallest local baseline that can show the reported ordering, on a development slice only.

## Reported

Paper Table 1 (page 8) and Table 3 (appendix), Natural images, mean test PSNR over 16 images: no mapping 19.32 dB, basic 21.71 dB, positional encoding 24.95 dB, Gaussian 25.57 dB. Setting: 512 x 512 images, train on the 256 x 256 even subgrid, test on the offset odd subgrid, 4-layer 256-wide ReLU MLP, 256 frequencies, Adam, 2000 full-batch steps, Gaussian sigma 10, positional encoding scale 6, learning rate 1e-2 for no mapping and 1e-3 for the Fourier mappings.

## Ours

- Development slice: images 0 and 1 of `train_data` in `data_div2k.npz` (the paper's scale-sweep half, not the 16 reporting images).
- Center 128 x 128 crop of each 512 x 512 image, train on the 64 x 64 even subgrid, test on the 64 x 64 odd subgrid. Measured cost at a 256 crop was 0.66 s per step on this CPU, about 22 minutes per fit at 2000 steps, which does not fit; a 128 crop measured 0.12 s per step.
- 400 steps instead of 2000.
- Scales converted to the crop's unit domain without a new sweep: Gaussian sigma 10 x 128/512 = 2.5; positional encoding keeps the code's form 2^linspace(0, s, 128) - 1 per axis with s = 4 (top frequency 15 cycles per crop, the paper's 63 cycles per 512 pixels scaled by 1/4).
- Mappings: no mapping, positional encoding, Gaussian. Basic is skipped for time.
- Same architecture, optimizer, learning rates and PSNR definition as the paper. Seed 0 for network init and for B.

## Tolerance

Absolute PSNR is not compared, because resolution, crop content and steps differ. The baseline passes if, on each of the 2 development images: Gaussian test PSNR exceeds no mapping by at least 3 dB, positional encoding exceeds no mapping by at least 3 dB, and Gaussian and positional encoding differ by less than 2 dB (paper gap 0.62 dB). Any other outcome is a discrepancy that is recorded and blocks the extension until the setting is changed by amendment.

## Verdict

Run 2026-12-06 (actual local execution), receipt `results/baseline/receipt-dev-baseline.json.gz`, rows in `results/baseline/dev_baseline.jsonl`, 122 s for 6 fits.

| Dev image | No mapping | Positional enc. | Gaussian | Gaussian minus none | Posenc minus none | Gaussian minus posenc |
|---|---|---|---|---|---|---|
| train 0 | 15.37 dB | 23.65 dB | 24.14 dB | 8.77 dB | 8.28 dB | 0.49 dB |
| train 1 | 27.19 dB | 28.38 dB | 28.59 dB | 1.40 dB | 1.19 dB | 0.21 dB |

- The paper's ordering (none below positional encoding below Gaussian) holds on 2 of 2 images.
- The Gaussian and positional encoding gap is under 2 dB on 2 of 2 images, as the tolerance required.
- The 3 dB gap over no mapping holds on image 0 and fails on image 1 (1.40 and 1.19 dB). Image 1's center crop is smooth enough that no mapping already reaches 27.19 dB.

Verdict: outside tolerance on 1 of 2 development images. By the rule stated above, the extension does not run until an amendment changes the setting or the orchestrator accepts the discrepancy. The likely cause is crop content at 128 pixels, not the pipeline, since image 0 reproduces the paper's gap at a larger size (8.77 dB against the paper's 6.25 dB mean); this cause is not tested.
