# Student Burnout Analysis -- Project Workflow

## 1. Project Overview

This project prepares the Student Burnout Dataset for subsequent
machine-learning development. The workflow combines the six group
members' preprocessing contributions into one reproducible preprocessing
process.

The assignment requires each member to demonstrate a preprocessing
technique, justify its use, show its implementation/output, and present
at least one relevant EDA visualization. The group must also demonstrate
an integrated preprocessing pipeline. fileciteturn31file0L21-L40

------------------------------------------------------------------------

## 2. Dataset

**Dataset:** Student Burnout Dataset

**Raw file:** `data/raw/student_burnout_sample_2000.csv`

**Size:** - 2,000 observations - 23 variables

The raw dataset is preserved and is not overwritten by preprocessing.

------------------------------------------------------------------------

# 3. Individual Preprocessing Contributions

## Step 1 -- IT25100604

### Data Cleaning and Initial Validation

**Notebook:** `notebooks/IT25100604_Data_Cleaning.ipynb`

**Input:** `data/raw/student_burnout_sample_2000.csv`

### Tasks

-   Inspect dataset shape and data types.
-   Check missing values.
-   Check duplicate observations.
-   Check categorical-value consistency.
-   Check numerical values for invalid, negative, or infinite values.
-   Check for clearly impossible numerical values.
-   Inspect the initial `risk_level` distribution.
-   Document cleaning decisions.

### Decisions

-   No missing-value imputation was required.
-   No duplicate rows were removed.
-   No categorical inconsistencies were identified.
-   No negative or infinite numerical values were identified.
-   Statistical outliers were not removed during initial cleaning.
-   Encoding, scaling, and SMOTE were not performed during cleaning.
-   Original numerical precision was preserved.

These decisions are consistent with the documented cleaning analysis.
fileciteturn31file1L68-L110

**Output:** `results/outputs/student_burnout_clean.csv`

**Decision log:** `results/logs/data_cleaning_decisions.md`

------------------------------------------------------------------------

## Step 2 -- IT25100885

### Outlier Analysis and Treatment

**Notebook:** `notebooks/IT25100885_Outlier_Removal.ipynb`

**Inputs:** - `results/outputs/student_burnout_clean.csv` -
`results/outputs/student_burnout_clean_rounded.csv`

### Tasks

-   Investigate numerical distributions.
-   Identify potential statistical outliers.
-   Use the IQR method and the 1.5 × IQR rule.
-   Produce boxplots and distribution visualizations.
-   Evaluate whether flagged observations are plausible.
-   Document the final outlier-treatment decision.
-   Maintain original and rounded precision versions.

### Decision

Statistical outliers were investigated but observations were not removed
solely because they were flagged by the IQR rule. The final datasets
retain the observations.

### Outputs

-   `results/outputs/student_burnout_clean_rounded.csv`
-   `results/outputs/student_burnout_outlier_treated_original.csv`
-   `results/outputs/student_burnout_outlier_treated_rounded.csv`

### Visualizations

-   `results/eda_visualizations/boxplots_original.png`
-   `results/eda_visualizations/boxplots_rounded.png`
-   `results/eda_visualizations/distributions_original.png`
-   `results/eda_visualizations/distributions_rounded.png`

**Decision log:** `results/logs/outlier_treatment_decisions.md`

------------------------------------------------------------------------

## Step 3 -- IT25101235

### Feature Engineering and Feature Selection

**Notebook:** `notebooks/IT25101235_Feature_Engineering.ipynb`

### Purpose

Investigate feature relationships, redundancy, derived variables, and
potential target leakage before model development.

### Features excluded from the classification predictor set

-   `burnout_score` --- directly determines `risk_level` and would cause
    target leakage.
-   `mental_health_index` --- redundant composite measure.
-   `internet_usage` --- highly correlated/redundant with `screen_time`.
-   `dropout_risk` --- treated conservatively as an outcome/proxy
    variable.
-   `age_group` --- derived representation of `age`.
-   `stress_group` --- derived representation of `stress_level`.
-   `support_group` --- derived representation of `social_support`.

### Retained raw classification predictors

-   `age`
-   `gender`
-   `academic_year`
-   `study_hours_per_day`
-   `exam_pressure`
-   `academic_performance`
-   `stress_level`
-   `anxiety_score`
-   `depression_score`
-   `sleep_hours`
-   `physical_activity`
-   `social_support`
-   `screen_time`
-   `financial_stress`
-   `family_expectation`

After one-hot encoding `gender`, the classification feature matrix
contains 17 predictor columns.

**Decision file:** `results/outputs/feature_decisions.csv`

**Decision log:** `results/logs/feature_selection_findings.md`

------------------------------------------------------------------------

## Step 4 -- IT25101463

### Categorical Encoding

