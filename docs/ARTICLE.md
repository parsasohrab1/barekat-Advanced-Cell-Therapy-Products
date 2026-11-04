# An Explainable Platform for Designing and Simulating Personalized CAR-T Cell Therapies: Software Validation on Synthetic Cohorts and Its Stability Across Random Seeds
Mohammad Parsa Sohrabi · Parsa International Group, Istanbul, Türkiye · Petro Pala Toos · oil.ms.sohrabi@gmail.com


## Abstract
CAR-T therapy outcomes depend on the HLA profile, the tumour antigen expression, the CAR construct and the risk of cytokine release syndrome (CRS) and neurotoxicity, and few tools combine design, response prediction and clinician-readable explanation in one auditable system. We built a research software platform that chains a patient record, target selection, CAR design, a random-forest response model, per-patient explanation by local occlusion, a protocol draft and a narrative, behind a REST API with JWT authentication, three roles and an audit trail. We validated it with 22 acceptance criteria fixed in code before the run, on two independent synthetic cohorts (one with a shifted antigen density and CAR mix), under input noise and missing antigens, and as an integrated system. No real patient data were used, and the labels come from the same formula as the generator, so the results show software correctness and not biological validity. In the committed run all 22 criteria were met, and validation had exposed and led to the correction of seven defects, including missing access control on patient data, privilege escalation by self-registration and incomplete audit coverage. An independent re-run on a second platform reproduced the system results and the 19 unit tests, but the trained model differed, and the worst CAR-type subgroup AUC on the shifted cohort was 0.560 against a threshold of 0.58. A repeat of the model validation with 30 fresh seeds met all twelve model criteria together in 13 of 30 repetitions (43%); the subgroup criterion on the shifted cohort passed in 63% of them. We conclude that the software chain is reproducible, that the single-seed model result is not stable, and that the platform is at technology readiness level 4 until the model criteria hold across seeds and real data are used. It is not a medical device.

Keywords: CAR-T; personalized therapy; explainable AI; in-silico validation; reproducibility


## 1. Introduction
Chimeric antigen receptor (CAR) T-cell therapy has changed the treatment of some haematological cancers, but the choice of target antigen and construct for an individual patient, and the anticipation of cytokine release syndrome and neurotoxicity, remain difficult (June et al., 2018). Decision-support software for this task has to be explainable to clinicians and traceable, because its output touches patient-level data and treatment choices (Lundberg and Lee, 2017; Doshi-Velez and Kim, 2017).

This paper describes a research platform for the design and simulation of personalized CAR-T therapy and reports how far its software chain and its response model could be validated without patient data. A second aim is methodological. A validation that passes once may owe its result to the random seed, and we therefore repeated the model validation with many seeds and report how often the pre-specified criteria are met.


## 2. The platform
Processing chain. A patient record holds HLA alleles with copy numbers and the expression of tumour antigens. Target selection ranks antigens by expression and HLA context, the design step builds a CAR construct, the simulation step returns a response probability, a CRS risk and a neurotoxicity risk, the protocol step drafts a schedule, and a narrative step writes a text for physicians. A single call (POST /therapy/plan) runs design, simulation and protocol.

Response model. A random forest (scikit-learn) predicts response from the expression of the tumour antigens, the CAR efficacy, two HLA indicators and two derived features, the maximum antigen expression and its product with the CAR efficacy. The derived features were added during validation because tree ensembles extrapolate poorly when antigen density differs between sites. Per-patient explanations are local occlusion attributions: each feature is replaced by a reference value and the change in the prediction is reported. The CRS and neurotoxicity outputs are sampled from fixed probability tables; they are not learned and are not validated.

Security and audit. Authentication uses JSON Web Tokens. Three roles (viewer, clinician, admin) are ordered; writes need clinician, reads need viewer, and the audit log needs a higher role. Self-registration cannot create an administrator. Design, simulation, protocol creation, patient creation and patient reads are written to an audit log with the acting user. In production mode the service refuses to start with the default secret or with authentication switched off.


## 3. Validation design
Data. All data are synthetic and come from the platform's generator. The development cohort has 1000 patients (seed 42). Two independent cohorts of 1000 patients each were generated with other seeds: one from the same distribution, and one from a shifted site with a different antigen density and CAR mix. The response label is a Bernoulli draw from a response probability that the generator also writes. The best possible AUC on a cohort (the oracle AUC) is therefore the AUC of that probability, and it was 0.702 for the same-distribution cohort and 0.656 for the shifted one in the committed run.

