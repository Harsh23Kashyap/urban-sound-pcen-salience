# Protocol: does PCEN reduce the background penalty on UrbanSound8K?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-05. The sealed files are listed in results/freeze.json. Before the seal, only the development shard train-00011 was opened, and only the log-mel arm ran on it (results/exposure-ledger.md).

## Question

The paper reports SVM accuracy of about 76% on foreground slices against about 53% on background slices (Salamon, Jacoby, Bello 2014, Figure 4). Does replacing log compression with per-channel energy normalization (PCEN) raise accuracy on background slices?

## Hypothesis

PCEN divides each Mel band by a slow running average of that band, which suppresses a stationary noise floor. If the background penalty comes partly from that floor, PCEN raises SVM accuracy on background slices, and the gain there is larger than on foreground slices.

## Data

UrbanSound8K, Hugging Face mirror danavery/urbansound8K at revision 8aa9177a0c5a6949ee4ee4b7fcabb01dfd4ae466 (CC BY-NC 4.0), parquet shards checked against the sha256 values in environment/shards.json. The development shard is train-00011 (546 slices). It is excluded from evaluation.

## Evaluation cohort

The rule is fixed now. Take shards in index order 00000, 00001, ... 00015, skipping 00011, until the cumulative count of background slices (salience 2) reaches 1281. The cohort is every slice in those shards, foreground and background alike, and all of them are used for training inside the cross-validation. If all 15 shards together hold fewer than 1281 background slices, the run uses every shard and the result is labelled underpowered. Shards mix folds, so the cohort keeps the dataset's own 10 folds.

## Methods

- Features: scripts/extract.py and src/us8k.py. Audio is resampled to 44.1 kHz, then a 1024-sample window, hop 512, 40 Mel bands from 0 to 22050 Hz, 25 DCT coefficients, and 11 summary statistics over time (275 dimensions).
- Treatment arm: the Mel magnitude spectrogram is scaled by 2^31 and passed through `librosa.pcen` with library defaults (gain 0.98, bias 2, power 0.5, time constant 0.4 s, eps 1e-6). No parameter is tuned.
- Control arm: the Mel power spectrogram passed through `librosa.power_to_db`.
- Classifier: StandardScaler plus SVC with an RBF kernel, C=1, gamma="scale". Each fold is predicted by a model trained on the other 9 folds of the cohort. Both arms use the same splits.

## Control

Log-mel with the same window, bands, statistics, classifier, splits and seed. It is the paper's own front end and it gets exactly the same tuning budget, which is none.

## Primary endpoint

SVM accuracy on the cohort's background slices, PCEN minus log, in percentage points. Target: at least +3 points, with the 95% cluster-bootstrap interval above zero.

## Analysis plan

- Independent unit: the source recording (fsID). Slices cut from one recording are correlated, so the interval comes from a percentile bootstrap that resamples whole recordings: 2000 resamples, seed 20261205 (src/analysis.py).
- Minimum detectable effect and sample size: on the development slice, the SVM and random forest disagreed on 16.8% of 155 background slices. The plan assumes a larger discordant fraction, 0.25, as a margin for a front-end change. A two-sided McNemar test at alpha 0.05 with power 0.8 then needs 543 background slices for a 6-point difference. The cluster design effect measured on the development slice was 2.36, which raises the requirement to 1281 background slices, with an expected standard error of 2.1 points. Before the seal, a 4-point effect was considered and dropped: it needs 2888 background slices, likely more than the 15 evaluation shards hold (at about 155 per shard, roughly 2300). A 5-point effect needs 1846. 6 points is the smallest effect that the smallest cohort can resolve.
- Discordant-pair floor: if fewer than 40 background slices are discordant between the two arms, the result is reported as inconclusive whatever the interval says.
- Equivalence margin for a tie: plus or minus 5 points. A tighter margin cannot be cleared at an expected standard error of 2.1 points.
- Decision (`analysis.verdict`): supported when the difference is at least 3 points and the lower bound is above 0; refuted when the upper bound is below 0; tie when the interval sits within plus or minus 5 points; inconclusive otherwise. The exact McNemar p-value is reported next to the interval.
- Seeds: classifier seed 0. The SVM is deterministic, and the random forest seed is fixed.

## Secondary measures

- Mechanism check: the foreground difference (PCEN minus log) with its cluster-bootstrap interval. The mechanism passes when the background gain exceeds the foreground gain. If PCEN helps both groups equally, that supports "PCEN helps" but not the background mechanism.
- Random forest, both arms, background difference with an interval. Descriptive only.
- Mean fold accuracy over all slices, for each model and arm.

## Costs

Measured on the development slice: 546 slices take 12.5 s for log feature extraction. The cohort is about 9 shards (about 4,900 slices) times 2 arms, so roughly 4 minutes of extraction is expected, plus four 10-fold fits of about 1 to 3 minutes each. Download is about 4 GB. Everything runs on the CPU through `prt heavy`.

## Rerun tolerance

A clean rerun with the same lockfile and shards must reproduce the primary difference within 0.5 points and give the same verdict. Feature extraction and the SVM are deterministic on one machine, so any difference above 0.5 points is investigated before anything is reported.

## Failure handling

The runner refuses to start if the seal check fails, and it refuses to overwrite results/extension/. A failed download, sha256 mismatch or extraction error stops the run. The partial directory and its receipts are kept. A fix goes into AMENDMENT-1.md, followed by a new run directory. Changing the cohort, the endpoint or a threshold after a result has been seen needs an amendment, and that amendment is reported next to the result.

## Validation scope

This tests one front-end swap with library defaults, one classifier family as primary, and one public mirror of one dataset. It cannot say whether tuned PCEN, other features or learned models would behave the same, and it cannot separate PCEN's gain control from its root compression. The salience labels are the annotators' subjective judgments, as the paper notes.

## Unrun

- The sealed evaluation itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The paper's 10 s to 1 s duration sweep, which needs the full UrbanSound recordings.
- A literature search for prior PCEN results on UrbanSound8K salience (quick depth).
