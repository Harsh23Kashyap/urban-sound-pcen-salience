# Substance

## What an expert learns

On 4368 UrbanSound8K slices, PCEN at librosa defaults feeding the paper's MFCC summary statistics and an RBF SVM lowers accuracy on background and foreground slices by similar amounts (-7.7 and -6.9 points), so in this setup the front end does not explain the background penalty.

## Strongest objection

The test pairs untuned PCEN with a DCT and summary statistics designed for log energies. PCEN's output has a different dynamic range and temporal shape, so the loss may come from that mismatch, or from the default time constant of 0.4 s, rather than from PCEN as a background suppressor. A fair test of the mechanism would tune PCEN on held-out data or feed it to a model that reads the time-frequency map directly. Neither was run.

## Auditor verdict

Accept. All 13 claims trace to saved outputs or the protocol, the primary result has its denominator (1370 background slices) and a control, a separate validator (40 of 40 checks, 5 of 5 planted corruptions rejected) and a clean rerun (131 of 131 fields matched) back it, and the refuted verdict is reported as such. The objection above limits the finding to untuned PCEN feeding MFCC statistics; the page and FINDINGS.md say so, so the package is not thin for what it claims.
