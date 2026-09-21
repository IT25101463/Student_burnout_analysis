# LightGBM Classification Experiment Log

- **Member:** IT25100885 (Member 3)
- **Recorded:** 2026-09-22
- **Project:** Student Burnout Analysis — IT2011 Artificial Intelligence and Machine Learning
- **Scope:** LightGBM classification, original versus rounded predictors. Extra Trees regression is not covered here.
- **Evidence:** Execution results and confusion matrices supplied by the member during the guided experiment. This log does not represent an independent rerun.
- **Status:** Both classification experiments completed; original-precision configuration selected using cross-validation before test evaluation.
- **Intended notebook:** `notebooks/model_training/classification/IT25100885_LightGBM_Classifier.ipynb`

## 1. Objective and targets

Predict `risk_level` using the group's agreed student characteristics. Target mapping: **Low = 0, Medium = 1, High = 2**. This is multiclass classification; integer labels do not make the fitted classifier an ordinal model.

The dataset contains 2,000 observations. Documented class totals are Low 1,529, Medium 447, and High 24. The severe imbalance makes accuracy insufficient as the sole comparison metric.

## 2. Inputs and features

Inputs are the existing files under `results/outputs/`:

- `student_burnout_outlier_treated_original.csv`
- `student_burnout_outlier_treated_rounded.csv`

No outlier treatment was repeated in the model workflow. The existing group treatment retains all observations without capping. This log does not revise or independently validate upstream preprocessing decisions.

The 15 agreed predictors are:

```text
age, gender, academic_year, study_hours_per_day, exam_pressure,
academic_performance, stress_level, anxiety_score, depression_score,
sleep_hours, physical_activity, social_support, screen_time,
financial_stress, family_expectation
```

Gender is one-hot encoded into `gender_Female`, `gender_Male`, and `gender_Other`, giving **17 predictor columns**. All three indicators are retained. The other 14 predictors are standardized; gender indicators are passed through unchanged.

Excluded from predictors: `burnout_score`, `mental_health_index`, `internet_usage`, `dropout_risk`, `age_group`, `stress_group`, and `support_group`. The target `risk_level` is also excluded. In particular, `burnout_score` would expose information about the classification outcome.

## 3. Split, alignment, and validation

| Setting | Recorded protocol |
|---|---|
| Outer split | 80% training / 20% test |
| Split seed | 42 |
| Split stratification | `risk_level` |
| Training shape before SMOTE | 1,600 × 17 |
| Test shape | 400 × 17 |
| Training counts | Low 1,223; Medium 358; High 19 |
| Test counts | Low 306; Medium 89; High 5 |
| CV | `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` |
| CV fold reuse | Same saved folds for initial/tuned and original/rounded experiments |
| Selection metric | Mean validation Macro F1; higher is better |

