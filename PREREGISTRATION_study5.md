# Preregistration: Is slowing after stop signals larger after failed stops? A confirmatory test of the double difference in two public data sets (Study 5)

Author: Hongwon Jeong (Center for Creative Convergence Education, Hanyang University ERICA; beatsbywoni@hanyang.ac.kr; ORCID 0009-0003-7908-7478)
Written: 30 November 2026. Type: analysis plan registered before the analysis of existing, public data (secondary data).

## 1. Background and what is already known

In earlier studies of this project (Studies 1 to 3; stop-signal data of Hedge et al., 2018, and of the Self-Regulation Ontology, Eisenberg et al., 2019), go responses at the trial after a stop signal were slowed more after failed than after successful stops when the go trial before the stop trial served as baseline (the double difference of Bissett & Logan, 2011). Those analyses were exploratory: the registered tests of Studies 2 and 3 used other scores. Known when this registration was written (all from the earlier samples, none from the data of this registration):

- Double difference, failed minus successful at n + 1: 19.8 ms (Study 3, n = 358), 20.8 and 12.6 ms (Study 2), 38.2 and 8.7 ms (Study 1); pooled 19.2 ms (SE 1.65).
- By stimulus transition from n to n + 1 (Study 3): 23.7 ms [18.7, 28.7] when the stimulus changed, 5.3 ms [-4.2, 14.9] when it repeated.
- The go trial before a failed stop was about 22 ms faster than the go trial before a successful stop (Study 3), so the contrast without a baseline was about -4 ms.
- With symmetric baselines two trials away, RT(n + 2) - RT(n - 2), the difference reversed (-10.2 ms in Study 3).

This registration tests the main result in data that I have not analyzed.

## 2. Data

- **Sample A.** OpenNeuro ds004636 (Bissett et al., 2024, Scientific Data), task `stopSignal`, events files of all participants (106 files of 105 participants), taken from the GitHub mirror `OpenNeuroDatasets/ds004636` at commit 769186fe1b185fae16437f380bfebd56edf7acd7. Adults tested in an MRI scanner; a median of 125 trials per run with about 40% stop trials; two response keys.
- **Sample B.** OpenNeuro ds000030 (UCLA Consortium for Neuropsychiatric Phenomics; Poldrack et al., 2016), participants with diagnosis CONTROL in `participants.tsv` (130 listed; 127 with stop-signal files), tasks `stopsignal` (scanner) and `stopsignaltraining` (session before the scan), from `OpenNeuroDatasets/ds000030` at commit 4070b6eea231517bfeff42527a46d9d166ac4e13. Each session has 128 trials with 25% stop trials; the go stimulus is a left or right arrow and the stop signal is a tone. The two sessions of a participant are treated as two runs. The files of participants with other diagnoses were not downloaded and are not analyzed.

Both data sets are public (CC0). No data are collected.

## 3. What has been seen of these data before this registration

- The repository file lists, `dataset_description.json`, `participants.tsv`, the sidecar `task-stopSignal_events.json`, and `task-stopsignal_bold.json`.
- The column names of the events files, and the first eight rows of one file of sample B (sub-10159, scanner session) printed with the response-time column removed.
- Counts that use no response time, computed by scripts that do not read the response-time columns (`counts_no_rt.py`, an earlier script for sample A, and `study5_confirmatory.py --counts`; outputs `counts_no_rt.json` and `counts_no_rt_both.json` in this registration): numbers of trials, of failed and successful stops, of events with correct go trials before and after, the probability of responding on stop trials, and the number of participants who meet the inclusion rule on counts (104 of 105 in A, 125 of 127 in B).
- The registered code was run once with every response time replaced by a random number (`--synthetic`; output `synthetic_test.json`), to check that it runs.
- No response time of either data set has been displayed, summarized, or analyzed. The file `suggested_exclusions.csv` of ds004636 could not be obtained (it is stored outside the git mirror) and is not used.

## 4. Scores

Trials: correct go trials (correct key; response time from 0.15 to 3 s), failed stops (a response on a stop trial), and successful stops. Response times stored in ms are converted to s (rule in the code: median above 10).

