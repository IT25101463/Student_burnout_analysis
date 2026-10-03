# Student Burnout Analysis - Rebuild Workspace

This folder is a clean rebuild of the student burnout project. The original project remains unchanged.

The rebuild prioritizes:

- correct and explainable preprocessing decisions;
- realistic user-entered predictor values;
- leakage-safe validation;
- simple models and small, understandable tuning grids;
- honest discussion of overfitting, class imbalance, limitations, and failed approaches;
- reproducible notebooks that can be explained during the viva.

## Current status

Stages 0-10 are complete:

- the clean directory structure and reproducible environment notes are present;
- the supplied raw dataset is preserved without modification;
- all six individual preprocessing notebooks and the integrated group pipeline ran successfully;
- every code cell executed and no notebook contains a stored error;
- all 2,000 observations were retained after quality and outlier review;
- 15 direct predictors were selected for both target-specific tasks;
- full-precision and realistic-input predictor views were created with unchanged targets;
- one traceable 1,600/400 stratified split is shared by every experiment;
- reference scaling and SMOTE outputs are clearly marked as demonstrations, not CV inputs;
- all integrated validation checks passed;
- all six classification and six regression notebooks ran successfully;
- model selection used five-fold cross-validation on training data only;
- encoding, scaling, and optional SMOTE were fitted inside each cross-validation fold;
- every model was evaluated under full/full, realistic/realistic, and full/realistic precision conditions;
- fitted pipelines, predictions, metrics, tuning tables, and diagnostic plots were saved.
- all member results were compared against simple dummy baselines without retuning on the test set;
- the README-required Logistic Regression and Linear Regression baselines were implemented in
  separate executed notebooks and added to extended comparison tables;
- supplementary EDA restored numeric, categorical, categorical-vs-target, feature-type,
  correlation, and encoding visualizations found in the original ZIP;
- Extra Trees was selected as the most defensible classifier;
- Gradient Boosting was selected as the most defensible regressor.
- the final 11-page Stage 10 report follows the supplied cover-page structure, uses Times New Roman throughout, and includes all nine required sections.

The completed report is `report/2026-Y2-S1-MTR-02.docx`. It was generated from the locked Stage 9 conclusions and visually checked after rendering in Microsoft Word.

## Raw dataset

`data/raw/student_burnout_sample_2000.csv`

The raw file must never be overwritten. Every later dataset will be written to `results/outputs/`.

## Completed primary preprocessing notebooks

1. `notebooks/IT25100604_Data_Cleaning.ipynb`
2. `notebooks/IT25100885_Outlier_Removal.ipynb`
3. `notebooks/IT25101235_Feature_Engineering.ipynb`
4. `notebooks/IT25101463_Encoding.ipynb`
5. `notebooks/IT25101414_Scaling.ipynb`
6. `notebooks/IT25100689_Class_Balancing.ipynb`
7. `notebooks/group_pipeline.ipynb`

## Completed classification notebooks

- `IT25100604_XGBoost_Classifier.ipynb`
- `IT25100689_KNN_Classifier.ipynb`
- `IT25100885_LightGBM_Classifier.ipynb`
- `IT25101235_RandomForest_Classifier.ipynb`
- `IT25101414_SVM_Classifier.ipynb`
- `IT25101463_ExtraTrees_Classifier.ipynb`

No-SMOTE comparisons will be kept inside the relevant primary notebook instead of creating ambiguous duplicate notebooks.

## Completed regression notebooks

- `IT25100604_RandomForest_Regressor.ipynb`
- `IT25100689_SVR_Regressor.ipynb`
- `IT25100885_ExtraTrees_Regressor.ipynb`
- `IT25101235_GradientBoosting_Regressor.ipynb`
- `IT25101414_XGBoost_Regressor.ipynb`
- `IT25101463_LightGBM_Regressor.ipynb`

## Stage 8 outputs

- Model tables and predictions: `results/model_results/`
- Diagnostic plots: `results/model_visualizations/`
- Reusable fitted pipelines: `results/saved_models/`
- Stage summary: `results/logs/stage8_model_training_summary.md`
- Rebuild/execution script: `scripts/build_stage8_models.py`

## Stage 9 outputs

- Executed comparison notebook: `notebooks/Stage9_Group_Model_Comparison.ipynb`
- Authoritative comparison tables: `results/model_results/stage9_*_group_comparison.csv`
- Dummy baselines: `results/model_results/stage9_dummy_*_baseline.csv`
- Final recommendations: `results/model_results/stage9_model_recommendations.csv`
- Comparison charts: `results/model_visualizations/group_comparison/`
- Decision summary: `results/logs/stage9_group_comparison_summary.md`
- Rebuild/execution script: `scripts/build_stage9_comparison.py`

## Supplementary EDA and README baselines

- Executed EDA notebook: `notebooks/Supplementary_EDA_Visualizations.ipynb`
- Logistic baseline: `notebooks/model_training/baselines/Logistic_Regression_Baseline.ipynb`
- Linear baseline: `notebooks/model_training/baselines/Linear_Regression_Baseline.ipynb`
- Extended comparisons: `results/model_results/stage9_*_with_baselines.csv`
- Baseline interpretation: `results/logs/readme_baseline_summary.md`
- ZIP/member audit: `results/logs/member_workflow_audit.md`
- Rebuild/audit scripts: `scripts/build_missing_eda_and_baselines.py` and
  `scripts/audit_member_workflows.py`

## Rules

1. Do not use the final test set to select features, rounding rules, balancing settings, or hyperparameters.
2. Fit scaling and SMOTE inside each cross-validation training fold.
3. Use the same row split for all models and precision experiments.
4. Round only predictor values that a real user would enter with limited precision. Do not round a target merely because predictors are rounded.
5. Prefer a clearly justified modest model over a complex model with a perfect training score.
6. Record unsuccessful results and explain them instead of hiding them.
7. Stop for human review at the end of every stage in `WORK_PLAN.md`.