**Notebook:** `notebooks/IT25101463_Encoding.ipynb`

### Encoding decisions

#### Gender

One-hot encoding is applied:

-   `gender_Female`
-   `gender_Male`
-   `gender_Other`

This avoids imposing an artificial ordering on the nominal gender
categories.

#### Academic year

`academic_year` is retained as an ordinal integer because the
academic-year values represent an ordered progression.

#### Risk level

For classification:

-   Low → 0
-   Medium → 1
-   High → 2

This is a target-label encoding and does not treat the categories as a
continuous numerical scale.

#### Burnout score

`burnout_score` remains continuous when it is used as a regression
target.

**Outputs:**

-   `results/outputs/student_burnout_encoded_original.csv`
-   `results/outputs/student_burnout_encoded_rounded.csv`

**Decision file:** `results/outputs/encoding_decisions.csv`

------------------------------------------------------------------------

## Step 5 -- IT25101414

### Feature Scaling

**Notebook:** `notebooks/IT25101414_Scaling.ipynb`

### Method

`StandardScaler` is used for the 14 continuous/numerical predictor
columns:

-   `age`
-   `academic_year`
-   `study_hours_per_day`
-   `exam_pressure`
-   `academic_performance`
-   `stress_level`
-   `anxiety_score`
-   `depression_score`
-   `sleep_hours`
-   `physical_activity`
-   `social_support`
-   `screen_time`
-   `financial_stress`
-   `family_expectation`

The one-hot gender columns are not scaled as continuous measurements.

### Exploratory scaling

Full-dataset scaling outputs are retained only as exploratory/reference
outputs:

-   `student_burnout_full_data_scaled_original.csv`
-   `student_burnout_full_data_scaled_rounded.csv`

These are not the final modelling inputs because the final scaler is
fitted after the train/test split.

### Leakage-safe scaling

For each precision branch:

1.  Create the common stratified train/test split.
2.  Fit `StandardScaler` only on the training data.
3.  Transform the training data.
4.  Transform the corresponding test data using the fitted scaler.
5.  Save the resulting train/test features and labels.

### Leakage-safe outputs

Original precision: - `X_train_scaled_original.csv` -
`X_test_scaled_original.csv` - `y_train_original.csv` -
`y_test_original.csv`

Rounded precision: - `X_train_scaled_rounded.csv` -
`X_test_scaled_rounded.csv` - `y_train_rounded.csv` -
`y_test_rounded.csv`

------------------------------------------------------------------------

## Step 6 -- IT25100689

### Class Balancing Using SMOTE

**Notebook:** `notebooks/IT25100689_Class_Balancing.ipynb`

### Target

`risk_level`

Original class distribution:

  Class      Count
  -------- -------
  Low        1,529
  Medium       447
  High          24

### Procedure

The class-balancing notebook loads the already-scaled train/test
datasets.

SMOTE is applied **only to the training data**.

Settings:

-   `random_state=42`
-   `k_neighbors=5`

### Training distribution

Before SMOTE:

  Class         Training count
  ----------- ----------------
  Low                    1,223
  Medium                   358
  High                      19
  **Total**          **1,600**

After SMOTE:

  Class         Training count
  ----------- ----------------
  Low                    1,223
  Medium                 1,223
  High                   1,223
  **Total**          **3,669**

The test set remains at 400 observations and is not modified by SMOTE.

### Outputs

Original precision: - `X_train_smote_original.csv` -
`y_train_smote_original.csv`

Rounded precision: - `X_train_smote_rounded.csv` -
`y_train_smote_rounded.csv`

**Visualization:**
`results/eda_visualizations/smote_class_distribution.png`

**Decision log:** `results/logs/smote_decisions.md`

------------------------------------------------------------------------

# 4. Integrated Group Pipeline

**Notebook:** `notebooks/group_pipeline.ipynb`

The integrated pipeline combines the individual preprocessing decisions.

### Final classification workflow

``` text
Raw Dataset
    ↓
Data Cleaning / Validation
    ↓
Outlier Analysis and Treatment
    ↓
Original + Rounded Versions
    ↓
Feature Selection
    ↓
Categorical Encoding
    ↓
80/20 Stratified Train/Test Split
    ↓
StandardScaler
    ↓
SMOTE on Training Data Only
    ↓
Final Classification Data
    ↓
Machine-Learning Modelling
```

### Train/test split

-   Training proportion: 80%
-   Testing proportion: 20%
-   `random_state=42`
-   Stratified using `risk_level`

Expected split:

-   1,600 training observations before SMOTE
-   400 testing observations

The same train/test membership is used for the original and rounded
branches so that their later comparison is based on the same
observations.

------------------------------------------------------------------------

# 5. Original and Rounded Branches

Two precision conditions are maintained.

### Original precision

The original numerical precision is retained.

