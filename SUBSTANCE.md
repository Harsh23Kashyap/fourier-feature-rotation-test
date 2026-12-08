# Substance

## What an expert learns

At 128 pixel crops, 400 steps and one seed, rotating either the positional encoding or the Gaussian frequency set by 45 degrees moves Natural image test PSNR by a few tenths of a dB in either direction (D_p -0.21 dB, interval -0.52 to +0.11; control -0.11 dB, interval -0.55 to +0.33; 12 images), so frequency-sample noise is as large as any axis effect in this setting.

## Strongest objection

One seed sets both the network and the frequency samples, and the reduced crop, step count and unswept scales differ from the paper's setting, so the null may reflect the setup (too little high-frequency content at 128 pixels, too few steps) rather than the absence of an axis preference.

## Auditor verdict

Accept. 14 of 14 claims trace to their evidence; the result is stated as inconclusive with the Gaussian control beside it, and the validation (26 of 26 checks) and clean rerun (0.0 dB difference) back the numbers. The objection above is real and stays disclosed: one seed and a reduced setting limit what the null can say. Details in AUDIT.md.
