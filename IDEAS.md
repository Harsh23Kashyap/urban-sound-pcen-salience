# Ideas

## Candidates

1. PCEN in place of log compression before the DCT, with librosa defaults and no tuning, to test whether the background penalty in Figure 4 comes partly from the front end. It costs one extra feature pass and needs no new data.
2. Grouped attribute selection: the paper runs correlation-based attribute selection inside each fold, and scikit-learn has no equivalent. A candidate is a filter selector (mutual information, top k) inside each fold, to measure how much of the SVM vs forest tie depends on that step.
3. Resolving the 225 vs 275 dimension mismatch: drop the two derivative variances, or the two derivative means, and check whether either 225-dimensional set changes the ordering. This is cheap, but it only answers a reporting question.

## Novelty check

Not searched (quick depth). The closest paper met so far is Lostanlen et al., "Per-Channel Energy Normalization: Why and How", IEEE Signal Processing Letters 26(1), 39 to 43, 2019, which is cited in the librosa `pcen` docstring. Bello is a co-author, and it may already contain a version of candidate 1. It was not read here, so candidate 1 is labelled a check of a known mechanism on a known benchmark split, not a new idea.

## Chosen hypothesis

Candidate 1. Mechanism: PCEN divides each Mel band by a slow running average of its own energy, so a stationary noise floor is pushed toward zero while onsets stay. If the background penalty comes partly from that floor, PCEN should raise SVM accuracy on background slices more than on foreground slices. The outcomes can be told apart:

- Supported: the background gain is at least 3 points, its 95% cluster-bootstrap interval excludes zero, and the background gain exceeds the foreground gain.
- Tie: the background interval sits within plus or minus 5 points.
- Refuted: the background interval lies below zero.
- A background gain with an equal or larger foreground gain counts as supporting "PCEN helps" in general, but not the background mechanism. That result is reported separately.
