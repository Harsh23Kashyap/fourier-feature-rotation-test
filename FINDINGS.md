# Findings

Question: does positional encoding, whose frequencies lie only on the two image axes, fit Natural images better than the same frequency set rotated by 45 degrees? Setting from Tancik et al. 2020 (https://arxiv.org/abs/2006.10739), scaled down to fit a CPU: 128 x 128 center crops, 64 x 64 training grid, 400 steps, one seed.

## Primary result (actual local execution)

The result is inconclusive. On 12 test images, axis-aligned positional encoding scored a mean of 0.21 dB lower test PSNR than its 45 degree rotation (D_p = -0.21 dB, 95% interval -0.52 to +0.11 dB). D_p was positive on 5 of 12 images and negative on 7 of 12; a directional claim needed 9 of 12 with the same sign. The protocol's target for "supported" (mean above +0.3 dB, interval above 0) was missed.

## Control beside it

Rotating isotropic Gaussian features by the same 45 degrees moved test PSNR by a mean of -0.11 dB (95% interval -0.55 to +0.33 dB). That interval leaves the plus or minus 0.3 dB margin, so a rotation of a frequency set with no preferred direction already moves PSNR about as much as the effect under test. The protocol labels this outcome confounded. The difference D_p minus D_g was -0.09 dB (95% interval -0.60 to +0.41 dB).

## Secondary measures

- Spearman correlation between D_p and each image's ratio of axis to diagonal spectral energy: 0.27 over 12 images.
- Mean train PSNR: positional encoding 37.21 dB at 0 degrees and 37.90 dB at 45 degrees; Gaussian 32.90 dB at 0 degrees and 32.84 dB at 45 degrees.
- 48 of 48 fits completed in 328 s, about 6.8 s per fit.

## What failed

- Precision. The observed standard deviations (D_p 0.49 dB, D_g 0.69 dB) were 2 to 3 times the development estimates (0.17 and 0.22 dB). The planned 95% interval half-width of 0.14 dB became 0.31 dB, above the 0.15 dB precision floor, so this run cannot tell a small effect from zero.
- Baseline margin. Before the extension, the paper's ordering (no mapping below positional encoding below Gaussian) held on 2 of 2 development images, but the 3 dB margin over no mapping held on only 1 of 2 (1.40 and 1.19 dB on the second image). An amendment written by the experimenter, without an orchestrator acceptance, let the sealed extension run with no change to code, data or settings. No mapping is not a condition in the extension.

## Checks on the result

- Separately implemented local validation: a standard-library validator recomputed every reported statistic from the raw rows and passed 26 of 26 checks; it rejected 7 of 7 planted corruptions.
- Clean rerun: all 48 fits rerun in a new directory matched, with a maximum test PSNR difference of 0.0 dB against a 0.05 dB tolerance and the same outcome label. Existing bytecode caches were not deleted, so a cached compiled file may have been read.

## Limits

- This is a reduced setting, not the paper's: 128 pixel crops instead of 512, 400 steps instead of 2000, and scales converted from the paper's values rather than re-swept (Gaussian sigma 2.5, positional encoding scale 4).
- One seed (0) for both the network and the frequency samples, so seed variance is not separated from the rotation effect.
- 12 of the 16 Natural test images; the other 4 were held back unused.
- The difference from the paper is one of setup. The paper does not report a rotation test, and nothing here bears on its full-size results.

## Unrun

- More seeds, which would separate frequency-sample noise from the rotation effect.
- A sigma and scale re-sweep at the 128 pixel crop.
- The full 512 x 512, 2000 step setting.
- The basic mapping and the Text image set.
- The DIV2K terms of use have not been read.
