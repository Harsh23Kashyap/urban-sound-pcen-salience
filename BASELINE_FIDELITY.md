# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section was filled in after the run.

## Reported

Salamon, Jacoby, Bello, ACM MM 2014, Section 4.3. The paper has no results table, so every number here was read off a figure and is approximate.

- Figure 3a, 4 s slices, mean accuracy over the 10 predefined folds: SVM (RBF) about 68 to 70%, random forest (500 trees) about 66 to 68%, IBk with k=5 about 56 to 58%, J48 about 46 to 48%, ZeroR about 10%. The text says every pairwise difference is significant (paired t-test, p < 0.001) except SVM vs random forest.
- Figure 4, SVM, all classes: Both about 70%, foreground (FG) about 76%, background (BG) about 53%.
- The authors released no code, predictions or logs. That rules out a replay of released outputs, so this check is a reimplementation run on a development slice.

## Ours

- Data: one Hugging Face parquet shard of UrbanSound8K (danavery/urbansound8K at revision 8aa9177a, file train-00011, sha256 f9bee19e...92d8). It holds 546 of the 8732 slices and covers all 10 folds: 391 FG and 155 BG. Every classifier trains on about 490 slices per fold, against about 7860 in the paper, so all accuracies should come out lower than reported.
- Features: librosa 0.11.0 in place of Essentia. Audio is resampled to 44.1 kHz, then a 1024-sample window (23.2 ms), hop 512, 40 Mel bands from 0 to 22050 Hz, 25 DCT coefficients over log power (dB). The paper lists 11 summary statistics (min, max, median, mean, variance, skewness, kurtosis, and the mean and variance of the first and second derivatives) but gives the dimension as 225, which is 9 times 25. We compute all 11 listed statistics, giving 275 dimensions. Slices shorter than 5120 samples are zero-padded so the 9-frame delta window fits.
- Classifiers: scikit-learn 1.7.2 in place of Weka. SVC with an RBF kernel, C=1 and gamma="scale"; random forest with 500 trees; k-nearest neighbours with k=5; a CART decision tree standing in for J48; a most-frequent dummy standing in for ZeroR. The SVM and kNN get per-fold standardization. There is no correlation-based attribute selection, because scikit-learn has no CfsSubsetEval.
- Score: mean accuracy over the 10 folds, the same as the paper.

## Tolerance

The baseline passes if all of these hold on the development slice:

1. Ordering: SVM and random forest both score above kNN5, kNN5 above the decision tree, and the decision tree above the dummy. The paper found SVM vs random forest not significant, so either order between those two passes.
2. FG accuracy for the SVM is at least 10 points above its BG accuracy. The paper's gap is about 23 points.
3. The SVM's mean fold accuracy falls between 45% and 80%. Both bounds are wide because of the training-size difference described under Ours. A value outside the range is reported as a discrepancy, not a failure, as long as conditions 1 and 2 hold.

## Verdict

Within tolerance (actual local execution, 2026-12-05, results/baseline-dev/metrics.json, extraction receipt results/baseline-dev/receipt-extract.json.gz, 12.5 s for 546 slices).

- Mean fold accuracy: SVM 60.4%, random forest 59.1%, kNN5 53.9%, decision tree 44.3%, dummy 21.8%. Condition 1 holds. On all 546 slices the SVM got 46 right that the random forest missed, and the forest got 34 right that the SVM missed (exact McNemar p = 0.22). That fits the paper's finding of no significant SVM vs forest difference.
- SVM FG accuracy is 60.1% (n = 391) and BG accuracy is 45.8% (n = 155), a gap of 14.3 points. Condition 2 holds. The paper's gap is about 23 points.
- SVM accuracy of 60.4% is inside the 45% to 80% range, so condition 3 holds. It is about 8 to 10 points below the paper's figure, which is what the smaller training set predicts. This run does not test that explanation.
- Discrepancy noted: the dummy scores 21.8%, not about 10%. The dev slice is unbalanced: dog bark has 104 of 546 slices (19%) and air conditioner has 10. A most-frequent classifier tracks that imbalance.
- Discrepancy noted: the paper lists 11 statistics but reports 225 dimensions. We use 275 (all 11 statistics). The paper's own pipeline cannot be checked on this point.
