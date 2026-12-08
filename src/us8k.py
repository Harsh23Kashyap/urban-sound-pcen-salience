"""MFCC summary features and fold-grouped classifiers for UrbanSound8K (reimplementation of Salamon, Jacoby, Bello 2014, Section 4)."""
import io

import librosa
import numpy as np
import pyarrow.parquet as pq
import scipy.stats
import soundfile as sf
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

SR = 44100
N_FFT = 1024  # 23.2 ms at 44.1 kHz
HOP = 512  # 50% overlap
N_MELS = 40
N_MFCC = 25
MIN_LEN = N_FFT + 8 * HOP  # pads very short slices so the 9-frame delta window fits
META = ["slice_file_name", "fsID", "salience", "fold", "classID", "class"]


def read_shard_meta(path):
    return pq.read_table(path, columns=META).to_pandas()


def iter_shard_audio(path):
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(batch_size=32, columns=["slice_file_name", "audio"]):
        for name, audio in zip(batch.column("slice_file_name").to_pylist(), batch.column("audio").to_pylist()):
            y, sr = sf.read(io.BytesIO(audio["bytes"]), dtype="float32", always_2d=True)
            yield name, y.mean(axis=1), sr


def load_mono(y, sr):
    if sr != SR:
        y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    if len(y) < MIN_LEN:
        y = np.pad(y, (0, MIN_LEN - len(y)))
    return y


def mel_frames(y, frontend):
    """Per-frame MFCCs; frontend 'log' is the paper's log compression, 'pcen' swaps it for librosa.pcen with defaults."""
    if frontend == "log":
        mel = librosa.feature.melspectrogram(y=y, sr=SR, n_fft=N_FFT, hop_length=HOP, n_mels=N_MELS, fmin=0, fmax=SR / 2, power=2.0)
        comp = librosa.power_to_db(mel)
    elif frontend == "pcen":
        mel = librosa.feature.melspectrogram(y=y, sr=SR, n_fft=N_FFT, hop_length=HOP, n_mels=N_MELS, fmin=0, fmax=SR / 2, power=1.0)
        comp = librosa.pcen(mel * (2**31), sr=SR, hop_length=HOP)
    else:
        raise ValueError(frontend)
    return librosa.feature.mfcc(S=comp, n_mfcc=N_MFCC)


def summarize(mfcc):
    d1 = librosa.feature.delta(mfcc, order=1, mode="nearest")
    d2 = librosa.feature.delta(mfcc, order=2, mode="nearest")
    stats = [mfcc.min(1), mfcc.max(1), np.median(mfcc, 1), mfcc.mean(1), mfcc.var(1),
             scipy.stats.skew(mfcc, 1), scipy.stats.kurtosis(mfcc, 1),
             d1.mean(1), d1.var(1), d2.mean(1), d2.var(1)]
    return np.nan_to_num(np.concatenate(stats).astype(np.float64))


FEATURE_DIM = 11 * N_MFCC


def classifiers(seed):
    return {
        "svm_rbf": make_pipeline(StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale")),
        "random_forest": RandomForestClassifier(n_estimators=500, random_state=seed, n_jobs=1),
        "knn5": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
        "decision_tree": DecisionTreeClassifier(random_state=seed),
        "zero_r": DummyClassifier(strategy="most_frequent"),
    }


def fold_cv_predict(X, y, folds, model_factory):
    """Predictions from the dataset's own folds: each fold is predicted by a model trained on the other folds."""
    pred = np.full(len(y), -1)
    for f in np.unique(folds):
        test = folds == f
        m = model_factory()
        m.fit(X[~test], y[~test])
        pred[test] = m.predict(X[test])
    return pred


def mean_fold_accuracy(y, pred, folds):
    return float(np.mean([np.mean(pred[folds == f] == y[folds == f]) for f in np.unique(folds)]))


def mcnemar_exact(a_correct, b_correct):
    """Two-sided exact McNemar on paired correctness; returns (b_only, a_only, p)."""
    a_only = int(np.sum(a_correct & ~b_correct))
    b_only = int(np.sum(b_correct & ~a_correct))
    n = a_only + b_only
    p = 1.0 if n == 0 else float(min(1.0, 2 * scipy.stats.binom.cdf(min(a_only, b_only), n, 0.5)))
    return b_only, a_only, p
