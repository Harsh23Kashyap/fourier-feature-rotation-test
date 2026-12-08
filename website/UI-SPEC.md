# UI spec

## Audience and job

A reader who knows coordinate networks (a professor, a graphics student) opens the page to learn two things in under a minute: what Tancik et al. 2020 showed about Fourier feature mappings, and what happened when we rotated the positional encoding frequency set by 45 degrees in a reduced setting. They then pick a test image, read its four fits, compare it with a second image and export the pair.

## Visual direction from the research object

The object is a frequency set. Positional encoding puts every frequency on the two image axes, so drawn in the frequency plane it is a cross. Rotating it by 45 degrees turns the cross into an X. Gaussian features are a round cloud with no preferred direction. The page borrows the look of a printed optics plate: warm paper, one deep ink blue, thin rules, figures set in a mono face. The cross and the X are the one bright element.

## Type pairing

- Headings: Didot (system stack: Didot, "Bodoni 72", Georgia, serif), weight 400, sizes 2.4rem, 1.6rem, 1.2rem.
- Text and controls: Avenir Next (system stack: "Avenir Next", Avenir, "Segoe UI", sans-serif), 1rem at 1.55 line height, weights 400 and 500.
- Figures and image ids: SF Mono (system stack: "SF Mono", Menlo, ui-monospace, monospace), tabular figures.

## Palette with contrast

Checked in palette.json (all text pairs at least 4.5:1, marks at least 3:1).

| Role | Light | Dark |
|---|---|---|
| page | #F6F4EE | #15161A |
| card | #FFFFFF | #1E2026 |
| text | #1C1B18 (15.66:1) | #ECEAE3 (15.02:1) |
| muted text | #5B584F (6.46:1) | #A9A59A (7.35:1) |
| accent (positional encoding, links, primary button) | #0A2F84 (10.89:1) | #9DB2F2 (8.68:1) |
| control marks (Gaussian) | #7A756A (4.17:1, marks only) | #8C877C (5.06:1, marks only) |
| hairline | text at 12% opacity | text at 14% opacity |

The accent is used for the positional encoding series and the one primary action. The Gaussian control is neutral grey, so the eye goes to the series under test.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Cards pad 24. Gaps inside a group 8 to 12, between groups 32 to 48. Content column max 72rem.

## Layout archetype

Frequency-plate split. First screen: question, finding with its denominator and the control result on the left; the saved test image's frequency plate on the right, with one action that jumps to the image bench. Then the paper half beside our half, each under a heading that names its setting. Then one measured chart. Then the image bench. Then closed disclosures for methods, limits, evidence and sources. Everything stacks into one column under 52rem and at 200% text.

## Signature visualisation

The frequency plate: an SVG of the frequency plane with the 0 degree positional encoding set as dots on the two axes and the 45 degree set as dots on the diagonals, drawn from the method's own rule (2^linspace(0, 4, 128) minus 1 per axis, so the dots crowd near the centre). A shaded sector behind the cross widens with the chosen image's axis to diagonal spectral energy ratio, read from mechanism.json. The plate carries no numbers; the ratio is printed beside it.

## The measured chart

One paired-difference dot chart: one row per test image (12 rows), D_p (positional encoding at 0 minus at 45 degrees) as an accent dot and D_g (the Gaussian control) as a grey ring, with a shaded band for the plus or minus 0.3 dB control margin and a zero rule. Labels only at 0 and plus or minus 0.3. The selected bench image's row is outlined.

## Data rule

Every number in the static page text comes from claims.json display_values. The image bench shows per-image test PSNR and per-image differences read from public/data.json, which build/project_data.py copies from results/runs/primary/rows.jsonl, results/extension-primary-analysis.json and results/runs/primary/mechanism.json only after checking that results/extension-validation.json passed and its input hashes match; build/check_projection.py compares every projected field back. No images from the dataset are shown: the DIV2K terms have not been read.

## Control states

Buttons and list items: 44px minimum height; rest (hairline border), hover (card surface step), focus (2px accent outline with 2px offset), pressed (accent fill or aria-pressed with a left accent rule), disabled (muted text, no pointer). Loading shows "Loading saved results" with aria-busy; an error shows a plain explanation and a Retry button.

## Motion

One user-started walk through the 12 images on the bench (Play, Pause), 900 ms per image, stops at the last image, pauses on hidden tabs. Under prefers-reduced-motion the Play button is hidden and the bench shows the last state on request. No other motion beyond a 120 ms colour change on hover.

## Copy tone

Plain, specific, numbers with denominators, sentence case, no exclamation marks. Headings name their setting ("Paper: 512 pixel images, 2000 steps", "Ours: 128 pixel crops, 400 steps, 12 test images").

## References used

1. Tancik et al. 2020, Figure 2 and the appendix frequency plots: the idea of drawing the mapping in the frequency plane as dots set the signature.
2. Printed optics plates in old physics texts: warm paper, one ink, thin rules; set the palette and hairlines.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one bright element, neutral chrome, no uppercase tracked labels; set the restraint of the chrome.
4. Cleveland dot plots: one row per case with two marks set the measured chart over bars.
