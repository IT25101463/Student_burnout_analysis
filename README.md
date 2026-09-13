# Student Burnout Analysis – AI/ML Group Assignment

## 1. Project Overview

This project investigates **student burnout** using a dataset containing academic, psychological, lifestyle, social, and financial factors associated with student well-being.

The project is developed for the **IT2011 – Artificial Intelligence and Machine Learning** group assignment. The main purpose is to prepare the dataset carefully, perform exploratory data analysis (EDA), construct a reliable preprocessing pipeline, and prepare the data for subsequent machine-learning model development and evaluation.

The project follows a modular structure in which each group member is responsible for a separate preprocessing technique. The individual work is then integrated into `group_pipeline.ipynb` so that the complete preprocessing workflow can be reproduced in one place.

---

## 2. Dataset

**Dataset:** Student Burnout Dataset  
**Dataset file:** `data/raw/student_burnout_sample_2000.csv`

### Dataset dimensions

- **Observations:** 2,000
- **Variables:** 23

The dataset contains variables representing factors such as:

- Age
- Gender
- Academic year
- Study hours per day
- Exam pressure
- Academic performance
- Stress level
- Anxiety score
- Depression score
- Sleep hours
- Physical activity
- Social support
- Screen time
- Financial stress
- Family expectations
- Burnout-related measures
- Risk-related measures

The raw dataset supplied for the assignment is preserved in `data/raw/` and is not overwritten by preprocessing.

---

## 3. Project Objectives

The project aims to:

1. Validate and clean the raw student burnout dataset.
2. Investigate the dataset through exploratory data analysis (EDA).
3. Identify and handle potential numerical outliers.
4. Investigate feature relationships and remove redundant or inappropriate features.
5. Encode categorical variables into a machine-learning-compatible representation.
6. Scale numerical features appropriately.
7. Address the severe class imbalance in the `risk_level` classification target.
8. Integrate all preprocessing stages into a single reproducible pipeline.
9. Maintain separate preparation for classification and regression where necessary to avoid target leakage.
10. Prepare the resulting data for later machine-learning model development and evaluation.

---

## 4. Group Members and Responsibilities

Each member is responsible for one major preprocessing technique and an associated EDA/analysis component. The assignment requires each member to be able to explain their technique, justify why it was appropriate for the dataset, demonstrate its implementation, and present an EDA visualization with an interpretation.

| Member | IT Number | Responsibility | Notebook |
|---|---|---|---|
| Member 1 | **IT25100604** | Data Cleaning and Initial Validation | `IT25100604_Data_Cleaning.ipynb` |
| Member 2 | **IT25100689** | Class Balancing using SMOTE | `IT25100689_Class_Balancing.ipynb` |
| Member 3 | **IT25100885** | Outlier Analysis and Treatment | `IT25100885_Outlier_Removal.ipynb` |
| Member 4 | **IT25101235** | Feature Engineering / Feature Selection | `IT25101235_Feature_Engineering.ipynb` |
| Member 5 | **IT25101414** | Feature Scaling | `IT25101414_Scaling.ipynb` |
| Member 6 | **IT25101463** | Categorical Encoding | `IT25101463_Encoding.ipynb` |

### Member names

- **IT25100604:** [Add member name]
- **IT25100689:** **Jeniviya**
- **IT25100885:** [Add member name]
- **IT25101235:** [Add member name]
- **IT25101414:** [Add member name]
- **IT25101463:** **Anfas**

> The repository files identify Jeniviya as IT25100689 and Anfas as IT25101463. The names of the remaining members should be replaced above with the exact names used by the group before submission.

---

# 5. Individual Contributions

## 5.1 IT25100604 – Data Cleaning and Initial Validation

**Notebook:** `notebooks/IT25100604_Data_Cleaning.ipynb`

The data-cleaning stage validates the raw dataset before later preprocessing is performed.

The following checks were performed:

