#!/usr/bin/env python3
"""Study 5: preregistered test of the double difference (failed minus successful stops) in two public data sets that were not
analyzed before: OpenNeuro ds004636 (stop-signal task; Bissett et al., 2024) and OpenNeuro ds000030 (UCLA CNP, control
participants, stop-signal task in the scanner and in the training session; Poldrack et al., 2016).

Usage:  python3 study5_confirmatory.py <ds004636 events folder> <ds000030 events folder> OUT.json [--synthetic] [--counts]
--counts     only counts that use no response time (the RT columns are not read)
--synthetic  replaces every response time by a random value (pipeline test before the registration)
"""
import glob, json, os, sys
import numpy as np, pandas as pd

NB, SEED = 10000, 20261260
RT_MIN, RT_MAX = 0.15, 3.0


def r4(x): return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 4)


def load_a(folder, counts=False, rng=None):
    """ds004636: participant -> list of runs; a run is a list of trials (kind, rt_s or nan, stim, ssd_s); kind: g (correct go),
    x (other go), f (failed stop), s (successful stop)"""
    S = {}
    for f in sorted(glob.glob(os.path.join(folder, "*_task-stopSignal_run-*_events.tsv"))):
        use = None if not counts else (lambda c: c != "response_time")
        d = pd.read_csv(f, sep="\t", usecols=use); sub = os.path.basename(f).split("_")[0]; run = []
        for r in d.itertuples(index=False):
            tt = str(r.trial_type); rt = np.nan if counts else float(r.response_time)
            if tt == "go": k = "g" if (r.key_press == r.correct_response) else "x"
            elif tt == "stop_failure": k = "f"
            elif tt == "stop_success": k = "s"
            else: continue
            run.append([k, rt, str(r.correct_response), float(r.SS_delay)])
        S.setdefault(sub, []).append(run)
    return finish(S, counts, rng)


def load_b(folder, counts=False, rng=None):
    """ds000030, control participants: scanner session and training session as two runs"""
    S = {}
    for f in sorted(glob.glob(os.path.join(folder, "*_task-stopsignal*_events.tsv"))):
        use = None if not counts else (lambda c: c != "ReactionTime")
        d = pd.read_csv(f, sep="\t", usecols=use); sub = os.path.basename(f).split("_")[0]; run = []
        d = d[d.trial_type.isin(["GO", "STOP"])]
        for r in d.itertuples(index=False):
            out = str(r.TrialOutcome); rt = np.nan if counts else float(r.ReactionTime)
            if r.trial_type == "GO": k = "g" if (out == "SuccessfulGo" and str(r.SubjectResponseCorrectness) == "CorrectResponse") else "x"
            else: k = "s" if out == "SuccessfulStop" else ("f" if out == "UnsuccessfulStop" else None)
            if k is None: continue
            run.append([k, rt, str(r.PresentedStimulusArrowDirection), float(r.StopSignalDelay)])
        S.setdefault(sub, []).append(run)
    return finish(S, counts, rng)


def finish(S, counts, rng):
    if counts: return S
    vals = np.array([t[1] for runs in S.values() for run in runs for t in run if t[0] in "gf" and np.isfinite(t[1]) and t[1] > 0])
    scale = 0.001 if np.median(vals) > 10 else 1.0                      # response times in ms are converted to s
    for runs in S.values():
        for run in runs:
            for t in run:
                t[1] = t[1] * scale if np.isfinite(t[1]) else np.nan
                if rng is not None and t[0] in "gfx": t[1] = float(rng.lognormal(np.log(0.5), 0.25))
    return S


def ok(t, counts=False): return t[0] == "g" and (counts or (np.isfinite(t[1]) and RT_MIN <= t[1] <= RT_MAX))


def events(runs, k=1, counts=False):
    """per kind (f, s, g): list of (RT(n+k) - RT(n-k) in ms, stimulus repeats from n to n+1, RT(n-1) in ms, RT(n+1) in ms); trials
    n-k..n-1 and n+1..n+k are correct go trials with valid RT in the same run; a go trial n must itself be correct with valid RT"""
    acc = {"f": [], "s": [], "g": []}
    for run in runs:
        N = len(run)
        for n, t in enumerate(run):
            kind = t[0] if t[0] in "fs" else ("g" if ok(t, counts) else None)
            if kind is None or n - k < 0 or n + k >= N: continue
            if not all(ok(run[n - j], counts) and ok(run[n + j], counts) for j in range(1, k + 1)): continue
            acc[kind].append(((run[n + k][1] - run[n - k][1]) * 1000, run[n][2] == run[n + 1][2], run[n - 1][1] * 1000, run[n + 1][1] * 1000))
    return acc


def person_values(S):
    """per participant: [dd_failed, dd_successful, failed_minus_successful, the same on stimulus changes, on repetitions, pre (n-1) failed minus
    successful, post (n+1) failed minus successful without baseline, k=2 failed minus successful]"""
    rows, ids = [], []
    for sub, runs in sorted(S.items()):
        a = events(runs)
        if not all(len(a[k]) >= 2 for k in "fsg"): continue
        m = {k: np.mean([e[0] for e in a[k]]) for k in "fsg"}
        def split(rep):
            b = {k: [e[0] for e in a[k] if e[1] == rep] for k in "fsg"}
            return (np.mean(b["f"]) - np.mean(b["s"])) if all(len(b[k]) >= 2 for k in "fs") else np.nan
        pre = np.mean([e[2] for e in a["f"]]) - np.mean([e[2] for e in a["s"]]); post = np.mean([e[3] for e in a["f"]]) - np.mean([e[3] for e in a["s"]])
        a2 = events(runs, k=2); k2 = (np.mean([e[0] for e in a2["f"]]) - np.mean([e[0] for e in a2["s"]])) if all(len(a2[k]) >= 2 for k in "fs") else np.nan
        rows.append([m["f"] - m["g"], m["s"] - m["g"], m["f"] - m["s"], split(False), split(True), pre, post, k2]); ids.append(sub)
    return np.array(rows), ids
