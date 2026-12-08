# Ideas

## Candidates

1. Rotate the positional encoding frequency set by 45 degrees (rotate the input coordinates before encoding, which is exact and needs no image resampling) and compare with the axis-aligned set on the same Natural images. Mechanism: photographs of built and natural scenes carry more spectral energy along the horizontal and vertical axes, and positional encoding only covers those two lines in frequency space. An isotropic Gaussian set rotated by the same angle is the control.
2. Re-sweep the best Gaussian scale at three crop sizes (64, 128, 256) and test whether the best sigma scales in proportion to the number of pixels across the crop. Mechanism: the useful bandwidth is fixed in cycles per pixel, so in unit coordinates it grows with resolution.
3. Paired test of Gaussian against positional encoding on Natural images over several B seeds, to settle the 0.62 dB gap.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the source paper itself: Appendix A.5 and Figure 11 of Tancik et al. 2020 (https://arxiv.org/abs/2006.10739) discuss the axis-aligned bias of positional encoding on a synthetic example but do not measure it on natural images. Candidate 1 may already be done in later work; that is unknown.

## Chosen hypothesis

Candidate 1. On Natural images, positional encoding with axis-aligned frequencies reaches a higher test PSNR than the same encoding rotated by 45 degrees, because natural image spectra concentrate on the axes; Gaussian features rotated by 45 degrees change test PSNR by much less, because their frequency set is isotropic in distribution.

Outcomes that can be told apart:
- Supported: the paired posenc difference (0 degrees minus 45 degrees) is positive and its 95% interval excludes the equivalence margin, while the Gaussian difference is inside the margin.
- Axis bias absent: the posenc difference is inside the margin.
- Reversed: the posenc difference is negative beyond the margin.
- Confounded: the Gaussian control moves by as much as the posenc difference, so orientation is not separable from frequency-sample noise at this cohort size.
