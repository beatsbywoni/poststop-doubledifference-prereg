#!/usr/bin/env python3
"""Counts in the stop-signal event files of OpenNeuro ds004636 that use no response time (run before the registration).
The column response_time is not read. Usage: python3 counts_no_rt.py <events folder> OUT.json"""
import glob, json, os, sys
import numpy as np, pandas as pd
COLS = ["onset", "duration", "SS_delay", "correct_response", "key_press", "stopped", "trial_type", "worker_id"]
rec = []; header = None
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*_events.tsv"))):
    header = header or open(f).readline().strip().split("\t")
    d = pd.read_csv(f, sep="\t", usecols=lambda c: c in COLS)
    sub = os.path.basename(f).split("_")[0]; tt = d.trial_type.astype(str).to_numpy(); n = len(d)
    go = tt == "go"; fs = tt == "stop_failure"; ss = tt == "stop_success"
    resp_ok = (d.key_press.to_numpy() == d.correct_response.to_numpy()) & go
    def flank(mask, k=1): return int(sum(mask[i] and all(i - j >= 0 and i + j < n and resp_ok[i - j] and resp_ok[i + j] for j in range(1, k + 1)) for i in range(n)))
    cr = d.correct_response.to_numpy()
    rep = lambda mask: int(sum(mask[i] and 0 < i < n - 1 and resp_ok[i - 1] and resp_ok[i + 1] and cr[i] == cr[i + 1] for i in range(n)))
    rec.append(dict(sub=sub, file=os.path.basename(f), n=n, other_types=sorted(set(tt) - {"go", "stop_failure", "stop_success"}), go=int(go.sum()), fail=int(fs.sum()), succ=int(ss.sum()),
                    go_correct=int(resp_ok.sum()), go_omit=int((go & (d.key_press.to_numpy() == -1)).sum()),
                    fail_k1=flank(fs), succ_k1=flank(ss), go_k1=flank(resp_ok), fail_k2=flank(fs, 2), succ_k2=flank(ss, 2), go_k2=flank(resp_ok, 2),
                    fail_k1_rep=rep(fs), succ_k1_rep=rep(ss), ssd_levels=int(d.SS_delay[fs | ss].nunique()), soa_median=float(np.median(np.diff(d.onset.to_numpy()))),
                    corr_resp_values=sorted(map(str, pd.unique(cr)))[:6]))
R = pd.DataFrame(rec); med = lambda c: float(R[c].median())
summ = dict(header=header, files=len(R), subjects=int(R["sub"].nunique()), files_per_subject=R.groupby("sub").size().value_counts().to_dict(),
            other_types=sorted({x for r in rec for x in r["other_types"]}), corr_resp_values=sorted({x for r in rec for x in r["corr_resp_values"]}),
            median={c: med(c) for c in ("n", "go", "fail", "succ", "go_correct", "go_omit", "fail_k1", "succ_k1", "go_k1", "fail_k2", "succ_k2", "go_k2", "fail_k1_rep", "succ_k1_rep", "ssd_levels", "soa_median")},
            minimum={c: int(R[c].min()) for c in ("n", "fail", "succ", "fail_k1", "succ_k1", "fail_k2", "succ_k2")},
            p_respond_median=float((R.fail / (R.fail + R.succ)).median()), p_respond_range=[float((R.fail / (R.fail + R.succ)).min()), float((R.fail / (R.fail + R.succ)).max())],
            n_fail_k1_ge2_and_succ_k1_ge2=int(((R.fail_k1 >= 2) & (R.succ_k1 >= 2)).sum()), n_k2_ge2=int(((R.fail_k2 >= 2) & (R.succ_k2 >= 2)).sum()),
            n_k1_ge5=int(((R.fail_k1 >= 5) & (R.succ_k1 >= 5)).sum()))
json.dump(dict(summary=summ, files=rec), open(sys.argv[2], "w"), indent=1); print(json.dumps(summ, indent=1))