NAMES = ["dd_failed", "dd_successful", "failed_minus_successful", "change_failed_minus_successful", "repeat_failed_minus_successful", "pre_failed_minus_successful", "post_failed_minus_successful_no_baseline", "k2_failed_minus_successful"]


def summarize(XA, XB, rng):
    """per sample and pooled (inverse-variance weighted mean of the two sample means); stratified percentile bootstrap"""
    out = {"A_ds004636": {}, "B_ds000030": {}, "pooled": {}}
    for j, nm in enumerate(NAMES):
        va, vb = XA[:, j], XB[:, j]; va, vb = va[~np.isnan(va)], vb[~np.isnan(vb)]
        def pooled(a, b):
            wa, wb = len(a) / a.var(ddof=1), len(b) / b.var(ddof=1); return (wa * a.mean() + wb * b.mean()) / (wa + wb)
        ba = va[rng.integers(0, len(va), (NB, len(va)))]; bb = vb[rng.integers(0, len(vb), (NB, len(vb)))]
        def cell(pt, B, n, v=None):
            c = dict(n=n, mean=r4(pt), CI=[r4(np.quantile(B, .025)), r4(np.quantile(B, .975))])
            if v is not None: c["dz"] = r4(v.mean() / v.std(ddof=1)); c["share_positive"] = r4(float(np.mean(v > 0)))
            return c
        out["A_ds004636"][nm] = cell(va.mean(), ba.mean(1), len(va), va); out["B_ds000030"][nm] = cell(vb.mean(), bb.mean(1), len(vb), vb)
        wa, wb = len(va) / ba.var(axis=1, ddof=1), len(vb) / bb.var(axis=1, ddof=1)
        out["pooled"][nm] = cell(pooled(va, vb), (wa * ba.mean(1) + wb * bb.mean(1)) / (wa + wb), len(va) + len(vb))
    return out


def counts(SA, SB):
    out = {}
    for name, S in (("A_ds004636", SA), ("B_ds000030", SB)):
        rec = []
        for sub, runs in S.items():
            a = events(runs, counts=True); a2 = events(runs, k=2, counts=True)
            nf = sum(t[0] == "f" for run in runs for t in run); ns = sum(t[0] == "s" for run in runs for t in run)
            rec.append(dict(runs=len(runs), trials=sum(len(r) for r in runs), failed=nf, successful=ns, f_k1=len(a["f"]), s_k1=len(a["s"]), g_k1=len(a["g"]), f_k2=len(a2["f"]), s_k2=len(a2["s"]),
                            f_change=sum(not e[1] for e in a["f"]), s_change=sum(not e[1] for e in a["s"])))
        R = pd.DataFrame(rec)
        out[name] = dict(participants=len(R), runs=R.runs.value_counts().to_dict(), median={c: float(R[c].median()) for c in R.columns}, minimum={c: int(R[c].min()) for c in R.columns},
                         p_respond_median=r4(float((R.failed / (R.failed + R.successful)).median())), eligible_k1=int(((R.f_k1 >= 2) & (R.s_k1 >= 2) & (R.g_k1 >= 2)).sum()),
                         eligible_change=int(((R.f_change >= 2) & (R.s_change >= 2)).sum()), eligible_k2=int(((R.f_k2 >= 2) & (R.s_k2 >= 2)).sum()))
    return out


def run(fa, fb, synthetic=False):
    rng = np.random.default_rng(SEED)
    SA = load_a(fa, rng=np.random.default_rng(1) if synthetic else None); SB = load_b(fb, rng=np.random.default_rng(2) if synthetic else None)
    XA, ia = person_values(SA); XB, ib = person_values(SB)
    res = summarize(XA, XB, rng); p = res["pooled"]
    tests = dict(H14_supported=bool(p["failed_minus_successful"]["CI"][0] > 0), H14_contradicted=bool(p["failed_minus_successful"]["CI"][1] < 0),
                 H15_supported=bool(p["change_failed_minus_successful"]["CI"][0] > 0), H16_supported=bool(p["pre_failed_minus_successful"]["CI"][1] < 0),
                 H17_supported=bool(res["A_ds004636"]["failed_minus_successful"]["CI"][0] > 0 and res["B_ds000030"]["failed_minus_successful"]["CI"][0] > 0))
    return dict(synthetic=synthetic, participants=dict(A_ds004636=dict(files=len(SA), eligible=len(ia)), B_ds000030=dict(files=len(SB), eligible=len(ib))), results=res, tests=tests, persons=dict(A=ia, B=ib))


if __name__ == "__main__":
    fa, fb, outp = sys.argv[1:4]
    if "--counts" in sys.argv: r = counts(load_a(fa, counts=True), load_b(fb, counts=True))
    else: r = run(fa, fb, synthetic="--synthetic" in sys.argv)
    json.dump(r, open(outp, "w"), indent=1); print(json.dumps({k: v for k, v in r.items() if k != "persons"}, indent=1)[:3500])