- Missing values
- Duplicate observations
- Categorical-value consistency
- Numerical ranges
- Negative values
- Infinite values
- Clearly impossible numerical values
- Initial target distribution

### Cleaning findings

- No missing values were detected.
- No duplicate observations were identified.
- No apparent categorical inconsistencies were detected.
- No negative or infinite numerical values were detected.
- No clearly impossible numerical values were identified during initial validation.
- Statistical outliers were not removed during initial cleaning because they were investigated separately in the outlier-analysis stage.
- No encoding or scaling was performed during initial cleaning.
- No numerical rounding was performed at the initial cleaning stage.

The cleaned dataset is saved as:

`results/outputs/student_burnout_clean.csv`

A detailed record of the decisions is stored in:

`results/logs/data_cleaning_decisions.md`

---

## 5.2 IT25100689 – Class Balancing using SMOTE

**Notebook:** `notebooks/IT25100689_Class_Balancing.ipynb`

The class-balancing stage addresses the severe imbalance in the `risk_level` classification target.

### Original class distribution

| Risk Level | Count |
|---|---:|
| Low | 1,529 |
| Medium | 447 |
| High | 24 |
| **Total** | **2,000** |

The very small number of High-risk observations can cause a classification model to favour the majority Low-risk class. Therefore, **SMOTE (Synthetic Minority Over-sampling Technique)** is applied to the training data.

### Leakage prevention

The data is first separated into training and testing sets using:

- 80% training data
- 20% testing data
- Stratified splitting
- `random_state=42`

SMOTE is applied **only to the training set**. The test set remains untouched so that it continues to represent unseen data for model evaluation.

`burnout_score` is excluded from classification predictors because it directly determines `risk_level`, making it a source of target leakage.

### SMOTE settings

- `random_state=42`
- `k_neighbors=5`
- Applied only to training data

### Result

Before SMOTE:

- Training observations: 1,600
- Low: 1,223
- Medium: 358
- High: 19

After SMOTE:

- Training observations: 3,669
- Low: 1,223
- Medium: 1,223
- High: 1,223

The test set remains:

- 400 observations
- Untouched by SMOTE

The class distribution visualization is stored in:

`results/eda_visualizations/smote_class_distribution.png`

SMOTE-related decisions are documented in:

`results/logs/smote_decisions.md`

---

## 5.3 IT25100885 – Outlier Analysis and Treatment

**Notebook:** `notebooks/IT25100885_Outlier_Removal.ipynb`

This stage investigates statistical outliers in the numerical variables using the **Interquartile Range (IQR)** method.

The analysis uses the 1.5 × IQR rule to identify potential outliers.

The notebook also creates a rounded version of the dataset for comparison while preserving the original-precision dataset separately.

### Rounding used for the comparison dataset

Integer rounding was applied to:

- `age`
- `academic_year`
- `exam_pressure`
- `stress_level`
- `anxiety_score`
- `depression_score`
- `social_support`
- `financial_stress`
- `family_expectation`

Nearest 0.5 rounding was applied to:

- `study_hours_per_day`
- `sleep_hours`
- `physical_activity`
- `screen_time`

One-decimal rounding was applied to:

- `academic_performance`

The outlier analysis did **not** automatically remove every statistical outlier. The final treatment decision retained the observations rather than deleting rows solely because they were statistically flagged.

Outputs include:

- `results/outputs/student_burnout_clean_rounded.csv`
- `results/outputs/student_burnout_outlier_treated_original.csv`
- `results/outputs/student_burnout_outlier_treated_rounded.csv`

The corresponding visualizations include:

- `results/eda_visualizations/boxplots_original.png`
- `results/eda_visualizations/boxplots_rounded.png`
- `results/eda_visualizations/distributions_original.png`
- `results/eda_visualizations/distributions_rounded.png`

The decisions are documented in:

`results/logs/outlier_treatment_decisions.md`

---