Final classification preparation:

``` text
X_train_scaled_original
        ↓
X_train_smote_original

X_test_scaled_original
        ↓
untouched test data
```

### Rounded precision

The agreed rounding rules are applied before the final classification
preprocessing.

Final classification preparation:

``` text
X_train_scaled_rounded
        ↓
X_train_smote_rounded

X_test_scaled_rounded
        ↓
untouched test data
```

The two branches use the same train/test indices.

------------------------------------------------------------------------

# 6. Data Leakage Prevention

The project follows these rules:

-   The final scaler is fitted only on training data.
-   The fitted scaler is then applied to the corresponding test data.
-   SMOTE is applied only to training data.
-   The test set is never oversampled.
-   `burnout_score` is excluded from classification predictors because
    it directly determines `risk_level`.
-   The same train/test split is maintained across the original and
    rounded branches.

------------------------------------------------------------------------

# 7. Final Output Files

The main preprocessing outputs are stored in `results/outputs/`.

### Cleaning and feature decisions

-   `student_burnout_clean.csv`
-   `student_burnout_clean_rounded.csv`
-   `student_burnout_outlier_treated_original.csv`
-   `student_burnout_outlier_treated_rounded.csv`
-   `student_burnout_encoded_original.csv`
-   `student_burnout_encoded_rounded.csv`
-   `feature_decisions.csv`
-   `encoding_decisions.csv`

### Exploratory full-dataset scaling

-   `student_burnout_full_data_scaled_original.csv`
-   `student_burnout_full_data_scaled_rounded.csv`

### Leakage-safe scaled data

-   `X_train_scaled_original.csv`
-   `X_test_scaled_original.csv`
-   `y_train_original.csv`
-   `y_test_original.csv`
-   `X_train_scaled_rounded.csv`
-   `X_test_scaled_rounded.csv`
-   `y_train_rounded.csv`
-   `y_test_rounded.csv`

### SMOTE-balanced training data

-   `X_train_smote_original.csv`
-   `y_train_smote_original.csv`
-   `X_train_smote_rounded.csv`
-   `y_train_smote_rounded.csv`

------------------------------------------------------------------------

# 8. EDA Outputs

The repository stores EDA visualizations in:

`results/eda_visualizations/`

These include visualizations produced by the individual preprocessing
notebooks, such as:

-   Feature-type distribution
-   Numerical distributions
-   Numerical boxplots
-   Categorical distributions
-   Categorical variables versus `risk_level`
-   Correlation analysis
-   Feature-engineering relationship analysis
-   Scaling before/after visualization
-   SMOTE class-distribution visualization
-   Encoding-related analysis

Each group member should be able to explain at least one visualization
associated with their preprocessing contribution.

------------------------------------------------------------------------

# 9. Logs and Documentation

Preprocessing decisions are documented in:

`results/logs/`

The logs include:

-   `data_cleaning_decisions.md`
-   `outlier_treatment_decisions.md`
-   `feature_selection_findings.md`
-   `encoding_decisions.md`
-   `smote_decisions.md`
-   `categorical_eda_target_analysis.md`

These documents record the reasoning and handoff between preprocessing
stages.

------------------------------------------------------------------------

# 10. Recommended Execution Order

For the individual notebooks:

1.  `IT25100604_Data_Cleaning.ipynb`
2.  `IT25100885_Outlier_Removal.ipynb`
3.  `IT25101235_Feature_Engineering.ipynb`
4.  `IT25101463_Encoding.ipynb`
5.  `IT25101414_Scaling.ipynb`
6.  `IT25100689_Class_Balancing.ipynb`

The integrated workflow is represented separately by:

7.  `group_pipeline.ipynb`

The group pipeline is the source of truth for the final combined
preprocessing workflow.

------------------------------------------------------------------------

# 11. Repository Structure

The required assignment structure is:

``` text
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
└── results/
    ├── eda_visualizations/
    ├── logs/
    └── outputs/
```

The assignment specification explicitly requires the README, one
preprocessing notebook per member, the integrated
`group_pipeline.ipynb`, EDA visualizations, optional logs, and final
processed outputs. fileciteturn31file0L47-L58

------------------------------------------------------------------------

# 12. Handoff to Machine Learning

After preprocessing:

### Classification training data

Use:

-   `X_train_smote_original.csv`
-   `y_train_smote_original.csv`

or:

-   `X_train_smote_rounded.csv`
-   `y_train_smote_rounded.csv`

### Classification test data

Use:

-   `X_test_scaled_original.csv`
-   `y_test_original.csv`

or:

-   `X_test_scaled_rounded.csv`
-   `y_test_rounded.csv`

The test data remains untouched by SMOTE.

Model development, hyperparameter tuning, cross-validation, and final
evaluation are handled in the subsequent machine-learning stage.
