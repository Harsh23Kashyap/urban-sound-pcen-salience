# Exposure ledger

What data and which arms were looked at before the seal.

| Date | Data | Arm | What was looked at | File |
|---|---|---|---|---|
| 2026-12-05 | Shard train-00011 (546 slices, development slice) | metadata only | fold, salience and class counts | none (console) |
| 2026-12-05 | Shard train-00011 | log-mel, 5 classifiers | accuracies, FG and BG accuracy, SVM vs forest discordance | results/baseline-dev/metrics.json |
| 2026-12-05 | Shard train-00011 | log-mel, SVM vs forest on BG | discordant fraction and design effect for the power check | results/power-check.json |

The PCEN frontend never ran on UrbanSound8K audio before the seal. The only time it ran was the unit test, on 1 s of synthetic Gaussian noise. No evaluation shard (any shard other than train-00011) was downloaded or opened before the seal.