## 5.4 IT25101235 – Feature Engineering / Feature Selection

**Notebook:** `notebooks/IT25101235_Feature_Engineering.ipynb`

This stage investigates feature relationships, redundancy, and target leakage before model development.

### Features excluded for classification

The following variables were identified as inappropriate, redundant, or potentially problematic for classification:

- `burnout_score` – directly determines `risk_level` and therefore creates target leakage.
- `mental_health_index` – an exact composite/redundant measure.
- `internet_usage` – highly correlated with `screen_time`.
- `dropout_risk` – treated conservatively as an outcome/proxy variable.
- `age_group` – derived/redundant representation of age.
- `stress_group` – derived/redundant representation of stress level.
- `support_group` – derived/redundant representation of social support.

### Retained classification predictors

The retained raw predictors are:

1. `age`
2. `gender`
3. `academic_year`
4. `study_hours_per_day`
5. `exam_pressure`
6. `academic_performance`
7. `stress_level`
8. `anxiety_score`
9. `depression_score`
10. `sleep_hours`
11. `physical_activity`
12. `social_support`
13. `screen_time`
14. `financial_stress`
15. `family_expectation`

After one-hot encoding `gender`, the classification feature matrix contains **17 predictor columns**.

Feature-selection decisions are saved in:

`results/outputs/feature_decisions.csv`

The feature-selection findings are documented in:

`results/logs/feature_selection_findings.md`

---

## 5.5 IT25101414 – Feature Scaling

**Notebook:** `notebooks/IT25101414_Scaling.ipynb`

The scaling stage prepares numerical predictors so that features measured on different numerical ranges can be used appropriately by machine-learning algorithms that are sensitive to feature scale.

`StandardScaler` is used for the numerical features.

The numerical variables scaled include:

- `age`
- `academic_year`
- `study_hours_per_day`
- `exam_pressure`
- `academic_performance`
- `stress_level`
- `anxiety_score`
- `depression_score`
- `sleep_hours`
- `physical_activity`
- `social_support`
- `screen_time`
- `financial_stress`
- `family_expectation`

The gender one-hot columns are not treated as continuous numerical measurements for scaling.

### Leakage-safe scaling

For the final classification preparation:

1. The dataset is split into training and testing sets.
2. `StandardScaler` is fitted using training data only.
3. The fitted scaler is used to transform both training and test data.
4. Test information is therefore not used to calculate the training scaling parameters.

The resulting matrices include:

- `results/outputs/X_train_scaled.csv`
- `results/outputs/X_test_scaled.csv`

The scaling visualization is stored in:

`results/eda_visualizations/scaling_before_after.png`

---

## 5.6 IT25101463 – Categorical Encoding

**Notebook:** `notebooks/IT25101463_Encoding.ipynb`

The encoding stage converts categorical variables into representations suitable for machine-learning algorithms.

### Gender

`gender` is encoded using **One-Hot Encoding**.

The resulting columns are:

- `gender_Female`
- `gender_Male`
- `gender_Other`

This avoids imposing an artificial numerical ranking on the gender categories.

### Academic year

`academic_year` is retained as an ordinal integer because the academic-year values represent an ordered progression.

### Risk level

For classification, `risk_level` is mapped to numerical labels:

- Low → 0
- Medium → 1
- High → 2

This encoding is used for the target variable and does not imply that the categories are continuous measurements.

### Burnout score

`burnout_score` remains continuous and is therefore suitable as a regression target without categorical encoding.

Encoded datasets are saved as:

- `results/outputs/student_burnout_encoded_original.csv`
- `results/outputs/student_burnout_encoded_rounded.csv`

Encoding decisions are saved in:

`results/outputs/encoding_decisions.csv`

---

# 6. Exploratory Data Analysis

Exploratory data analysis is used to understand the structure, distributions, relationships, and potential problems in the dataset before machine-learning modelling.

The repository contains visualizations covering areas such as:

