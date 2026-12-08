# Data and licenses

## Our code and text

MIT license (LICENSE), covering `src/`, `scripts/`, `tests/`, `validate/`, `website/` source and the documents in this repository. No dependency requires a different license.

## Paper

Tancik et al. 2020, "Fourier Features Let Networks Learn High Frequency Functions in Low Dimensional Domains", https://arxiv.org/abs/2006.10739 (v1). Cited, not copied. The PDF is not included. Its arXiv license was not checked.

## Upstream code

https://github.com/tancik/fourier-feature-networks at commit 9c110c31ce3794222fff408ac27bbf74d8fe8993, MIT license (Copyright (c) 2020 Matthew Tancik). Used as the reference for the setup; nothing is copied.

## Dataset

- File: `data_div2k.npz`, 25,166,348 bytes, sha256 `f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841`, from the authors' notebook link (https://drive.google.com/uc?export=download&id=1TtwlEDArhOMoH18aUyjIMSZ3WODFmUab).
- Contents: center crops of DIV2K images (Agustsson and Timofte, CVPR Workshops 2017), two uint8 arrays of 16 x 512 x 512 x 3.
- The npz carries no license file, and the DIV2K terms of use have not been read. The file is not redistributed here, and no dataset image is shown on the site. The site shows derived numbers only (per-image PSNR, D_p, D_g, axis to diagonal energy ratio). Its frequency plate is drawn from the encoding rule, with a shaded sector sized by one image's energy ratio, and contains no image pixels. Read the DIV2K terms before publishing anything more.

## Python dependencies

numpy 2.1.3 (BSD 3-Clause), torch 2.5.1 (BSD 3-Clause style), pytest 8.3.4 (MIT), pinned in `environment/uv.lock`. Installed, not redistributed.

## Site dependencies

Vite (MIT) and TypeScript (Apache 2.0), development dependencies only; `node_modules/` is not published. See THIRD_PARTY_NOTICES.md.
