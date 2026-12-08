# Paper selection

Checked 2026-12-06. Speed rule for this package: at most 2 candidates, take the first that passes the feasibility gate. Candidates come from the selected-publications list on the official EECS faculty page (https://www2.eecs.berkeley.edu/Faculty/Homepages/yirenng.html). No paper was named or offered by the professor.

Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment plus its clean rerun under about 30 minutes at a scale where the effect still shows.

## Candidate 1: Novel color via stimulation of individual photoreceptors at population scale

- Venue and year: Science Advances, vol. 11, no. 16, April 2025.
- Authors: J. Fong, H. Doyle, C. Wang, A. Boehm, S. R. Herbeck, V. Pandiyan, B. Schmidt, P. Tiruveedhula, J. E. Vanston, W. S. Tuten, R. Sabesan, A. Roorda, R. Ng. Ng is last author; Fong and Doyle are listed as his PhD students on the official page.
- Open access, code and data: not checked. The gate fails on the first criterion below, so checking further would spend time with no effect on the choice.
- Feasibility gate: fails. The primary result (the "Oz" display producing a color outside the natural gamut) needs adaptive-optics retinal imaging, cone-by-cone laser stimulation and human observers. None of that runs on a laptop, and a numpy model of the cone-response geometry would not test the paper's claim, which is perceptual.
- Substance scores: not scored (gate failed).

## Candidate 2: Fourier Features Let Networks Learn High Frequency Functions in Low Dimensional Domains

- Venue and year: NeurIPS 2020. Open-access preprint arXiv:2006.10739v1 (https://arxiv.org/abs/2006.10739); arXiv shows no v2 (abs/2006.10739v2 returns 404, checked 2026-12-06).
- Authors and position: Matthew Tancik, Pratul P. Srinivasan, Ben Mildenhall (equal contribution), Sara Fridovich-Keil, Nithin Raghavan, Utkarsh Singhal, Ravi Ramamoorthi, Jonathan T. Barron, Ren Ng. Ng is last author with affiliation UC Berkeley (paper page 1). Tancik, Mildenhall and Srinivasan are listed as his alumni on the official page.
- Code: https://github.com/tancik/fourier-feature-networks at commit 9c110c31ce3794222fff408ac27bbf74d8fe8993. License: MIT (LICENSE file read: "MIT License, Copyright (c) 2020 Matthew Tancik"). Code is Jupyter notebooks in JAX; the experiment reimplements in a few dozen lines of numpy or PyTorch CPU, both pip installable.
- Data: the 2D image notebook downloads `data_div2k.npz` (Google Drive id 1TtwlEDArhOMoH18aUyjIMSZ3WODFmUab; a test request returned HTTP 200 and 25,166,348 bytes) and `data_2d_text.npz`. The npz files carry no license file. The Natural set is center crops of DIV2K (Agustsson and Timofte, CVPR Workshops 2017); the DIV2K terms of use were not read this stage and must be checked before any public release of images. Text images are synthetic and could be regenerated locally if the text npz turns out to be unusable.
- Feasibility gate: passes at reduced scale.
  - Authorship: verified (above).
  - Access: open arXiv PDF.
  - Artifact: MIT code, notebook read for the 2D image path.
  - Data: public download, 25 MB for Natural.
  - Compute fit: paper setting is a 4-layer, 256-channel ReLU MLP trained for 2000 Adam steps on a 256 x 256 grid per image, 10 seconds per image on a K80 or RTX 2080 Ti GPU (paper Appendix E). Conservative CPU estimate: about 50 GFLOP per full-batch step, so roughly 0.1 to 0.3 s per step, about 5 to 10 minutes per image per mapping at full scale. That does not fit 4 mappings x 16 images.
  - Scale: at a 128 x 128 training grid, 4 to 6 images and 1000 to 2000 steps, 4 mappings fit in about 10 to 15 minutes. The effect in Table 1 is a 6 dB (Natural) to 12 dB (Text) gap between no mapping and Gaussian features, large enough that it should still show at this scale. This is an estimate, not a measured timing; the baseline stage must time one image before committing.
- Substance scores:
  - Scientific value 26/30: the analysis (Fourier features make the NTK stationary with tunable bandwidth) explains why positional encoding works in NeRF and later coordinate networks.
  - Centrality 20/25: a follow-up to NeRF from his group, listed among his selected publications; not his current color-vision focus.
  - Headroom 15/20: the scale sweep, the frequency-distribution claim and the axis-aligned bias of positional encoding all leave testable questions at laptop scale.
  - Scale invariance 12/15: the 2D image task is small by construction; the gap between mappings should survive downscaling, but the best scale sigma depends on resolution.
  - Application and fit 8/10: image regression and inverse problems fit Harsh's imaging interest; the field hint preferred light fields or color science, which no candidate here could meet.
  - Total: 81/100.

## Chosen paper

Chosen paper: Fourier Features Let Networks Learn High Frequency Functions in Low Dimensional Domains (NeurIPS 2020). Reproduction target: the 2D image regression rows of Table 1 (Table 3 in the appendix), comparing no mapping, basic, positional encoding and Gaussian Fourier features on test PSNR, at reduced scale on CPU.

Why it won: candidate 1 fails the gate on hardware and human observers; candidate 2 is the first that passes, with MIT code, a 25 MB public dataset and a small MLP experiment.
