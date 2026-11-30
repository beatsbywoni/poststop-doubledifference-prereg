#!/usr/bin/env python3
"""Power for the registered tests of Study 5, from data already analyzed (Study 3). Sample A is mimicked by the first 125 trials
of each participant's run with 40% stop signals, sample B by the first 256 trials of the run with 20% stop signals; samples of
104 and 125 participants are drawn with replacement and the pooled test of the registration is applied (95% interval above 0).
Usage: python3 power_from_sro.py <SRO Data folder> <results_study3.json> OUT.json"""
import importlib.util, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ah", os.path.join(HERE, "..", "study3", "addendum_h.py")); AH = importlib.util.module_from_spec(spec); spec.loader.exec_module(AH)
ps = json.load(open(sys.argv[2]))["persons"]; S = AH.S3.load_holdout(sys.argv[1]); va, vb = [], []
for p in ps:
    rows = S[p]; pr = AH.run_prob(rows)
    for b, n, v in ((max(pr, key=pr.get), 125, va), (min(pr, key=pr.get), 256, vb)):
        a = AH.diffs([r for r in rows if r[0] == b][:n])
        v.append(np.mean(a["f"]) - np.mean(a["s"]) if all(len(a[k]) >= 2 for k in ("f", "s")) else np.nan)
va, vb = np.array(va), np.array(vb); va, vb = va[~np.isnan(va)], vb[~np.isnan(vb)]; rng = np.random.default_rng(20261250); R = 4000; hit = {"pooled": 0, "A": 0, "B": 0, "both": 0}
for _ in range(R):
    a = rng.choice(va, 104); b = rng.choice(vb, 125); ba = a[rng.integers(0, 104, (500, 104))]; bb = b[rng.integers(0, 125, (500, 125))]
    wa, wb = 104 / ba.var(axis=1, ddof=1), 125 / bb.var(axis=1, ddof=1); lo = np.quantile((wa * ba.mean(1) + wb * bb.mean(1)) / (wa + wb), .025)
    la, lb = np.quantile(ba.mean(1), .025), np.quantile(bb.mean(1), .025)
    hit["pooled"] += lo > 0; hit["A"] += la > 0; hit["B"] += lb > 0; hit["both"] += (la > 0) and (lb > 0)
out = dict(A=dict(n=len(va), mean=float(va.mean()), sd=float(va.std(ddof=1)), dz=float(va.mean() / va.std(ddof=1))), B=dict(n=len(vb), mean=float(vb.mean()), sd=float(vb.std(ddof=1)), dz=float(vb.mean() / vb.std(ddof=1))),
           power={k: v / R for k, v in hit.items()})
json.dump(out, open(sys.argv[3], "w"), indent=1); print(out)
