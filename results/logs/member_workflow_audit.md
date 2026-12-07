# Member Workflow and ZIP Comparison Audit

## Scope and method

This audit compares `Student_burnout_analysis.zip` with the rebuilt workspace and the requirements
in the ZIP's `Model_Training_README.md`. Notebook JSON, stored execution state, expected filenames,
model-result tables, plots, and saved pipelines were checked. A clean stored notebook does not prove
scientific validity by itself; methodology was also checked against the shared split, fold-fitted
preprocessing, target-leakage exclusions, CV-only selection, and one-time final-test evaluation.

## Member-by-member status

| Member | Original ZIP coverage | Rebuilt workflow | Rebuilt evidence |
|---|---|---|---|
| IT25100604 | REVIEW: classification: stored error; classification: partially/unexecuted | PASS | 11 tables, 4 plots, 4 pipelines |
| IT25100689 | REVIEW: classification: partially/unexecuted | PASS | 11 tables, 4 plots, 4 pipelines |
| IT25100885 | REVIEW: preprocessing: partially/unexecuted; classification: partially/unexecuted; regression: invalid notebook JSON | PASS | 11 tables, 4 plots, 4 pipelines |
| IT25101235 | PASS | PASS | 11 tables, 4 plots, 4 pipelines |
| IT25101414 | REVIEW: classification: partially/unexecuted | PASS | 11 tables, 4 plots, 4 pipelines |
| IT25101463 | REVIEW: missing classification, regression | PASS | 11 tables, 4 plots, 4 pipelines |

## Original ZIP findings

- All six preprocessing notebooks are present.
- The ZIP is **not complete for member IT25101463**: both assigned model notebooks are absent.
- The baseline folder contains only `.gitkeep`; the required Linear Regression and Logistic
  Regression baseline notebooks are absent.
- `group_pipeline.ipynb` is at repository root although the documented structure places it under
  `notebooks/`.
- Duplicate/ambiguous notebooks exist for KNN and SVM, and checkpoint files are included.
- Repository metadata (`.git`), IDE metadata, a swap file, and checkpoint artifacts are bundled;
  these are submission noise and should not be included in a clean university ZIP.
- ZIP notebooks with stored error outputs: 3.
- ZIP notebooks not fully executed: 6.

## Rebuilt workspace findings

- All six preprocessing notebooks and all twelve assigned model notebooks are present.
- All inspected workspace notebooks have 0 stored error outputs.
- Notebooks not fully executed: none.
- Each member has model result tables, diagnostic plots, and four saved pipelines (classification
  full/realistic plus regression full/realistic).
- One shared 1,600/400 stratified split is reused across experiments.
- Classification excludes `burnout_score`; regression excludes both targets from predictors.
- Encoding/scaling and optional SMOTE are fitted inside CV pipelines; the test set is not used for
  feature, balancing, hyperparameter, or model selection.
- The README-required Logistic Regression and Linear Regression baselines are now implemented in
  separate, executed notebooks. Dummy baselines remain as lower-bound checks.
- Supplementary EDA now covers the useful plot families that existed in the ZIP without changing
  the locked preprocessing or model decisions.

## Verdict

The original ZIP should **not** be submitted as-is because it is incomplete for IT25101463, omits
both specified baseline notebooks, has an inconsistent group-pipeline path, and contains avoidable
development artifacts. The rebuilt workspace is structurally complete and methodologically aligned
with the README. Its strongest remaining limitation is the dataset itself: only 24 High-risk rows
exist (19 train, 5 test), so High-risk performance is too uncertain for clinical or deployment claims.
