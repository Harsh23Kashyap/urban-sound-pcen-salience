# Gap

## Demonstrated

Salamon, Jacoby and Bello (ACM MM 2014) release UrbanSound8K: 8732 labelled slices of at most 4 s, 10 classes, 10 predefined folds. They classify it with 25 MFCCs summarized over time and default Weka classifiers. At 4 s an RBF SVM and a 500-tree random forest come out on top (about 68 to 70% and 66 to 68% mean fold accuracy, read off Figure 3a), and the difference between them is not significant. Figure 4 splits SVM accuracy by salience: about 76% on foreground slices and about 53% on background slices, with siren the only class whose FG and BG bars are close. The front end is fixed throughout: log-compressed Mel energies followed by a DCT. The authors say that bag-of-frames MFCCs fail on wide-band, noise-like continuous sounds, and that the salience labels are subjective, so interference cannot be quantified from the Figure 4 experiment.

## Reproducible here

A reimplementation with librosa 0.11.0 and scikit-learn 1.7.2 on one shard (546 of 8732 slices, all 10 folds) reproduced the classifier ordering: SVM 60.4%, random forest 59.1%, kNN5 53.9%, decision tree 44.3%, dummy 21.8%. It also reproduced an FG over BG gap for the SVM of 14.3 points (60.1% on 391 FG slices vs 45.8% on 155 BG slices). See BASELINE_FIDELITY.md. The 10 s to 1 s duration sweep (Figure 3) needs the full-length UrbanSound recordings and is not reproduced.

## Weakness

The background penalty has a candidate cause in the pipeline itself. Log compression keeps a stationary noise floor in every Mel band, and the DCT and time summaries pass that floor straight to the classifier. A slice whose target sound sits in the background is dominated by that floor. The paper attributes the gap to salience, but it never tests whether a front end built to remove stationary energy would shrink the gap. One more point is open: the paper lists 11 summary statistics yet reports 225 dimensions, which matches 9.

## Prior work

The librosa documentation for `pcen` cites two papers. Wang et al. (ICASSP 2017) introduced per-channel energy normalization (PCEN) for keyword spotting. Lostanlen, Salamon, McFee, Cartwright, Farnsworth, Kelling and Bello (IEEE Signal Processing Letters 26(1), 2019) analyse why PCEN suppresses background noise. That second paper is the closest prior work, and it may already report PCEN on urban sound. It was not read in this stage, so whether it covers UrbanSound8K salience is unknown (quick depth, no search).

## Outcomes

- Useful: with an SVM on background slices, PCEN in place of log compression raises accuracy by at least 3 points with a 95% interval above zero, and the gain on background slices is larger than the gain on foreground slices.
- Tie: the 95% interval for the background difference sits inside plus or minus 5 points. The front end then does not explain the gap at this precision.
- Failure: the interval lies entirely below zero, meaning PCEN with default settings hurts background slices.
- Anything else is inconclusive and is reported as such.