- Target distribution
- Categorical distributions
- Categorical variables versus the target
- Numerical distributions
- Boxplots
- Correlation relationships
- Feature-type distribution
- Scaling before and after transformation
- SMOTE class distribution
- Encoding-related distributions
- Feature-engineering correlation analysis

The main visualization directory is:

`results/eda_visualizations/`

### Important EDA finding: class imbalance

The `risk_level` target is highly imbalanced:

- Low: 1,529
- Medium: 447
- High: 24

This finding motivated the later class-balancing stage using SMOTE.

Each member is expected to present at least one visualization relevant to their preprocessing contribution and explain the pattern shown by that visualization.

---

# 7. Classification and Regression Targets

The project considers two different predictive tasks.

## Classification

**Target:** `risk_level`

The target has three categories:

- Low
- Medium
- High

For machine-learning processing, these are encoded as:

- Low = 0
- Medium = 1
- High = 2

### Classification leakage prevention

`burnout_score` is not used as a classification predictor because `risk_level` is directly determined by burnout score. Including it would allow the model to obtain information about the target that would not represent a legitimate independent predictor.

Other outcome/proxy and redundant variables are also excluded according to the feature-selection decisions.

## Regression

**Target:** `burnout_score`

`burnout_score` is treated as a continuous target for the regression task.

The regression and classification tasks must keep their target-specific feature preparation separate so that information from one target is not incorrectly used to predict the other.

---

# 8. Integrated Preprocessing Pipeline

The group-level preprocessing workflow is implemented in:

`notebooks/group_pipeline.ipynb`

The overall flow is:

```text
Raw Dataset
    ↓
Data Cleaning and Validation
    ↓
Outlier Analysis / Treatment
    ↓
Original and Rounded Dataset Versions
    ↓
Feature Selection / Feature Engineering
    ↓
Categorical Encoding
    ↓
Stratified Train/Test Split
    ↓
Feature Scaling
    ↓
SMOTE on Training Data Only
    ↓
Final Prepared Classification Data
```

The integrated pipeline combines the individual contributions into one logical workflow.

---

# 9. Train/Test Split

The classification preparation uses a single reproducible 80/20 stratified train/test split.

### Split settings

- Training set: 80%
- Testing set: 20%
- Random state: `42`
- Stratification: enabled using `risk_level`

This produces:

- 1,600 training observations before SMOTE
- 400 testing observations

The same reproducible split is used for the original-precision and rounded data versions.

The **group pipeline is the final source of truth for the integrated train/test split**. Individual notebooks may reproduce the same split for demonstration or validation, but the project does not intend to create multiple unrelated official splits.

---

# 10. Data Leakage Prevention

Avoiding data leakage is an important part of the preprocessing workflow.

The project follows these principles:

### Train/test split before learned preprocessing

The final classification workflow separates training and test data before fitting transformations that learn parameters from the data.

### Scaling

`StandardScaler` is fitted only on the training data and then applied to the test data.

### SMOTE

SMOTE is applied only to the training data. The test data remains untouched.

### Target leakage

`burnout_score` is excluded from classification predictors because it directly determines `risk_level`.

### Test-set protection

The test set is retained as unseen data for later model evaluation.

---

# 11. Original and Rounded Dataset Versions

Two versions of the processed data are maintained where applicable:

1. **Original precision** – numerical precision from the raw dataset is preserved.
2. **Rounded version** – selected numerical variables are rounded according to the rounding rules defined in the outlier/preprocessing analysis.

This allows the group to compare the effect of rounding without overwriting the original numerical precision.

The original-precision version is not discarded.

---

# 12. Repository Structure

The repository follows the structure required for the group deliverable:

