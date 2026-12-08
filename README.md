# PCEN and the background gap on UrbanSound8K

An independent study of "A Dataset and Taxonomy for Urban Sound Research" (Salamon, Jacoby and Bello, ACM Multimedia 2014); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## The question

The paper's baseline classifies 4 s urban sound slices from MFCC summary statistics. Its Figure 4 shows that slices where the sound sits in the background are classified less accurately than foreground slices. This study asks whether replacing log compression with per-channel energy normalization (PCEN, librosa defaults) raises SVM accuracy on background slices by at least 3 points.

## The finding

It does not. On 1370 background slices out of 4368 scored, SVM accuracy fell from 55.3% (757 of 1370) with log-mel MFCCs to 47.5% (651 of 1370) with PCEN, a difference of -7.7 points. The 95% cluster-bootstrap interval over the 169 background recordings runs from -15.1 to -0.5. The sealed decision rule gives "refuted".

Control: the log-mel front end with the same window, bands, statistics, classifier, folds and seed. On foreground slices it scored 70.3% (2109 of 2998); PCEN scored 63.4% (1902 of 2998), a drop of 6.9 points. PCEN lowered both groups by a similar amount, so it did not narrow the gap. A random forest showed the same pattern (background -8.0 points).

Main limit: PCEN ran untuned and fed DCT and summary statistics designed for log energies. That pairing may cause the loss rather than PCEN itself. Full detail in FINDINGS.md and CLAIMS.md.

## What was done

- Reproduced: the paper's MFCC summary-statistic baseline (25 MFCCs, 40 mel bands, 23.2 ms window, 50% overlap) with librosa and scikit-learn on the released 10 folds. Mean fold accuracy 65.6% for the SVM, against about 68 to 70% read off the paper's Figure 3a, with about half the training data per fold. See BASELINE_FIDELITY.md.
- Extended and measured: the PCEN front end, preregistered in PROTOCOL.md and sealed in results/freeze.json before the run.
- Built: a static site in website/ that shows each claim with its setting and lets a reader compare two arms and export the comparison.

## Install and run

Python 3.12 and uv:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Data: UrbanSound8K through the Hugging Face mirror danavery/urbansound8K at revision 8aa9177a; file names and sha256 values are in environment/shards.json. The scripts read shards from a shared cache folder; environment/README.md says how to change it.

- Sealed run (about 35 minutes on a laptop CPU): `environment/.venv/bin/python scripts/run_extension.py`
- Validator on the saved features: `environment/.venv/bin/python validate/validate_extension.py results/extension <out.json>`
- Clean rerun and comparison: `environment/.venv/bin/python scripts/rerun_clean.py`, then `environment/.venv/bin/python validate/compare_rerun.py`

## Site

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE=/path/ npm run build` sets the base path. The preview binds 127.0.0.1.

## Evidence labels

- actual local execution: the sealed extension run (results/extension/)
- separately implemented local validation: 40 of 40 checks passed, 5 of 5 planted corruptions rejected (results/extension-validation.json)
- clean rerun: 131 fields compared, 0 differences (results/rerun.json)
- locally QA checked: the site, 38 of 38 checks (qa/qa-report.json)
- authored diagnostic: values read off the paper's figures
- unrun: the duration sweep, tuned PCEN, the remaining 7 evaluation shards
- awaiting deployment: the hosted site

## Limits

- One setup only: PCEN at library defaults, MFCC statistics over its output, an RBF SVM.
- The cohort is 4368 of 8732 slices from one public mirror, on the released folds. 4 of 600 recordings (96 slices) are split across two folds in the released metadata.
- Salience labels are annotators' judgments. Paper numbers come from figures, read approximately; the authors released no code.

## Licenses and credits

Our code is MIT (LICENSE). UrbanSound8K is CC BY-NC 4.0; no audio is redistributed here. Dependencies and credits: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