An event is a trial n (failed stop, successful stop, or correct go trial with valid response time) whose trials n - 1 and n + 1 are correct go trials with valid response time in the same run. For each participant and kind of event, the change is the mean of RT(n + 1) - RT(n - 1). Slowing after a kind of stop trial is its change minus the change around go trials (double difference). The quantity of interest is **failed minus successful**, in which the go trials cancel. A participant is included with at least two events of each of the three kinds.

Pooled estimate over the two samples: inverse-variance weighted mean of the two sample means (weights n / variance of the participant values). Intervals: 95% percentile bootstrap, 10,000 resamples of participants within each sample (seed 20261260).

## 5. Hypotheses and decision rules

- **H14 (primary).** Failed minus successful > 0 in the pooled estimate. Supported if the lower limit of the 95% interval is above 0; contradicted if the upper limit is below 0; otherwise inconclusive.
- **H15 (secondary).** On events in which the stimulus of trial n + 1 differs from that of trial n (sample B: arrow direction; sample A: the required response, the only stimulus information in the files), failed minus successful > 0 in the pooled estimate (participants with at least two failed and two successful events of this kind). Supported if the lower 95% limit is above 0.
- **H16 (secondary, premise).** The go trial before a failed stop is faster than the go trial before a successful stop: RT(n - 1), failed minus successful < 0 in the pooled estimate. Supported if the upper 95% limit is below 0.
- **H17 (secondary).** H14 holds in each sample separately (lower 95% limit above 0 in A and in B).

Numbering continues from the earlier registrations of this project (H1 to H13).

## 6. Descriptive analyses (no tests)

Slowing after failed and after successful stops separately; failed minus successful on stimulus repetitions; the contrast without a baseline, RT(n + 1) after failed minus after successful stops; the symmetric contrast two trials away, RT(n + 2) - RT(n - 2), for participants with at least two failed and two successful events with correct go trials at n - 2 to n + 2 (expected to be few: a median of 3 to 5 events per kind); Cohen's d_z and the share of participants with a positive value. Any further analysis will be labeled exploratory.

## 7. Power

Estimated from data already analyzed (Study 3), cut to the length of the new samples (`power_from_sro.py`, `power_from_sro.json`): d_z of about 0.26 (sample A) and 0.36 (sample B); power of H14 about .998, of H15 not computed, of H17 about .77. H17 may therefore fail through sample A alone even if the effect is as large as before.

## 8. Analysis code

`study5_confirmatory.py` (this registration) computes every registered quantity and writes the decisions. It will be run unchanged on the two folders of events files. Deviations, if any become necessary, will be reported as such with the registered result.

## 9. Notes on the samples

Both tasks were run in or around an MRI scanner with variable intervals between trials, and they are shorter than the tasks of Studies 1 to 3, so each participant contributes a median of 8 (A) and 11 to 12 (B) events per kind. The stop signal is visual in A and auditory in B. Sample A was collected by a group that overlaps with the authors of the Self-Regulation Ontology; its participants were recruited locally, and whether any of them also took part in the online sample of Studies 2 and 3 is not stated in the data descriptor.

## References

Bissett, P. G., & Logan, G. D. (2011). Balancing cognitive demands: Control adjustments in the stop-signal paradigm. Journal of Experimental Psychology: Learning, Memory, and Cognition, 37(2), 392-404.
Bissett, P. G., Eisenberg, I. W., Shim, S., et al. (2024). Cognitive tasks, anatomical MRI, and functional MRI data evaluating the construct of self-regulation. Scientific Data, 11, 809.
Eisenberg, I. W., et al. (2019). Uncovering the structure of self-regulation through data-driven ontology discovery. Nature Communications, 10, 2319.
Hedge, C., Powell, G., & Sumner, P. (2018). The reliability paradox. Behavior Research Methods, 50, 1166-1186.
Poldrack, R. A., et al. (2016). A phenome-wide examination of neural and cognitive function. Scientific Data, 3, 160110.