```text
Student_burnout_analysis/
│
├── README.md
├── PROJECT_WORKFLOW.md
│
├── data/
│   ├── raw/
│   │   └── student_burnout_sample_2000.csv
│   └── external/
│
├── notebooks/
│   ├── IT25100604_Data_Cleaning.ipynb
│   ├── IT25100689_Class_Balancing.ipynb
│   ├── IT25100885_Outlier_Removal.ipynb
│   ├── IT25101235_Feature_Engineering.ipynb
│   ├── IT25101414_Scaling.ipynb
│   ├── IT25101463_Encoding.ipynb
│   └── group_pipeline.ipynb
│
├── results/
│   ├── eda_visualizations/
│   │   ├── boxplots_original.png
│   │   ├── boxplots_rounded.png
│   │   ├── categorical_distributions.png
│   │   ├── categorical_vs_target.png
│   │   ├── distributions_original.png
│   │   ├── distributions_rounded.png
│   │   ├── encoded_feature_correlation_matrix.png
│   │   ├── encoding_distributions.png
│   │   ├── feature_engineering_correlation_heatmap.png
│   │   ├── feature_type_distribution.png
│   │   ├── scaling_before_after.png
│   │   ├── smote_class_distribution.png
│   │   └── target_distribution.png
│   │
│   ├── logs/
│   │   ├── categorical_eda_target_analysis.md
│   │   ├── data_cleaning_decisions.md
│   │   ├── encoding_decisions.md
│   │   ├── feature_selection_findings.md
│   │   ├── outlier_treatment_decisions.md
│   │   └── smote_decisions.md
│   │
│   └── outputs/
│       ├── student_burnout_clean.csv
│       ├── student_burnout_clean_rounded.csv
│       ├── student_burnout_encoded_original.csv
│       ├── student_burnout_encoded_rounded.csv
│       ├── student_burnout_outlier_treated_original.csv
│       ├── student_burnout_outlier_treated_rounded.csv
│       ├── student_burnout_scaled_original.csv
│       ├── student_burnout_scaled_rounded.csv
│       ├── X_train_scaled.csv
│       ├── X_test_scaled.csv
│       ├── X_train_smote_original.csv
│       ├── X_train_smote_rounded.csv
│       ├── X_test_final_original.csv
│       ├── X_test_final_rounded.csv
│       ├── y_train_smote_original.csv
│       ├── y_train_smote_rounded.csv
│       ├── y_test_original.csv
│       ├── y_test_rounded.csv
│       ├── feature_decisions.csv
│       └── encoding_decisions.csv
```

The assignment specification requires a README containing the project overview, dataset details, member roles, and instructions for running the code, together with individual member notebooks, an integrated pipeline, EDA visualizations, optional logs, and processed outputs. fileciteturn24file0L47-L58

---

# 13. Output Files

Important generated outputs include:

| Output | Purpose |
|---|---|
| `student_burnout_clean.csv` | Dataset after initial cleaning/validation |
| `student_burnout_clean_rounded.csv` | Rounded comparison dataset |
| `student_burnout_outlier_treated_original.csv` | Original-precision outlier-stage dataset |
| `student_burnout_outlier_treated_rounded.csv` | Rounded outlier-stage dataset |
| `student_burnout_encoded_original.csv` | Encoded original-precision dataset |
| `student_burnout_encoded_rounded.csv` | Encoded rounded dataset |
| `student_burnout_scaled_original.csv` | Scaled original-precision data |
| `student_burnout_scaled_rounded.csv` | Scaled rounded data |
| `X_train_scaled.csv` | Scaled training predictors |
| `X_test_scaled.csv` | Scaled testing predictors |
| `X_train_smote_original.csv` | SMOTE-balanced original training predictors |
| `X_train_smote_rounded.csv` | SMOTE-balanced rounded training predictors |
| `X_test_final_original.csv` | Final original-precision test predictors |
| `X_test_final_rounded.csv` | Final rounded test predictors |
| `y_train_smote_original.csv` | Balanced original training target |
| `y_train_smote_rounded.csv` | Balanced rounded training target |
| `y_test_original.csv` | Original test target |
| `y_test_rounded.csv` | Rounded test target |
| `feature_decisions.csv` | Feature-selection decisions |
| `encoding_decisions.csv` | Encoding decisions |