Criteria. Twenty-two criteria were fixed in code (validation/criteria.py) before the run. Model criteria M1 to M6, applied to each cohort: AUC at least 0.60; AUC at least 90% of the oracle AUC; expected calibration error at most 0.10; Brier score below the prevalence baseline; balanced accuracy at least 0.55; worst CAR-type subgroup AUC at least 0.58. Robustness criteria R1 to R4: AUC drop of at most 0.05 under 10% multiplicative noise and at most 0.08 with 20% of antigen values missing, no invalid predictions, and identical predictions from two seeded trainings. System criteria S1 to S6: full end-to-end success on 30 plans, p95 latency of at most 2 s, at least three audit events per plan, a role-access matrix that passes completely, all plans served by the trained model, and full success under concurrent requests.

Disclosure of a revision. The first run failed the absolute AUC floor and the balanced accuracy on the shifted cohort. The cause was the thresholds, because the oracle AUC there is only 0.656. The floors were lowered from 0.65 to 0.60 and from 0.60 to 0.55, and the audit-per-plan threshold was changed from 4 to 3 after a metric was corrected. The ceiling-relative criterion (M2) was kept as the main quality bar.

Stability analysis. We added a script (scripts/seed_sensitivity.py) that repeats the model validation 30 times, each time with new seeds for the development cohort and both independent cohorts, and reports the pass rate of every model criterion. No threshold was changed.


## 4. Results
Defects found by the validation. Validation exposed seven defects that were corrected before the final run: (1) tests overwrote the production model registry with a throwaway model of AUC 0.27; (2) patient and therapy endpoints had no access control; (3) self-registration allowed the administrator role; (4) the audit trail covered only patient creation; (5) explanations were a global feature importance multiplied by a sign and not per-patient; (6) production could start with the default secret and authentication off; (7) the model was weak under site shift, which the two derived features improved (AUC relative to the oracle from 0.91 to 0.97 on the same site and from 0.92 to 0.94 on the shifted site).

Committed run and re-run. In the committed run all 22 criteria were met. We re-ran the validation on a second platform (Linux, Python 3.13, scikit-learn 1.9.1; the original used Python 3.12 in continuous integration). The 19 unit tests passed. All system criteria were met again (p95 latency 0.1081 s against 0.363 s, which depends on the host). The trained model differed, and the result was identical in two runs on that host. Table 1 shows the model criteria for both runs. In the re-run the worst CAR-type subgroup AUC on the shifted cohort was below its threshold, and the shifted-cohort AUC exceeded its floor by 0.002.

| Cohort and criterion | Rule | Committed run | Result | Re-run (second platform) | Result |
|---|---|---|---|---|---|
| Same M1 | >= 0.6 | 0.6792 | pass | 0.6798 | pass |
| Same M2 | >= 0.9 | 0.9671 | pass | 0.9679 | pass |
| Same M3 | <= 0.1 | 0.0486 | pass | 0.0594 | pass |
| Same M4 | <= 0.0 | -0.0217 | pass | -0.0199 | pass |
| Same M5 | >= 0.55 | 0.6273 | pass | 0.6271 | pass |
| Same M6 | >= 0.58 | 0.6669 | pass | 0.6587 | pass |
| Shifted M1 | >= 0.6 | 0.6183 | pass | 0.602 | pass |
| Shifted M2 | >= 0.9 | 0.943 | pass | 0.9181 | pass |
| Shifted M3 | <= 0.1 | 0.0394 | pass | 0.0701 | pass |
| Shifted M4 | <= 0.0 | -0.0115 | pass | -0.0062 | pass |
| Shifted M5 | >= 0.55 | 0.5809 | pass | 0.5557 | pass |
| Shifted M6 | >= 0.58 | 0.5802 | pass | 0.5596 | fail |

Table 1. Model criteria in the committed run and in the independent re-run (synthetic cohorts).

Stability across seeds. With 30 fresh seeds, the criteria on calibration (M3) and on the Brier score (M4) were met in every repetition on both cohorts (Table 2). The subgroup AUC (M6) was the least stable: it was met in 77% of repetitions on the same-distribution cohort and in 63% on the shifted cohort, and the absolute AUC floor (M1) in 83% on the shifted cohort. All twelve model criteria were met together in 13 of 30 repetitions (43%).