The original split was reconstructed using row positions and verified against the group's saved scaled features and classification labels. The member reported: `PASS: recreated data matches the group's saved split.`

The rounded branch reused the original train/test row positions and verified label equality and matrix shapes. The member used the shorter preparation cell, which **did not perform the full numerical comparison against saved rounded scaled exports**. Positional alignment assumes the source datasets preserve the same row order; shape and label equality alone are not a unique row-identity check.

## 4. Model pipeline and leakage controls

```text
Training fold → fit numeric StandardScaler → SMOTE → LightGBM
Validation fold → apply fitted scaler → predict
```

- Pipeline: `imblearn.pipeline.Pipeline`.
- Scaling: `ColumnTransformer` with `StandardScaler` on the 14 numeric predictors.
- SMOTE: `random_state=42`, `k_neighbors=5`, default automatic balancing.
- Estimator: `LGBMClassifier(objective="multiclass", random_state=42, n_jobs=1, verbosity=-1)`.
- Each CV training fold was checked to contain more than five members of each class.
- CV used unresampled training observations as pipeline input, not precomputed SMOTE CSVs.
- Scaling and resampling were refitted inside every CV training fold.
- Validation and test observations were never resampled.
- Selected configurations were refitted using the full training set before final testing.
- Both precision experiments were defined before test evaluation. Original precision was preferred using CV; test scores were not used to change that preference or retune settings.

For full-training automatic SMOTE, the documented counts imply 1,223 observations per class (3,669 total). This is an expected count from the protocol, not a separately supplied model-notebook output.

## 5. Hyperparameter search

`RandomizedSearchCV` sampled **20 configurations per precision version**, each evaluated on five folds: **100 CV fits per search**, plus its final refit. Initial models separately used five CV fits per version. The rounded search cloned the original search settings, retaining the same seed and parameter space.

| Parameter | Candidate values |
|---|---|
| `n_estimators` | 100, 200, 400 |
| `learning_rate` | 0.03, 0.05, 0.1 |
| `num_leaves` | 7, 15, 31 |
| `max_depth` | -1, 5, 10 |
| `min_child_samples` | 10, 20, 40 |
| `colsample_bytree` | 0.8, 1.0 |
| `reg_lambda` | 0.0, 1.0, 5.0 |

Search settings: `refit="macro_f1"`, `random_state=42`, `n_jobs=-1`, `error_score="raise"`. Metrics collected were accuracy, macro precision, macro recall, Macro F1, and Weighted F1. Explicit class labels were `[0, 1, 2]`, with `zero_division=0` for precision, recall, and F1 scorers.

### Selected configurations

| Parameter | Original | Rounded |
|---|---:|---:|
| `n_estimators` | 200 | 400 |
| `learning_rate` | 0.05 | 0.03 |
| `num_leaves` | 7 | 31 |
| `max_depth` | -1 | 5 |
| `min_child_samples` | 40 | 10 |
| `colsample_bytree` | 1.0 | 1.0 |
| `reg_lambda` | 0.0 | 5.0 |

Unlisted estimator parameters used installed-library defaults. Package versions and the full resolved parameter dictionaries were not supplied and should be recorded for exact reproduction.

## 6. Cross-validation results

### Original initial model: individual validation folds

| Fold | Accuracy | Macro precision | Macro recall | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|
| 1 | 0.8438 | 0.6303 | 0.6373 | 0.6336 | 0.8453 |
| 2 | 0.8312 | 0.6412 | 0.6892 | 0.6623 | 0.8359 |
| 3 | 0.8219 | 0.6089 | 0.5932 | 0.5986 | 0.8239 |
| 4 | 0.8344 | 0.5703 | 0.6099 | 0.5864 | 0.8401 |
| 5 | 0.8531 | 0.7486 | 0.7033 | 0.7217 | 0.8544 |

| Metric | Initial mean | Initial fold SD |
|---|---:|---:|
| Accuracy | 0.8369 | 0.0107 |
| Macro precision | 0.6399 | 0.0595 |
| Macro recall | 0.6466 | 0.0432 |
| Macro F1 | 0.6405 | 0.0486 |
| Weighted F1 | 0.8399 | 0.0101 |

### Initial versus tuned comparison

| Version | Initial CV Macro F1 | Tuned CV Macro F1 | Tuned fold SD | Tuned CV accuracy | Macro F1 increase |
|---|---:|---:|---:|---:|---:|
| Original | 0.6405 | **0.7072** | 0.0572 | 0.8456 | +0.0667 |
| Rounded | 0.5652 | **0.6449** | Not supplied | Not supplied | +0.0797 |

Both branches selected the tuned model. Original exceeded rounded tuned CV Macro F1 by **0.0623**. SD describes variation across folds; it is not a confidence interval. The displayed results are rounded to four decimal places; use exported full-precision values for calculations.

## 7. Final held-out test results

Each selected model was evaluated on the same 400 test observations using its corresponding precision version.

| Model | Version | Accuracy | Macro precision | Macro recall | Macro F1 | Weighted precision | Weighted recall | Weighted F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| LightGBM | Original | 0.8475 | 0.6910 | **0.8149** | **0.7385** | 0.8661 | 0.8475 | 0.8537 |
| LightGBM | Rounded | **0.8625** | 0.7008 | 0.6849 | 0.6901 | 0.8686 | 0.8625 | 0.8648 |

### Per-class test results

| Version | Class | Precision | Recall | F1 | Support |
|---|---|---:|---:|---:|---:|
| Original | Low | 0.9399 | 0.8693 | 0.9032 | 306 |
| Original | Medium | 0.6330 | 0.7753 | 0.6970 | 89 |
| Original | High | 0.5000 | 0.8000 | 0.6154 | 5 |
| Rounded | Low | 0.9324 | 0.9020 | 0.9169 | 306 |
| Rounded | Medium | 0.6700 | 0.7528 | 0.7090 | 89 |
| Rounded | High | 0.5000 | 0.4000 | 0.4444 | 5 |

## 8. Confusion matrices

Rows are actual classes; columns are predicted classes. Class order is Low, Medium, High.

### Original

| Actual / Predicted | Low | Medium | High |
|---|---:|---:|---:|
| Low | 266 | 39 | 1 |
| Medium | 17 | 69 | 3 |
| High | 0 | 1 | 4 |

### Rounded

| Actual / Predicted | Low | Medium | High |
|---|---:|---:|---:|
| Low | 276 | 30 | 0 |
| Medium | 20 | 67 | 2 |
| High | 0 | 3 | 2 |

### Derived counts

| Quantity | Original | Rounded |
|---|---:|---:|
| Correct predictions | 339 / 400 | 345 / 400 |
| Incorrect predictions | 61 | 55 |
| High-risk true positives | 4 | 2 |
| High-risk false negatives | 1 | 3 |
| High-risk false positives | 4 | 2 |
| Actual High predicted Low | 0 | 0 |

## 9. Interpretation for the final report

Original precision was preferred on training CV Macro F1 (0.7072 versus 0.6449). On the held-out test set it also had higher Macro F1 (0.7385 versus 0.6901) and identified four of five High-risk students, compared with two for rounded precision. Rounded precision achieved higher accuracy (86.25% versus 84.75%) and Weighted F1, illustrating why the group's comparison should not rely only on majority-weighted metrics.

Original produced more High-risk false positives (four versus two); both versions had High-risk precision of 0.50. The results show a tradeoff between detecting High-risk observations and raising false High-risk predictions.

These are **separately tuned precision workflows**. Different selected hyperparameters mean the performance difference cannot be attributed solely to rounding with all other model settings held constant. No statistical significance test or confidence interval was reported.

## 10. Limitations and responsible interpretation

- Only 19 High-risk observations were available for training and five for final testing. Each additional correct High-risk test prediction changes recall by 20 percentage points.
- CV validation folds contain very few High-risk cases, contributing to unstable macro metrics.
- SMOTE generates synthetic observations, not additional independent evidence. Standard SMOTE on one-hot predictors can produce fractional gender indicators.
- Search CV scores are used for selection and can be optimistic after trying multiple configurations. No nested CV was performed.
- Earlier full-dataset EDA or data-informed feature decisions may limit strict test independence. Fold-safe training does not remove that upstream limitation.
- Generalization beyond this dataset, probability calibration, and subgroup fairness were not established.
- Features include sensitive student information. Predictions should support analysis, not be treated as definitive assessments or used for punitive decisions.
- AI assistance was used for code guidance and interpretation. The member remains responsible for verification, understanding, and disclosure under assignment rules.

## 11. Artifacts and evidence status

The following paths were provided in the saving cell. **Successful execution of that saving cell has not yet been confirmed in the conversation, and file existence was not checked when writing this log.**

Under `results/model_results/`:

```text
IT25100885_LightGBM_test_results.csv
IT25100885_LightGBM_original_tuning.csv
IT25100885_LightGBM_rounded_tuning.csv
IT25100885_LightGBM_original_class_report.csv
IT25100885_LightGBM_rounded_class_report.csv
```

Under `results/model_visualizations/classification/`:

```text
IT25100885_LightGBM_confusion_matrices.png
```

The tuning CSVs should preserve all candidate parameters, ranks, fold scores, and mean/SD scores. Their `test_*` columns refer to **CV validation scores**, not the held-out test set.

## 12. Group comparison contract

For each classification model, record:

| Field | Required interpretation |
|---|---|
| Member and model | Contributor and exact estimator |
| Precision version | Original or rounded |
| Split and features | Same observations, labels, feature set, and exclusions |
| Validation | Fold strategy, seed, and selection metric |
| Search budget | Candidate count and parameter ranges |
| Selected parameters | Configuration fixed before final testing |
| CV results | Initial and selected mean Macro F1, fold SD |
| Final metrics | Accuracy; macro precision/recall/F1; weighted precision/recall/F1 |
| Class-wise metrics | Precision, recall, F1, support for all three classes |
| Confusion matrix | Fixed class order and raw counts |
| Minority-class errors | High-risk false positives and false negatives |
| Reproducibility | Package versions, data identity, seeds, notebook and result paths |
| Limitations | Leakage risks, small class counts, uncertainty, and ethical context |

If the combined table uses unspecified `Precision`, `Recall`, and `F1` headings, agree on an averaging convention and label it. This log reports macro and weighted metrics explicitly. Do not compare one member's macro precision with another member's weighted precision.

Use training/CV evidence to select any overall group model; the final test table is for reporting fixed-model performance, not iterative model development. Models using different splits, features, or leaked CV procedures are not directly comparable.

## 13. Remaining documentation checklist

- [ ] Confirm saving-cell execution and artifact existence.
- [ ] Save original and rounded initial/tuned CV summary tables.
- [ ] Extract rounded selected CV SD and accuracy from `rounded_search.cv_results_`.
- [ ] Record Python, NumPy, pandas, scikit-learn, imbalanced-learn, and LightGBM versions.
- [ ] Record full resolved estimator parameters, including defaults.
- [ ] Preserve split indices or stable row identifiers and dataset hashes.
- [ ] Export test predictions with source row identifiers for traceability.
- [ ] Save class-wise performance and CV comparison figures if required by the report.
- [ ] Confirm the notebook runs in order in a fresh kernel without changing the experiment design.
- [ ] Merge member-specific results into the group's comparison tables using consistent metric names.

Do not retune configurations in response to the reported test results. Missing documentation should be recovered from the existing experiment objects and outputs wherever possible.
