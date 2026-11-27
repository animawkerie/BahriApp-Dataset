#!/usr/bin/env python3
"""Diagnose WHY C2 samples violate checked constraints: magnitude of each
violation, and whether the real (inverse-scaled) source sessions violate too."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bahri_core as C
REPO = Path(sys.argv[1])
log = []
out = []
for mod, fn, raw_cols in (("swipe", "Swipe Data.csv", C.SWIPE_RAW), ("tap", "Tap Data.csv", C.TAP_RAW)):
    EV, raw, _, log = C.load_modality(REPO / fn, raw_cols, mod, log=log)
    EV = C.enrol(EV, mod, 10, log)
    S = C.add_clock(C.aggregate(EV, raw, mod))
    reg = C.build_registry(S, mod)
    cols = C.select_features(S, reg)
    idx = {}
    for j, c in enumerate(cols):
        for st in ("_min", "_max", "_mean", "_median", "_std", "_iqr"):
            if c.endswith(st):
                idx.setdefault(c[: -len(st)], {})[st[1:]] = j
    def worst(X):
        """largest violation magnitude per row, relative to the signal's range"""
        w = np.zeros(len(X)); names = []
        for base, d in idx.items():
            if "min" in d and "max" in d:
                rng_ = np.abs(X[:, d["max"]]) + np.abs(X[:, d["min"]]) + 1e-12
                for a, b in (("min", "max"), ("min", "mean"), ("min", "median"),
                             ("mean", "max"), ("median", "max")):
                    if a in d and b in d:
                        v = (X[:, d[a]] - X[:, d[b]]) / rng_
                        w = np.maximum(w, v)
        return w
    for proto in ("random", "session"):
        ix, _ = C.make_split(S, proto, seed=C.SEED)
        D = C.matrices(S, ix, cols)
        realtr = D["scaler"].inverse_transform(D["Xtr"])
        rawtr = np.nan_to_num(S.loc[ix["train"], cols].to_numpy(dtype=np.float64))
        wr = worst(realtr); wraw = worst(rawtr)
        out.append(dict(modality=mod, protocol=proto,
                        raw_train_rows_violating=int((wraw > 0).sum()),
                        rescaled_train_rows_violating=int((wr > 0).sum()),
                        n_train=len(realtr),
                        max_relative_violation_rescaled=float(wr.max()),
                        median_relative_violation_among_violating=float(np.median(wr[wr > 0])) if (wr > 0).any() else 0.0))
        print(out[-1])
pd.DataFrame(out).to_csv(sys.argv[2], index=False)
