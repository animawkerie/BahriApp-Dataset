#!/usr/bin/env python3
"""
Supplement to E07: pooled attack rates and constraint-stratified acceptance.

Re-executes the E07 adversarial evaluation exactly as in the notebook
(same seed, same split, same model, same thresholds, same generators, same
RNG call order) and additionally records, for every attack row:

  * the pooled attempt-level acceptance count k and attempt count n, so a
    pooled rate with a Clopper-Pearson interval can be reported beside the
    unweighted participant mean and its participant-cluster bootstrap;
  * for C1/C2, acceptance among samples that satisfy every checked
    feature constraint, and among samples that violate at least one.

It first rebuilds the E03 cohort cache from the published release.

    python attack_supplement.py <dataset-dir> <out-dir> [boot]
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bahri_core as C
import bahri_eval as E

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
BOOT = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
OUT.mkdir(parents=True, exist_ok=True)

# ── E03 cohort (verbatim logic) ────────────────────────────────────────
log = []
SW, sw_raw, _, log = C.load_modality(REPO / "Swipe Data.csv", C.SWIPE_RAW, "swipe", log=log)
TP, tp_raw, _, log = C.load_modality(REPO / "Tap Data.csv", C.TAP_RAW, "tap", log=log)
SW = C.enrol(SW, "swipe", 10, log)
TP = C.enrol(TP, "tap", 10, log)
SW_S = C.add_clock(C.aggregate(SW, sw_raw, "swipe"))
TP_S = C.add_clock(C.aggregate(TP, tp_raw, "tap"))
REG = pd.concat([C.build_registry(SW_S, "swipe"), C.build_registry(TP_S, "tap")],
                ignore_index=True)
print("cohort:", SW_S.shape, TP_S.shape)
print(REG.groupby(["modality", "device_grade"]).size())


# ── E07 helpers (verbatim) ─────────────────────────────────────────────
def violations(X, cols):
    idx = {}
    for j, c in enumerate(cols):
        for st in ("_min", "_max", "_mean", "_median", "_std", "_iqr"):
            if c.endswith(st):
                idx.setdefault(c[: -len(st)], {})[st[1:]] = j
    viol = np.zeros(len(X), dtype=int)
    for base, d in idx.items():
        if "min" in d and "max" in d:
            viol += X[:, d["min"]] > X[:, d["max"]]
        for mid in ("mean", "median"):
            if "min" in d and mid in d:
                viol += X[:, d[mid]] < X[:, d["min"]]
            if "max" in d and mid in d:
                viol += X[:, d[mid]] > X[:, d["max"]]
        for disp in ("std", "iqr"):
            if disp in d:
                viol += X[:, d[disp]] < 0
    return viol


def rel_violation(X, cols):
    """Largest ordering violation per sample relative to |min|+|max|."""
    idx = {}
    for j, c in enumerate(cols):
        for st in ("_min", "_max", "_mean", "_median"):
            if c.endswith(st):
                idx.setdefault(c[: -len(st)], {})[st[1:]] = j
    w = np.zeros(len(X))
    for base, d in idx.items():
        if "min" in d and "max" in d:
            r = np.abs(X[:, d["max"]]) + np.abs(X[:, d["min"]]) + 1e-12
            for a, b in (("min", "max"), ("min", "mean"), ("min", "median"),
                         ("mean", "max"), ("median", "max")):
                if a in d and b in d:
                    w = np.maximum(w, (X[:, d[a]] - X[:, d[b]]) / r)
    return w


def gen_gaussian(obs, n, rng):
    mu, sd = obs.mean(0), obs.std(0) + 1e-9
    return rng.normal(mu, sd, size=(n, obs.shape[1]))


def gen_constrained(obs, n, rng, cols):
    out = np.empty((n, obs.shape[1]))
    groups = {}
    for j, c in enumerate(cols):
        base = c
        for st in ("_min", "_max", "_mean", "_median", "_std", "_iqr", "_skew", "_kurt"):
            if c.endswith(st):
                base = c[: -len(st)]; break
        groups.setdefault(base, []).append(j)
    for i in range(n):
        for base, js in groups.items():
            src = obs[rng.integers(0, len(obs))]
            lam = rng.uniform(0.85, 1.15)
            out[i, js] = src[js] * lam
    return out


rows, crow = [], []
for mod, S in (("swipe", SW_S), ("tap", TP_S)):
    reg = REG[REG.modality == mod]
    cols = C.select_features(S, reg)
    for proto in ("random", "session"):
        idx, _ = C.make_split(S, proto, seed=C.SEED)
        D = C.matrices(S, idx, cols)
        K = D["n_classes"]
        m = C.make_model(C.SEED).fit(D["Xtr"], D["ytr"])
        Pva = m.predict_proba(D["Xva"])
        tau_g, tau_u, fb = E.freeze_thresholds(D["yva"], Pva)
        Pte = m.predict_proba(D["Xte"])
        rng = np.random.default_rng(C.SEED)
        sc = D["scaler"]

        def record(att, acc):  # acc: {c: boolean array of accept decisions}
            byu = {D["le"].classes_[c]: np.array([a.mean() * 100]) for c, a in acc.items()}
            pt, lo, hi = E.cluster_bootstrap(byu, B=BOOT, seed=C.SEED)
            k = int(sum(a.sum() for a in acc.values()))
            n = int(sum(len(a) for a in acc.values()))
            cplo, cphi = E.clopper_pearson(k, n)
            nall = sum(1 for a in acc.values() if a.all())
            rows.append(dict(modality=mod, protocol=proto, attack=att,
                             n_targets=len(acc), n_attempts=n, n_accepted=k,
                             far_per_user_mean_pct=pt, boot_ci_lo=lo, boot_ci_hi=hi,
                             far_pooled_pct=k / n * 100 if n else np.nan,
                             cp_ci_lo=cplo, cp_ci_hi=cphi,
                             targets_all_accepted=nall, tau_global=tau_g,
                             users_fallback_global_tau=fb))
            print(f"  {mod} {proto} {att:28s} mean={pt:6.2f} [{lo:6.2f},{hi:6.2f}]"
                  f"  pooled={k}/{n}={k/n*100:6.2f} CP[{cplo:6.2f},{cphi:6.2f}]")

        acc = {}
        for c in range(K):
            s = Pte[D["yte"] != c, c]
            if len(s):
                acc[c] = s >= tau_u.get(c, tau_g)
        record("A-zero-effort", acc)

        cent = np.vstack([D["Xtr"][D["ytr"] == c].mean(0) for c in range(K)])
        dist = np.linalg.norm(cent[:, None] - cent[None], axis=2)
        np.fill_diagonal(dist, np.inf)
        near = dist.argmin(1)
        acc = {}
        for c in range(K):
            mk_ = D["yte"] == near[c]
            if mk_.sum():
                acc[c] = Pte[mk_, c] >= tau_u.get(c, tau_g)
        record("B-nearest-centroid", acc)

        for att, gen in (("C1-gaussian-injection", "gauss"),
                         ("C2-constraint-respecting", "cons")):
            acc, okacc, badacc, relv, tolbad = {}, [], [], [], []
            for c in range(K):
                obs_s = D["Xtr"][D["ytr"] == c]
                if len(obs_s) < 3:
                    continue
                take = obs_s[rng.choice(len(obs_s), 3, replace=False)]
                raw = sc.inverse_transform(take)
                G = (gen_gaussian(raw, 20, rng) if gen == "gauss"
                     else gen_constrained(raw, 20, rng, cols))
                a = m.predict_proba(sc.transform(G))[:, c] >= tau_u.get(c, tau_g)
                acc[c] = a
                v = violations(G, cols) > 0
                okacc.append(a[~v]); badacc.append(a[v])
                rv = rel_violation(G, cols)
                relv.append(rv[v])
                tolbad.append(rv > 1e-6)
            record(att, acc)
            ok = np.concatenate(okacc); bad = np.concatenate(badacc)
            crow.append(dict(modality=mod, protocol=proto, generator=att,
                             n_samples=len(ok) + len(bad), n_valid=len(ok),
                             n_invalid=len(bad),
                             pct_invalid=len(bad) / (len(ok) + len(bad)) * 100,
                             accepted_valid=int(ok.sum()),
                             far_valid_pooled_pct=ok.mean() * 100 if len(ok) else np.nan,
                             cp_valid_lo=E.clopper_pearson(int(ok.sum()), len(ok))[0],
                             cp_valid_hi=E.clopper_pearson(int(ok.sum()), len(ok))[1],
                             accepted_invalid=int(bad.sum()),
                             far_invalid_pooled_pct=bad.mean() * 100 if len(bad) else np.nan,
                             max_rel_violation_among_invalid=float(np.concatenate(relv).max()) if len(bad) else np.nan,
                             median_rel_violation_among_invalid=float(np.median(np.concatenate(relv))) if len(bad) else np.nan,
                             pct_invalid_at_rel_tol_1e6=float(np.concatenate(tolbad).mean() * 100)))
            print("     ", crow[-1])

        acc = {}
        for c in range(K):
            o = D["Xtr"][D["ytr"] == c]
            if len(o):
                acc[c] = m.predict_proba(o)[:, c] >= tau_u.get(c, tau_g)
        record("D1-replay-TRAINING", acc)

        acc = {}
        for c in range(K):
            o = D["Xva"][D["yva"] == c]
            if len(o):
                acc[c] = m.predict_proba(o)[:, c] >= tau_u.get(c, tau_g)
        record("D2-replay-HELD-OUT-genuine", acc)

pd.DataFrame(rows).to_csv(OUT / "T_G2b_attack_results_pooled_and_participant.csv", index=False)
pd.DataFrame(crow).to_csv(OUT / "T_G3b_acceptance_by_feasibility.csv", index=False)
print("wrote", OUT)
