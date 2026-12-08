# Paper selection: Juan Pablo Bello

Speed-first rule: at most 2 candidates, take the first that passes the feasibility gate.

## Candidate 1: A Dataset and Taxonomy for Urban Sound Research

- Venue and year: ACM Multimedia (MM '14), 2014 (4-page short paper). DOI https://doi.org/10.1145/2647868.2655045
- Authors: Justin Salamon, Christopher Jacoby, Juan Pablo Bello (last author). All three at NYU per OpenAlex and the PDF header (MARL; Salamon also CUSP).
- Access: ACM copy is closed access (OpenAlex). Author-hosted PDF on justinsalamon.com is behind a bot check; the Internet Archive copy was used (sha256 7a3cf620...0cc0, 4 pages).
- Code: none released for the baseline. The paper used Essentia for MFCCs and Weka for classifiers. The plan is a reimplementation with librosa (ISC) and scikit-learn (BSD-3-Clause), both pip installable. Essentia is AGPL and is not needed.
- Data: UrbanSound8K, 8732 slices of up to 4 s, 10 classes, 10 predefined folds, salience labels. Zenodo record 1203745 (one 6.02 GB tar.gz) and the Hugging Face mirror danavery/urbansound8K at revision 8aa9177a (16 parquet shards, 6.998 GB total, 315 to 590 MB each). Both list CC BY-NC 4.0. Files go in the shared cache.
- Feasibility gate:
  - Authorship: pass (professor is an author, NYU affiliation verified).
  - Access: pass (full text read from an archived author copy).
  - Artifact: partial. No code, but the method is fully specified (25 MFCCs, 40 Mel bands, 23.2 ms window, 50% overlap, 9 summary statistics, 225 dimensions; 10-fold CV on the given folds; default classifiers).
  - Data: pass, public, non-commercial license.
  - Compute fit: pass by estimate, not measured. MFCC extraction for 8732 clips with librosa plus SVM and random forest fits on 225-dimensional vectors runs on a CPU; estimated under 15 minutes per run on a subset of shards.
  - Scale: the 4 s classifier ranking (Figure 3a at 4 s) and the foreground vs background gap (Figure 4) should still show on a subset of shards that covers all 10 folds. The slice-duration sweep (10 s to 1 s) needs the full UrbanSound recordings and is out of scope.
- Result: PASS
- Substance scores: scientific value 20/30 (dataset paper, the baseline is a reference point many later papers cite), centrality 22/25 (UrbanSound8K is his lab's core benchmark), headroom 14/20 (the paper reports results only as figures and uses Weka defaults with attribute selection, so a librosa and scikit-learn reimplementation tests how much of the baseline depends on the toolchain), scale invariance 11/15 (fold-grouped CV works on a subset; the duration sweep does not), application and fit 8/10 (urban sound tagging, SONYC line of work). Total 75/100.

## Candidate 2: Look, Listen, and Learn More: Design Choices for Deep Audio Embeddings

- Venue and year: IEEE ICASSP 2019. DOI https://doi.org/10.1109/icassp.2019.8682475
- Authors: Aurora Linh Cramer, Ho-Hsiang Wu, Justin Salamon, Juan Pablo Bello (last author), all NYU per OpenAlex.
- Code: https://github.com/marl/openl3, MIT License (LICENSE file read).
- Feasibility gate: not evaluated. Candidate 1 passed first, per the speed-first rule. Noted risk: the openl3 package depends on TensorFlow, and embedding extraction over a dataset on CPU is slower than MFCCs.

## Chosen paper

Chosen paper: A Dataset and Taxonomy for Urban Sound Research (Salamon, Jacoby, Bello, ACM MM 2014). It was the first candidate to pass the gate, it needs only pip tools and public data, and its primary results (classifier accuracy at 4 s and accuracy by salience) can be checked on a CPU in one short run.
