# Unslop review

Checklist: the signs list from unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: desktop home (1440 wide), tablet at 200% text, phone at 250% text (3 of the 13 screenshots QA wrote).

## Found and fixed

- Chart labels rendered at about twice the body size on desktop, because the chart scaled its view box to the full column width. The chart is now capped at 46rem and its labels sit at the body's caption size.
- The frequency plate's shaded sector covered nearly the whole disc for an axis-heavy image, so it read as a flat blob. The axis sectors now open to at most 30 degrees each side of an axis, leaving the diagonals clear, and the frequency dots are drawn at every fourth frequency so they read as dots instead of a solid line.
- Label and value rows collapsed into a narrow value column at 200% text on the tablet. They now wrap as one row per fact, label first.
- The question heading broke a word mid-letter at 250% text on the phone. The heading is smaller under 52rem.
- The loading line disappeared on load and shifted the page (Lighthouse layout shift 0.29 on mobile). It now sits out of the flow at the top right, and the page content is laid out before the data arrives.

## Checked and absent

- Surfaces and colour: no gradients, glows, blobs or glass. One neutral paper surface, one ink accent used for the series under test and the one primary action.
- Type: headings at weight 400; no uppercase tracked labels; figures in one mono face with tabular numbers.
- Icons: none; no emoji.
- Copy: no greeting, no exclamation marks, no hype words; every change has its reference (0 minus 45 degrees, the 0.3 dB margin).
- Components: one chart with two series, one neutral and one accent; no badges or pills.
- Motion: one user-started walk through the images, finite, paused on hidden tabs, hidden under reduced motion.

## Template look

The page is not the default grey and Inter screen: warm paper, a Didot and Avenir Next pairing, and a frequency plate drawn from the method's own frequency rule.