---

# 14. Visualization Outputs

The `results/eda_visualizations/` directory contains the project's generated visualizations.

Examples include:

- `target_distribution.png` – distribution of the classification target.
- `categorical_distributions.png` – distributions of selected categorical variables.
- `categorical_vs_target.png` – relationships between categorical variables and `risk_level`.
- `distributions_original.png` – numerical distributions before rounding.
- `distributions_rounded.png` – numerical distributions after rounding.
- `boxplots_original.png` – numerical boxplots for the original data.
- `boxplots_rounded.png` – numerical boxplots for the rounded data.
- `feature_engineering_correlation_heatmap.png` – correlation analysis used during feature selection.
- `encoded_feature_correlation_matrix.png` – correlation analysis after encoding.
- `scaling_before_after.png` – comparison before and after scaling.
- `smote_class_distribution.png` – class distribution before and after SMOTE.

---

# 15. How to Run the Project

## Requirements

Python 3.x is recommended.

Install the main libraries used by the notebooks:

```bash
pip install pandas numpy matplotlib seaborn scikit-learn imbalanced-learn jupyter
```

## Open the project

Clone or download the repository and open the project folder in VS Code or another Jupyter-compatible environment.

The notebooks use **project-relative paths** rather than computer-specific absolute paths wherever possible. This allows the project to be run on different computers without changing paths manually.

## Recommended execution order

Run the individual notebooks in the following conceptual order:

1. `IT25100604_Data_Cleaning.ipynb`
2. `IT25100885_Outlier_Removal.ipynb`
3. `IT25101235_Feature_Engineering.ipynb`
4. `IT25101463_Encoding.ipynb`
5. `IT25101414_Scaling.ipynb`
6. `IT25100689_Class_Balancing.ipynb`
7. `group_pipeline.ipynb`

The `group_pipeline.ipynb` notebook represents the integrated workflow and should be treated as the final combined preprocessing pipeline.

---

# 16. Important Processing Decisions

### No missing-value imputation

No missing values were found, so imputation was unnecessary.

### No duplicate removal

No duplicate observations were found.

### No automatic deletion of statistical outliers

Potential outliers were investigated using IQR-based analysis. The final decision was to retain the observations rather than remove them solely because they were statistically flagged.

### No unnecessary encoding during cleaning

Encoding was kept as a separate preprocessing stage.

### No unnecessary scaling during cleaning

Scaling was kept as a separate preprocessing stage.

### Class imbalance handled separately

The original imbalance was preserved during cleaning and addressed later during classification preparation using SMOTE on training data only.

### Feature leakage prevention

Features that directly determine the classification target or act as inappropriate outcome proxies were excluded from the classification predictors.

---

# 17. Current Classification Feature Set

Before one-hot encoding, the selected classification predictors are:

```text
age
gender
academic_year
study_hours_per_day
exam_pressure
academic_performance
stress_level
anxiety_score
depression_score
sleep_hours
physical_activity
social_support
screen_time
financial_stress
family_expectation
```

After one-hot encoding `gender`, the feature matrix contains 17 predictor columns.

The classification target is:

```text
risk_level
```

The following variables are not used as classification predictors:

```text
burnout_score
mental_health_index
internet_usage
dropout_risk
age_group
stress_group
support_group
```

---

# 18. Reproducibility

The project uses fixed random seeds where stochastic operations are required.

In particular:

- Train/test splitting uses `random_state=42`.
- SMOTE uses `random_state=42`.
- Stratification is used for the classification split.

These settings allow the group to reproduce the same train/test membership and SMOTE results when the same data and preprocessing steps are used.

---

# 19. Viva / Progress Review Preparation

