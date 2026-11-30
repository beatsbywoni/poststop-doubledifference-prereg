# Preregistration of Study 5: double difference after failed and successful stops in two public data sets

Files:
- `PREREGISTRATION_study5.md`: hypotheses, scores, decision rules, what was seen before the registration.
- `study5_confirmatory.py`: the registered analysis code (also computes the counts that use no response time, `--counts`, and a pipeline test with random response times, `--synthetic`).
- `counts_no_rt.py`, `counts_no_rt.json`: earlier counts for sample A that use no response time.
- `counts_no_rt_both.json`: counts for both samples that use no response time.
- `synthetic_test.json`: output of the pipeline test with random response times.
- `power_from_sro.py`, `power_from_sro.json`: power from data analyzed earlier (needs the code of the earlier studies of this project).
- `SHA256SUMS`: checksums of the files above.

Data: OpenNeuro ds004636 (commit 769186fe1b185fae16437f380bfebd56edf7acd7 of the GitHub mirror) and ds000030 (commit 4070b6eea231517bfeff42527a46d9d166ac4e13), stop-signal events files. Run: `python3 study5_confirmatory.py <ds004636 events folder> <ds000030 events folder> results_study5.json`.
