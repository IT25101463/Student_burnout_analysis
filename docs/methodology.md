# Student Burnout Analysis - Workflow Through Final Reporting

## Completed scope

Stages 1-10 are complete. The Stage 9 group comparison was kept separate so model winners were not
selected inside individual member notebooks, and Stage 10 reports those locked results without
retuning models for presentation.

## Final preprocessing flow

```text
Assigned raw CSV
    -> quality and domain validation
    -> stable row_id assignment
    -> IQR outlier review without automatic deletion
    -> target-specific leakage and feature review
    -> 15 direct predictors
    -> full-precision and realistic-input views
    -> shared 80/20 stratified split
    -> fold-safe encoding/scaling templates
    -> optional fold-safe SMOTE during classification model CV
    -> five-fold cross-validated model selection on training rows only
    -> one final test evaluation in three input-precision conditions
    -> saved metrics, predictions, fitted pipelines, and diagnostic plots
    -> dummy baselines and one authoritative cross-member comparison
    -> README Linear Regression and Logistic Regression reference baselines
    -> Extra Trees classification and Gradient Boosting regression recommendations
```

## Main decisions

- All 2,000 rows are retained because no value was proven invalid.
- `risk_level` is exactly generated from `burnout_score` and the two targets are kept separate.
- `mental_health_index`, `dropout_risk`, grouped fields, and `internet_usage` are excluded
  conservatively to reduce leakage, proxies, and repeated concepts.
- PCA is not used in the main pipeline because the 15 selected predictors remain understandable.
- Targets are never rounded. Only predictors that a future user enters are quantized.
- The realistic deployment condition is realistic training input -> realistic test input.
- Full -> full is an academic reference; full -> realistic is an input-mismatch robustness test.
- The final test set contains only five High-risk observations, so class-specific claims must be cautious.

## Split

- Training: 1,600 rows (Low 1,223; Medium 358; High 19)
- Test: 400 rows (Low 306; Medium 89; High 5)
- `random_state=42`
- stratified by `risk_level`
- identical row IDs for every precision experiment

## Cross-validation rule used in Stage 8

Model notebooks must start from the unscaled split files and place encoding, scaling, optional
SMOTE, and the estimator inside the pipeline passed to GridSearchCV. The demonstration SMOTE and
reference-scaled CSV files must not be used directly for cross-validation.

This rule was followed by all twelve model notebooks. Classification selected between no-SMOTE
and fold-safe SMOTE using CV macro F1. Regression selected configurations using CV RMSE. The final
test set was used only after configuration selection.

## Reproduction

Run the seven preprocessing notebooks in this order:

1. `IT25100604_Data_Cleaning.ipynb`
2. `IT25100885_Outlier_Removal.ipynb`
3. `IT25101235_Feature_Engineering.ipynb`
4. `IT25101463_Encoding.ipynb`
5. `IT25101414_Scaling.ipynb`
6. `IT25100689_Class_Balancing.ipynb`
7. `group_pipeline.ipynb`

The builder and clean-run executor are available at `archive/build_scripts/build_stages_1_to_7.py` (kept for reference; written for the old folder layout).

Then run the six notebooks in `notebooks/model_training/classification/` and the six notebooks in
`notebooks/model_training/regression/`. Their reproducible builder and executor is
`archive/build_scripts/build_stage8_models.py`.

Stage 9 selected Extra Trees for classification because it combined near-best realistic CV macro
F1, the best realistic test macro F1, and a comparatively small overfitting gap. Gradient Boosting
was selected for regression because its CV RMSE was effectively tied with the best result, its
realistic test RMSE was lowest, and its overfitting gap was small.

Stage 10 produced `reports/final_report/2026-Y2-S1-MTR-02.docx`: an 11-page report using the supplied cover-page
structure and Times New Roman throughout. It includes the required ethical discussion, AI-tool
disclosure, member reflections, references, and viva guidance based on the locked results.
