# Supervised Rebuild Plan

## Execution status

Stages 0-10 were completed and validated. All seven preprocessing notebooks, all twelve member model
notebooks, and the Stage 9 comparison notebook execute from top to bottom with no stored errors or
standard-error output. The 11-page Stage 10 report is complete, uses Times New Roman throughout,
follows the supplied cover-page format, and contains all nine required report sections.

The later ZIP audit also added and executed the README-required Logistic Regression and Linear
Regression baseline notebooks plus a supplementary EDA notebook. Extended comparison tables keep
these reference baselines separate from the six assigned-model rankings.

## 1. What the university requires

The assessment is not a competition for the highest score. It requires the group to:

- understand and justify the assigned dataset and problem;
- demonstrate six individual preprocessing contributions with code, output, an EDA visualization, and interpretation;
- integrate those contributions into one logical group pipeline;
- let each member implement and explain at least one model;
- show parameter variants, tuning, validation, metrics, comparison, limitations, and suggested improvements;
- compare the optimum results from the six members;
- submit a report of no more than 15 pages, including ethics, AI-tool disclosure, reflections, and references.

Therefore, the rebuilt notebooks will emphasize explanations and evidence. A lower score with a sound explanation is preferable to an inflated score caused by leakage or overfitting.

## 2. Problem framing

Two related tasks will be retained because they already match the members' selected models:

1. Regression: predict continuous `burnout_score`.
2. Classification: predict `risk_level` as Low, Medium, or High.

`risk_level` is derived from `burnout_score`. Therefore:

- `burnout_score` must never be a classification predictor;
- `risk_level` must never be a regression predictor;
- the report must state that classification is a simplified risk-screening task, not an independent clinical diagnosis.

## 3. Real-world precision and rounding decision

The real-world concern is valid: a person normally enters values such as hours, ratings, and scores using limited precision, not six decimal places.

The primary deployment experiment should therefore be:

> Train on realistically rounded predictor values and evaluate on predictor values rounded by the same rules.

The rebuild will use three comparisons with identical row splits:

| Experiment | Training predictors | Test predictors | Purpose |
|---|---|---|---|
| A | Full precision | Full precision | Academic reference only |
| B | Realistically rounded | Realistically rounded | Main deployment candidate |
| C | Full precision | Realistically rounded | Robustness test for input mismatch |

A model trained and tested only with full precision is not useless, but it proves performance only under that precision assumption. Experiment C will show whet her that model remains useful when real users enter rounded values.

We will not use rounded-training/full-precision-test as a main comparison because it does not represent the intended user workflow.

### Candidate rounding rules

These are proposals and must be confirmed after the data dictionary is completed:

| Predictor type | Candidate input resolution |
|---|---|
| Age and academic year | Whole number |
| Study, sleep, activity, screen, and internet hours | Nearest 0.5 hour |
| 0-10 survey ratings | Whole number if the form uses an integer slider; otherwise nearest 0.5 |
| Academic performance | Match the scale displayed to the user, likely 0.1 |
| One-hot encoded values | No rounding needed |

Only predictors are rounded for the deployment experiment. `burnout_score` is an output in regression, so user-input precision is not a reason to round it. `risk_level` remains an unchanged class label.

The rounding transformation will be applied consistently to training, validation, test, and future inputs. It will never be selected after looking at final test performance.

## 4. Why the existing models overfit

The current outputs show several training scores close to 1.0 while cross-validation and test scores are much lower. The likely reasons are understandable:

1. Only 1,600 rows are available for training, but some tree ensembles and boosting models are flexible enough to memorize them.
2. The High-risk class has only 19 real training observations.
3. Full SMOTE expands 19 High-risk rows to 1,223 synthetic rows, so many training examples are based on a very small set of real cases.
4. Some existing notebooks run cross-validation after SMOTE has already been applied to the entire training set. Related synthetic observations can then appear in both CV training and validation folds.
5. Existing model notebooks use features scaled before cross-validation. For scale-sensitive models, validation-fold values influence the scaler.
6. Large parameter searches and repeated test inspection can indirectly tune decisions to the test set.
7. Deep trees, small leaf sizes, high SVM `C`/`gamma`, and very small KNN neighbour counts encourage memorization.

## 5. Simple overfitting solutions

The rebuild will use basic remedies that can be explained in the viva:

- keep one final test set untouched until the model and parameters are selected;
- use five-fold cross-validation only on the training rows;
- place scaling and SMOTE inside the cross-validation pipeline;
- compare no balancing with SMOTE instead of assuming SMOTE must improve every model;
- use small parameter grids rather than many combinations;
- limit tree depth and require more observations in each leaf;
- use larger `k` values for KNN when small values memorize neighbours;
- use moderate `C` and `gamma` values for SVM;
- use shallow boosting trees and a modest learning rate;
- compare training and CV performance and explicitly report the gap;
- report macro F1 and per-class recall for classification, not accuracy alone;
- report MAE, RMSE, and R-squared together for regression.

PCA will not be applied automatically. It may be included as one small, optional comparison for KNN or SVM only if correlated predictors remain and the member can explain the components. Tree models do not need PCA for this dataset.

## 6. Notebook documentation standard

Every notebook must contain these sections:

1. Member, task, and learning objective
2. Input file and expected schema
3. Why the technique/model is appropriate
4. Assumptions stated before analysis
5. Step-by-step code with short explanations
6. Validation checks and assertions
7. At least one relevant visualization with interpretation
8. Results table
9. What worked
10. What did not work and why
11. Limitations
12. Output files created
13. Viva questions and short answers