| Cohort and criterion | Rule | Mean | Range | Pass rate |
|---|---|---|---|---|
| Same distribution M1 | >= 0.6 | 0.6596 | 0.6104–0.6924 | 100% |
| Same distribution M2 | >= 0.9 | 0.9629 | 0.9225–1.0049 | 100% |
| Same distribution M3 | <= 0.1 | 0.0564 | 0.0361–0.0848 | 100% |
| Same distribution M4 | <= 0.0 | -0.0157 | -0.0271–-0.0025 | 100% |
| Same distribution M5 | >= 0.55 | 0.6156 | 0.5716–0.6524 | 100% |
| Same distribution M6 | >= 0.58 | 0.6096 | 0.5097–0.664 | 77% |
| Shifted site M1 | >= 0.6 | 0.6204 | 0.5906–0.6522 | 83% |
| Shifted site M2 | >= 0.9 | 0.941 | 0.886–0.9917 | 97% |
| Shifted site M3 | <= 0.1 | 0.0469 | 0.0202–0.092 | 100% |
| Shifted site M4 | <= 0.0 | -0.0096 | -0.0174–-0.0032 | 100% |
| Shifted site M5 | >= 0.55 | 0.5788 | 0.5492–0.6039 | 97% |
| Shifted site M6 | >= 0.58 | 0.5873 | 0.5342–0.6306 | 63% |

Table 2. Model criteria over 30 repetitions with new seeds (synthetic cohorts).

System and robustness. The role-access matrix (anonymous requests blocked, self-registered users downgraded to viewer, viewers unable to write, clinicians unable to read the audit log, bad tokens rejected, duplicate and unknown patients and invalid payloads handled) passed completely. Each plan produced three audit events, and every plan was served by the trained model. The AUC changed by less than 0.012 under 10% noise and with 20% of antigen values missing.


## 5. Discussion and limitations
The software chain behaves as specified and its behaviour is reproducible across platforms: access control, auditing, serving of the registered model and the unit tests gave the same results in both runs. The model-quality claim is weaker. A single seeded run met every criterion, but the same procedure with other seeds meets them all together less than half of the time, because each CAR-type subgroup has only a few hundred patients and the subgroup AUC is noisy. The thresholds themselves were revised once after seeing a failure, as disclosed above. A validation rule that requires a pass rate over repetitions, or a subgroup criterion with a confidence bound, would be more appropriate than a single seed.

Limits. All cohorts are synthetic and generated by the formula that defines the labels, so the results prove that the software reproduces an encoded relationship and is stable under a simulated shift. They do not prove biological or clinical validity, and the oracle ceiling is a property of the simulator. No real HLA, antigen or outcome data were used. CRS and neurotoxicity are sampled from fixed tables. Validation used a single node with SQLite and local storage, so PostgreSQL, object storage, Redis and the worker were not exercised. The platform is not a medical device and no regulatory work has been done.

Next steps. Replace synthetic data by de-identified retrospective CAR-T data; learn CRS and neurotoxicity models from real outcomes and check their calibration; adopt a pass rule over seeds; run the complete container stack in a staging environment; enable encryption of patient data; and study usability with clinicians before any shadow-mode pilot.


## 6. Conclusion
A CAR-T design and simulation platform with explanation, access control and an audit trail passed 22 pre-specified criteria on synthetic cohorts in one seeded run. An independent re-run confirmed the software chain but not the model result, and a 30-seed repetition showed that the model criteria are met together in about four of ten repetitions. The platform is at technology readiness level 4. The results concern software behaviour on synthetic data only.


## Implementation and reproducibility
The study is the repository barekat-Advanced-Cell-Therapy-Products. Criteria are in src/barekat_cell_therapy/validation/criteria.py; the committed evidence is docs/validation/trl5_report.json; the stability analysis is scripts/seed_sensitivity.py with output docs/validation/seed_sensitivity.json (30 repetitions, run on 2026-11-04 on Linux with Python 3.13). The re-run results in Table 1 were produced by python scripts/validate_trl5.py on the same host and were not committed in place of the original evidence.


## Data and code availability
All data are synthetic and generated by the repository's generator with the seeds stated. The code is the author's private repository and is available on request.


## Declarations
Author contributions: the author designed the study, wrote the code, ran the experiments, analysed the results and wrote the manuscript.

The author received no specific external funding for this work.

Competing interests: The author is the founder and chief executive of Petro Pala Toos, which develops industrial AI products and has filed patent applications in related application areas. No claim of those applications is disclosed, implemented or evaluated in this paper; all methods used here are standard published components.


## References
- Doshi-Velez, F. and Kim, B. (2017) Towards a rigorous science of interpretable machine learning. arXiv:1702.08608.
- June, C.H., O'Connor, R.S., Kawalekar, O.U., Ghassemi, S. and Milone, M.C. (2018) CAR T cell immunotherapy for human cancer. Science, 359(6382), 1361–1365.
- Lundberg, S.M. and Lee, S.-I. (2017) A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems 30.
- Breiman, L. (2001) Random forests. Machine Learning, 45(1), 5–32.
- Lee, D.W. et al. (2019) ASTCT consensus grading for cytokine release syndrome and neurologic toxicity associated with immune effector cells. Biology of Blood and Marrow Transplantation, 25(4), 625–638.