The progress review requires each group member to present at least one preprocessing technique. Each member should be able to:

1. Explain the preprocessing technique.
2. Explain why the technique was relevant to this dataset.
3. Show the implementation/code.
4. Show the resulting output.
5. Present at least one EDA visualization.
6. Interpret the visualization.

The group must also demonstrate that the individual contributions have been integrated into a logical combined preprocessing pipeline. fileciteturn24file0L21-L40

The repository structure and naming convention are designed to support this requirement. fileciteturn24file0L47-L58

---

# 20. Future Machine-Learning Work

The preprocessing stage prepares the data for the subsequent machine-learning phase of the assignment.

The next stages will involve:

- Selecting appropriate machine-learning algorithms.
- Building classification and/or regression models relevant to the defined targets.
- Creating appropriate preprocessing/model pipelines.
- Performing hyperparameter tuning where required.
- Evaluating models using metrics appropriate to each task.
- Using cross-validation where required.
- Comparing model performance.
- Interpreting the final results.

Model algorithms and final performance values are intentionally not claimed in this README until the model-development and evaluation stages have been completed.

---

# 21. Project Limitations and Considerations

The main considerations identified during preprocessing are:

- Severe class imbalance in `risk_level`.
- Potential target leakage through `burnout_score`.
- Redundant or derived features.
- Statistical outliers in numerical variables.
- The need to prevent information leakage during scaling and class balancing.
- The need to maintain a single consistent train/test split for the integrated workflow.

These issues are addressed through the preprocessing decisions documented throughout the project.

---

# 22. AI Usage

AI tools may be used as permitted by the course requirements for assistance with understanding concepts, debugging, improving code, and documenting the project.

Any AI assistance used by the group should be disclosed according to the assignment's requirements. The group remains responsible for understanding, verifying, testing, and explaining all submitted code and results.

---

# 23. Final Project Status

### Completed preprocessing components

- [x] Raw dataset included
- [x] Initial data validation and cleaning
- [x] Missing-value investigation
- [x] Duplicate investigation
- [x] Categorical consistency checks
- [x] Numerical validity checks
- [x] Outlier analysis
- [x] Original and rounded data versions
- [x] Feature selection / leakage analysis
- [x] Categorical encoding
- [x] Train/test split
- [x] Numerical scaling
- [x] Class balancing using SMOTE
- [x] EDA visualizations
- [x] Individual preprocessing notebooks
- [x] Integrated group preprocessing pipeline

### To be completed in later stages

- [ ] Machine-learning model development
- [ ] Hyperparameter tuning
- [ ] Model evaluation
- [ ] Cross-validation
- [ ] Model comparison
- [ ] Final interpretation of model results

---

# 24. Contact / Group Information

**Module:** IT2011 – Artificial Intelligence and Machine Learning  
**Academic Year:** Year 2 Semester 1 – 2026  
**Project:** Student Burnout Analysis

### Group members

| IT Number | Name | Contribution |
|---|---|---|
| IT25100604 | [Add name] | Data Cleaning and Initial Validation |
| IT25100689 | Jeniviya | Class Balancing using SMOTE |
| IT25100885 | [Add name] | Outlier Analysis and Treatment |
| IT25101235 | [Add name] | Feature Engineering / Feature Selection |
| IT25101414 | [Add name] | Feature Scaling |
| IT25101463 | Anfas | Categorical Encoding |

---

## Summary

This project establishes a reproducible preprocessing workflow for the Student Burnout Dataset. The dataset contains 2,000 observations and 23 variables. The preprocessing process validates the raw data, investigates outliers and feature relationships, removes inappropriate or redundant predictors for classification, encodes categorical variables, scales numerical predictors without using test information, and addresses severe class imbalance using SMOTE only on the training set.

The individual preprocessing work is integrated through `notebooks/group_pipeline.ipynb`, while the individual notebooks provide evidence of each member's contribution and support the group's progress-review requirements.
