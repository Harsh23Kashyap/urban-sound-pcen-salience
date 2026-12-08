# Findings

## Primary result

Swapping log compression for PCEN with librosa defaults lowered SVM accuracy on background slices by 7.7 points. Log-mel MFCCs classified 757 of 1370 background slices correctly (55.3%); PCEN classified 651 of 1370 (47.5%). The 95% cluster-bootstrap interval, which resamples the 169 background source recordings, runs from -15.1 to -0.5 points. Of the 396 background slices on which the two arms disagreed, PCEN alone was right on 145 and log alone on 251 (exact McNemar p = 1.1e-7). The preregistered target was a gain of at least 3 points. The interval lies entirely below zero, so the sealed decision rule gives "refuted" (actual local execution, results/extension/results.json).

Cohort: shards 00000 to 00007 of the Hugging Face mirror of UrbanSound8K, 4368 slices (1370 background, 2998 foreground), over the dataset's own 10 folds. The stop rule needed 1281 background slices, so the cohort met its planned power.

## Control

The control is the paper's front end, log-mel MFCCs, run with the same window, bands, statistics, classifier, folds and seed. It scored 55.3% on background slices and 70.3% on foreground slices (2109 of 2998), a gap of 15.1 points. Its mean fold accuracy was 65.6%, against about 68 to 70% read off the paper's Figure 3a, with about half the paper's training data per fold.

## What failed

- The hypothesis. PCEN did not raise background accuracy; it lowered it.
- The mechanism check. On foreground slices PCEN also lost 6.9 points (63.4%, 1902 of 2998; interval -12.8 to -1.0). The background loss was only 0.8 points larger than the foreground loss, so PCEN lowered both groups by about the same amount. It did not narrow the background gap.
- The random forest, run as a secondary model, showed the same drop. Background accuracy fell 8.0 points, from 53.5% (733 of 1370) to 45.5% (624 of 1370), interval -12.9 to -2.7. Mean fold accuracy fell from 70.6% to 62.6% for the forest and from 65.6% to 57.9% for the SVM.

## Checks

- A separately written validator refit both models on the saved features and recomputed every reported number. It passed 40 of 40 checks and rejected 5 of 5 planted corruptions (separately implemented local validation, results/extension-validation.json).
- A clean rerun with fresh caches reproduced every results field and every feature array exactly, 131 fields compared and 0 differences (clean rerun, results/rerun.json).
- 4 of 600 recordings (96 of 4368 slices) are split across two folds in the released metadata, each split by class. The paper says each recording sits in one fold. The protocol fixes the released folds, so these were kept and recorded.

## Limits

- This tests one setup: PCEN with library defaults and no tuning, MFCC summary statistics over the PCEN output, and an RBF SVM. The result says that this combination hurts. It does not say that PCEN in general hurts urban sound classification. Later work on PCEN (Lostanlen et al., IEEE Signal Processing Letters, 2019) tunes its parameters to the signal; that paper was not read here, so its setup was not compared.
- PCEN output was passed through the same DCT and summary statistics that were designed for log energies. That pairing may cause the loss rather than PCEN itself. The run cannot separate PCEN's gain control from its root compression.
- The cohort is 4368 of 8732 slices from one public mirror. Folds are the released ones.
- The salience labels are the annotators' subjective judgments, as the paper notes.
- Paper numbers come from figures, read approximately; the authors released no code.
- The paper lists 11 summary statistics but gives 225 dimensions, which fits 9. This study uses all 11 (275 dimensions).

## Unrun

- The paper's 10 s to 1 s duration sweep (Figure 3), which needs the full UrbanSound recordings.
- PCEN with tuned parameters, or PCEN feeding a learned model instead of MFCC statistics. Neither was registered.
- The remaining 7 evaluation shards, 00008 to 00015 without 00011. With the 546-slice development shard, 4364 of 8732 slices were not scored.
- A literature search for prior PCEN results on UrbanSound8K salience.
