# Gap

## Demonstrated

Tancik et al. (NeurIPS 2020, arXiv 2006.10739v1) show that passing pixel coordinates through a Fourier feature mapping lets a ReLU MLP fit high-frequency image content that it otherwise learns very slowly. On 16 Natural images (center crops of DIV2K) the mean test PSNR rises from 19.32 dB with no mapping to 24.95 dB with axis-aligned positional encoding and 25.57 dB with isotropic Gaussian features (Table 1, Table 3). The explanation is the neural tangent kernel: the mapping makes the composed kernel stationary with a bandwidth set by the frequency scale. Assumptions: a fixed 512 x 512 resolution, scales tuned on a separate 16-image half, one seed, 2000 full-batch Adam steps.

## Reproducible here

The 2D image regression comparison, at reduced scale: 128 x 128 center crops, a 64 x 64 training grid, 400 steps, the paper's architecture and learning rates, on CPU. A full 256 x 256 training grid measured 0.66 s per step here (about 22 minutes per fit at 2000 steps), so the full table does not fit the time box. Nothing about the NeRF or 3D tasks is attempted.

## Weakness

- The paper says positional encoding has only on-axis frequencies and is therefore biased toward axis-aligned content (Section 6.1, Appendix A.5, Figure 11), but it shows this only on a synthetic 1D-style example. Whether the axis bias helps or hurts on the Natural image set is not measured.
- Gaussian beats positional encoding on Natural by 0.62 dB, less than either standard deviation (3.72 and 4.19 dB), with no paired test, so the ordering of the two Fourier mappings on Natural images is not established.
- One seed for the frequencies and the network; no variance from B is reported.

## Prior work

The paper itself raises the axis-alignment point qualitatively. Later work on positional encodings in coordinate networks exists (for example SIREN, Sitzmann et al. 2020, read only as cited in the paper); no search for later work testing rotated encodings on natural images was done at quick depth, so novelty is not claimed.

## Outcomes

- Useful: a paired, pre-registered measurement of how much positional encoding depends on the orientation of its frequency set on natural images, with an isotropic control that should not depend on orientation.
- Tie: the orientation difference sits inside the pre-registered equivalence margin, which would mean the axis bias does not matter for this image set at this scale.
- Failure: the baseline ordering does not reproduce at reduced scale, or the control moves as much as the treatment, so orientation cannot be separated from frequency-sample noise.
