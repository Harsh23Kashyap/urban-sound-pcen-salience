# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are package-relative; JSON pointers use ~1 for a slash in a key.

## C1

Replacing log compression with PCEN at library defaults lowered SVM accuracy on background slices from 55.3% to 47.5% of 1370, a change of -7.7 points (95% cluster-bootstrap interval -15.1 to -0.5).

- Label: actual local execution
- Evidence: results/extension/results.json#/primary/diff, results/extension/results.json#/primary/ci95, results/extension/results.json#/models/svm_rbf~1log/bg_accuracy, results/extension/results.json#/models/svm_rbf~1pcen/bg_accuracy, results/extension/results.json#/n_bg
- Display values: 55.3, 47.5, 1370, -7.7, 95, -15.1, -0.5

## C2

Of 396 background slices where the arms disagreed, PCEN alone was right on 145 and log alone on 251 (exact McNemar p = 1.1e-7).

- Label: actual local execution
- Evidence: results/extension/results.json#/primary/mcnemar, results/extension/results.json#/primary/discordant
- Display values: 396, 145, 251, 1.1e-7

## C3

The cohort was 4368 slices from 8 shards: 1370 background slices from 169 recordings and 2998 foreground slices, over the dataset's 10 folds.

- Label: actual local execution
- Evidence: results/extension/results.json#/n_slices, results/extension/results.json#/n_bg, results/extension/results.json#/n_fg, results/extension/results.json#/n_bg_recordings
- Display values: 4368, 8, 1370, 169, 2998, 10

## C4

The preregistered target was a gain of at least 3 points, and the sealed decision rule gives refuted.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json, results/extension/results.json#/primary/verdict
- Display values: 3

## C5

The log-mel control scored 55.3% on background slices and 70.3% on foreground slices (2109 of 2998), a gap of 15.1 points.

- Label: actual local execution
- Evidence: results/extension/results.json#/models/svm_rbf~1log/fg_accuracy, results/extension/results.json#/models/svm_rbf~1log/bg_accuracy
- Display values: 55.3, 70.3, 2109, 2998, 15.1

## C6

PCEN also lowered foreground accuracy by 6.9 points (to 63.4%, 1902 of 2998; interval -12.8 to -1.0), so the background loss was only 0.8 points larger and the mechanism check fails.

- Label: actual local execution
- Evidence: results/extension/results.json#/mechanism_check
- Display values: 6.9, 63.4, 1902, 2998, -12.8, -1.0, 0.8

## C7

With a 500-tree random forest, background accuracy fell 8.0 points, from 53.5% to 45.5% of 1370 (interval -12.9 to -2.7).

- Label: actual local execution
- Evidence: results/extension/results.json#/secondary_rf_bg, results/extension/results.json#/models/random_forest~1log/bg_accuracy, results/extension/results.json#/models/random_forest~1pcen/bg_accuracy
- Display values: 500, 8.0, 53.5, 45.5, 1370, -12.9, -2.7

## C8

Mean fold accuracy fell from 65.6% to 57.9% for the SVM and from 70.6% to 62.6% for the random forest.

- Label: actual local execution
- Evidence: results/extension/results.json#/models
- Display values: 65.6, 57.9, 70.6, 62.6

## C9

The paper reports about 68 to 70% SVM mean fold accuracy and about 76% foreground against 53% background, read off its Figures 3a and 4.

- Label: authored diagnostic (values read approximately off the paper's figures)
- Evidence: BASELINE_FIDELITY.md, SOURCES.md
- Display values: 68, 70, 76, 53, 3, 4

## C10

A separately written validator recomputed every number from the saved features, passed 40 of 40 checks and rejected 5 of 5 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/corruption_tests
- Display values: 40, 5

## C11

A clean rerun with fresh caches matched the sealed run on all 131 compared fields, with 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/differences
- Display values: 131, 0

## C12

4 of 600 recordings (96 of 4368 slices) are split across two folds in the released metadata; the released folds were kept.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/observations
- Display values: 4, 600, 96, 4368

## C13

The 10 s to 1 s duration sweep, tuned PCEN and the remaining 7 evaluation shards are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 10, 1, 7