Every notebook must restart and run from top to bottom with no stored error outputs.

## 7. Stages and supervision gates

### Stage 0 - Clean workspace and plan

Status: complete.

- Create the new directory structure.
- Copy the untouched raw dataset.
- Record the assessment-driven methodology and planned notebook names.

Human checkpoint: approve this plan before any data-derived decision is finalized.

### Stage 1 - Dataset audit and data dictionary

Notebook: `IT25100604_Data_Cleaning.ipynb`

- Verify shape, column types, unique values, missing values, duplicates, and invalid ranges.
- Determine which values are genuinely measured and which are derived.
- Verify exactly how `burnout_score`, `risk_level`, grouped columns, and composite columns relate.
- Create a data dictionary with real-world meaning, valid range, expected user input, and proposed precision.
- Produce simple target and feature-distribution plots.
- Do not remove rows, round values, encode, scale, balance, or train models yet.

Human checkpoint: approve the data dictionary, problem framing, and proposed rounding precision.

### Stage 2 - Outlier analysis

Notebook: `IT25100885_Outlier_Removal.ipynb`

- Use boxplots, histograms, IQR flags, and valid-domain checks.
- Distinguish a rare value from an impossible value.
- Remove or cap a value only when there is a data-quality reason, not only because IQR flags it.
- Compare distributions before and after any justified action.

Human checkpoint: approve every outlier action column by column.

### Stage 3 - Feature relationships and selection

Notebook: `IT25101235_Feature_Engineering.ipynb`

- Identify target leakage, derived columns, duplicated information, and very strong correlations.
- Make separate predictor lists for classification and regression.
- Retain useful raw variables and exclude target proxies conservatively.
- Explain whether PCA is unnecessary or useful for one optional scale-sensitive comparison.

Human checkpoint: approve the two predictor lists before encoding.

### Stage 4 - Encoding and realistic precision

Notebook: `IT25101463_Encoding.ipynb`

- One-hot encode nominal categories.
- Preserve meaningful ordinal fields only when their order is genuine.
- Implement the approved feature-only rounding rules.
- Create full-precision and realistic-input feature views without changing row order.
- Verify that targets and split identifiers are unchanged.

Human checkpoint: inspect example rows and approve the transformation rules.

### Stage 5 - Master split and scaling

Notebook: `IT25101414_Scaling.ipynb`

- Create one reproducible 80/20 split.
- Stratify classification by `risk_level` so the rare class is represented.
- Reuse the same row IDs across all precision comparisons.
- Demonstrate scaling, but ensure model-level cross-validation fits its scaler inside each fold.
- Save split identifiers and clearly labelled reference outputs.

Human checkpoint: verify row counts, class counts, column order, and absence of target columns in predictors.

### Stage 6 - Class imbalance

Notebook: `IT25100689_Class_Balancing.ipynb`

- Explain the 19-real-row High-risk problem.
- Visualize the distribution before and after SMOTE.
- Demonstrate SMOTE on training data only.
- Explain why final model notebooks must put SMOTE inside each CV fold.
- Plan a fair no-SMOTE versus SMOTE comparison.

Human checkpoint: approve the balancing experiments before model tuning.

### Stage 7 - Integrated preprocessing pipeline

Notebook: `group_pipeline.ipynb`

- Reproduce Stages 1-6 in one clean logical flow.
- Use simple scikit-learn/imblearn pipelines.
- Export consistent metadata, row IDs, feature names, and decision logs.
- Restart and run all cells before acceptance.

Human checkpoint: confirm the preprocessing outputs before any model notebook is built.

### Stage 8 - Model notebooks, one member at a time

Status: complete.

For each selected model:

- start with a default or simple baseline configuration;
- compare two or three understandable parameter variants;
- use a small GridSearchCV or documented manual comparison;
- use five-fold CV on training data;
- measure the training-CV gap;
- select the configuration using CV only;
- evaluate the selected configuration once on the final test set;
- compare full/full, rounded/rounded, and full/rounded inputs;
- explain overfitting, underfitting, minority-class behaviour, and limitations.

Human checkpoint: review the twelve completed notebooks and the Stage 8 summary before beginning
the cross-member comparison.

### Stage 9 - Group comparison

Status: complete.

- Build one authoritative classification comparison table.
- Build one authoritative regression comparison table.
- Include a simple DummyClassifier/DummyRegressor reference.
- Compare CV and final test performance without hiding poor results.
- Select the most defensible model, not simply the highest isolated score.
- Discuss the effect of rounding and the reliability problem created by only five High-risk test cases.

Human checkpoint: approve Extra Trees for classification, Gradient Boosting for regression, and
the documented limitations before Stage 10 begins.

### Stage 10 - Report and viva material (complete)

- Prepare the maximum-15-page report using the required nine sections.
- Add ethical considerations: sensitive mental-health use, false reassurance, false alarms, representation, and non-clinical limitations.
- Add an honest AI-tool usage table describing assistance, extent, verification, and group ownership.
- Add member-specific viva questions and short explanations.

Human checkpoint: complete the final submission review of `reports/final_report/2026-Y2-S1-MTR-02.docx`.

## 8. Immediate next action

Review the completed Stage 10 report as a group, confirm the member names and identifiers, export
the approved Word document to PDF, and ensure every member can explain the locked model choices,
overfitting evidence, realistic-input experiment, limitations, and ethical safeguards.
