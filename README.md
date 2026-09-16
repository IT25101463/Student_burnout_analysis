# Student Burnout Analysis -- AI/ML Group Assignment

## 1. Project Overview

This project investigates **student burnout** using a dataset containing
academic, psychological, lifestyle, social, and financial factors
associated with student well-being.

The project is developed for the **IT2011 -- Artificial Intelligence and
Machine Learning** group assignment. Its current stage focuses on data
cleaning, exploratory data analysis (EDA), feature preparation, scaling,
class balancing, and integration of the six preprocessing contributions
into a reproducible group pipeline.

The assignment requires each group member to demonstrate a preprocessing
technique, justify the technique for the assigned dataset, show its
implementation/output, and present at least one EDA visualization. The
group must also demonstrate a combined preprocessing pipeline.
fileciteturn31file0L21-L40

------------------------------------------------------------------------

# 2. Dataset

**Dataset:** Student Burnout Dataset

**Raw dataset:** `data/raw/student_burnout_sample_2000.csv`

### Dataset dimensions

-   **Observations:** 2,000
-   **Variables:** 23

The raw dataset contains variables representing areas such as:

-   Age
-   Gender
-   Academic year
-   Study hours per day
-   Exam pressure
-   Academic performance
-   Stress level
-   Anxiety score
-   Depression score
-   Sleep hours
-   Physical activity
-   Social support
-   Screen time
-   Financial stress
-   Family expectations
-   Burnout-related measures
-   Risk-related measures

The supplied raw dataset is preserved in `data/raw/` and is not
overwritten.

------------------------------------------------------------------------

# 3. Project Objectives

The project aims to:

1.  Validate and clean the raw dataset.
2.  Explore numerical and categorical distributions and relationships.
3.  Investigate potential numerical outliers.
4.  Identify redundant, derived, or leakage-prone features.
5.  Encode categorical variables appropriately.
6.  Scale numerical predictors.
7.  Address severe class imbalance in the `risk_level` classification
    target.
8.  Maintain separate original-precision and rounded-precision branches.
9.  Integrate the preprocessing contributions into a reproducible group
    pipeline.
10. Prepare the resulting datasets for subsequent machine-learning
    modelling and evaluation.

------------------------------------------------------------------------

# 4. Group Members and Responsibilities

  ----------------------------------------------------------------------------------------------
  Member            IT Number         Responsibility    Notebook
  ----------------- ----------------- ----------------- ----------------------------------------
  Member 1          **IT25100604**    Data Cleaning and `IT25100604_Data_Cleaning.ipynb`
                                      Initial           
                                      Validation        

  Member 2          **IT25100689**    Class Balancing   `IT25100689_Class_Balancing.ipynb`
                                      using SMOTE       

  Member 3          **IT25100885**    Outlier Analysis  `IT25100885_Outlier_Removal.ipynb`
                                      and Treatment     

  Member 4          **IT25101235**    Feature           `IT25101235_Feature_Engineering.ipynb`
                                      Engineering /     
                                      Feature Selection 

  Member 5          **IT25101414**    Feature Scaling   `IT25101414_Scaling.ipynb`

  Member 6          **IT25101463**    Categorical       `IT25101463_Encoding.ipynb`
                                      Encoding          
  ----------------------------------------------------------------------------------------------

------------------------------------------------------------------------

# 5. Preprocessing Contributions

## 5.1 IT25100604 -- Data Cleaning

**Notebook:** `notebooks/IT25100604_Data_Cleaning.ipynb`

The cleaning stage checks:

-   Missing values
-   Duplicate observations
-   Categorical consistency
-   Numerical validity
-   Negative values
-   Infinite values
-   Clearly impossible numerical values
-   Initial target distribution

### Findings

-   No missing values were detected.
-   No duplicate observations were identified.
-   No apparent categorical inconsistencies were detected.
-   No negative or infinite numerical values were detected.
-   No clearly impossible numerical values were identified during
    initial validation.
-   Statistical outliers were investigated separately rather than
    removed during initial cleaning.
-   Encoding and scaling were kept as later preprocessing stages.
-   Original numerical precision was preserved.

These findings are documented in
`results/logs/data_cleaning_decisions.md`.
fileciteturn31file1L68-L110

**Output:** `results/outputs/student_burnout_clean.csv`

------------------------------------------------------------------------

## 5.2 IT25100885 -- Outlier Analysis

**Notebook:** `notebooks/IT25100885_Outlier_Removal.ipynb`

Potential numerical outliers are investigated using the **Interquartile
Range (IQR)** method and the 1.5 × IQR rule.

The analysis maintains both original-precision and rounded-precision
versions.

The final decision was to retain observations rather than remove rows
solely because they were statistically flagged as outliers.

**Outputs:**

-   `student_burnout_clean_rounded.csv`
-   `student_burnout_outlier_treated_original.csv`
-   `student_burnout_outlier_treated_rounded.csv`

**Visualizations:**

-   `boxplots_original.png`
-   `boxplots_rounded.png`
-   `distributions_original.png`
-   `distributions_rounded.png`

**Decision log:** `results/logs/outlier_treatment_decisions.md`

------------------------------------------------------------------------

## 5.3 IT25101235 -- Feature Engineering / Selection

**Notebook:** `notebooks/IT25101235_Feature_Engineering.ipynb`

The feature-selection stage investigates redundancy, relationships,
derived variables, and potential target leakage.

### Excluded from the classification predictor set

-   `burnout_score` --- directly determines `risk_level`.
-   `mental_health_index` --- redundant composite measure.
-   `internet_usage` --- highly correlated with `screen_time`.
-   `dropout_risk` --- treated conservatively as an outcome/proxy
    variable.
-   `age_group` --- derived from `age`.
-   `stress_group` --- derived from `stress_level`.
-   `support_group` --- derived from `social_support`.

### Retained raw classification predictors

``` text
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

After one-hot encoding `gender`, the classification feature matrix
contains 17 predictor columns.

**Decision file:** `results/outputs/feature_decisions.csv`

**Log:** `results/logs/feature_selection_findings.md`

------------------------------------------------------------------------

## 5.4 IT25101463 -- Categorical Encoding

**Notebook:** `notebooks/IT25101463_Encoding.ipynb`

### Gender

One-hot encoding produces:

``` text
gender_Female
gender_Male
gender_Other
```

This avoids imposing an artificial order on the nominal categories.

### Academic year

`academic_year` is retained as an ordinal integer because the
academic-year values represent an ordered progression.

### Risk level

For classification:

``` text
Low    → 0
Medium → 1
High   → 2
```

This is a target-label representation rather than a claim that the
categories form a continuous numerical scale.

### Burnout score

`burnout_score` remains continuous when used as a regression target.

**Outputs:**

-   `student_burnout_encoded_original.csv`
-   `student_burnout_encoded_rounded.csv`

**Decision file:** `results/outputs/encoding_decisions.csv`

------------------------------------------------------------------------

## 5.5 IT25101414 -- Feature Scaling

**Notebook:** `notebooks/IT25101414_Scaling.ipynb`

`StandardScaler` is used for the numerical predictor features.

The 14 scaled numerical columns are:

``` text
age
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

The one-hot gender columns are kept as binary indicators rather than
scaled as continuous measurements.

### Exploratory full-dataset scaling

The notebook retains:

-   `student_burnout_full_data_scaled_original.csv`
-   `student_burnout_full_data_scaled_rounded.csv`

These are exploratory/reference outputs and are **not used as the final
modelling inputs**.

### Final leakage-safe scaling

For each branch, the train/test split is created first. `StandardScaler`
is fitted only on the training data and then used to transform the
corresponding test data.

**Original precision:**

-   `X_train_scaled_original.csv`
-   `X_test_scaled_original.csv`
-   `y_train_original.csv`
-   `y_test_original.csv`

**Rounded precision:**

-   `X_train_scaled_rounded.csv`
-   `X_test_scaled_rounded.csv`
-   `y_train_rounded.csv`
-   `y_test_rounded.csv`

------------------------------------------------------------------------

## 5.6 IT25100689 -- Class Balancing with SMOTE

**Notebook:** `notebooks/IT25100689_Class_Balancing.ipynb`

The classification target `risk_level` is severely imbalanced:

  Risk Level         Count
  ------------ -----------
  Low                1,529
  Medium               447
  High                  24
  **Total**      **2,000**

SMOTE is applied to the **training data only** after the required
preprocessing and scaling.

### Settings

-   `random_state=42`
-   `k_neighbors=5`

### Before SMOTE

  Class         Training count
  ----------- ----------------
  Low                    1,223
  Medium                   358
  High                      19
  **Total**          **1,600**

### After SMOTE

  Class         Training count
  ----------- ----------------
  Low                    1,223
  Medium                 1,223
  High                   1,223
  **Total**          **3,669**

The test set remains at 400 observations and is not oversampled.

**Outputs:**

-   `X_train_smote_original.csv`
-   `y_train_smote_original.csv`
-   `X_train_smote_rounded.csv`
-   `y_train_smote_rounded.csv`

**Visualization:**
`results/eda_visualizations/smote_class_distribution.png`

**Decision log:** `results/logs/smote_decisions.md`

------------------------------------------------------------------------

# 6. Exploratory Data Analysis

EDA is used to understand the structure, distributions, relationships,
potential outliers, class imbalance, and effects of preprocessing.

Visualizations are stored in:

`results/eda_visualizations/`

The repository contains visualizations covering areas such as:

-   Feature-type distribution
-   Numerical distributions
-   Numerical boxplots
-   Categorical distributions
-   Categorical variables versus `risk_level`
-   Correlation analysis
-   Feature-selection relationships
-   Scaling before/after transformation
-   SMOTE class distribution
-   Encoding-related analysis

The assignment requires each member to present at least one EDA
visualization and interpret it as part of their preprocessing
contribution. fileciteturn31file0L21-L40

------------------------------------------------------------------------

# 7. Classification and Regression Targets

## Classification

**Target:** `risk_level`

Classes:

-   Low
-   Medium
-   High

For classification processing:

``` text
Low    = 0
Medium = 1
High   = 2
```

### Classification leakage prevention

`burnout_score` is excluded from classification predictors because it
directly determines `risk_level`.

Other redundant, derived, or outcome/proxy variables are excluded
according to the feature-selection decisions.

## Regression

**Target:** `burnout_score`

`burnout_score` remains a continuous variable when it is used as a
regression target.

The feature preparation for classification and regression should remain
target-specific so that one target is not inadvertently used as a
predictor of itself.

------------------------------------------------------------------------

# 8. Integrated Preprocessing Pipeline

The integrated pipeline is implemented in:

`notebooks/group_pipeline.ipynb`

The overall workflow is:

``` text
Raw Dataset
    ↓
Data Cleaning / Validation
    ↓
Outlier Analysis / Treatment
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

The group pipeline integrates the individual preprocessing contributions
into one logical workflow.

------------------------------------------------------------------------

# 9. Train/Test Split

The classification preparation uses a reproducible **80/20 stratified
split**.

### Settings

-   Training: 80%
-   Testing: 20%
-   `random_state=42`
-   Stratification: `risk_level`

This produces:

-   1,600 training observations before SMOTE
-   400 testing observations

The same train/test indices are used for the original and rounded
branches so that later comparisons use the same observations.

------------------------------------------------------------------------

# 10. Data Leakage Prevention

The project uses the following safeguards:

### Scaling

`StandardScaler` is fitted only on the training data and then applied to
the corresponding test data.

### SMOTE

SMOTE is applied only to training data.

### Test set

The test set is not oversampled and is retained as unseen data for later
model evaluation.

### Target leakage

`burnout_score` is excluded from the classification predictor set
because it directly determines `risk_level`.

------------------------------------------------------------------------

# 11. Original and Rounded Versions

Two precision conditions are maintained:

### Original precision

The original numerical precision is preserved.

### Rounded precision

Selected numerical variables are rounded according to the documented
rounding rules.

Both branches use the same train/test observations. This allows the
effect of numerical rounding to be examined without changing the
underlying train/test membership.

------------------------------------------------------------------------

# 12. Repository Structure

The assignment specifies a repository containing a README, raw data, one
preprocessing notebook per member, the integrated group pipeline, EDA
visualizations, optional logs, and processed outputs.
fileciteturn31file0L47-L58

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

------------------------------------------------------------------------

# 13. Main Output Files

## Cleaning and feature decisions

``` text
student_burnout_clean.csv
student_burnout_clean_rounded.csv
student_burnout_outlier_treated_original.csv
student_burnout_outlier_treated_rounded.csv
student_burnout_encoded_original.csv
student_burnout_encoded_rounded.csv
feature_decisions.csv
encoding_decisions.csv
```

## Exploratory scaling

``` text
student_burnout_full_data_scaled_original.csv
student_burnout_full_data_scaled_rounded.csv
```

These are retained for exploratory/reference purposes and are not the
final modelling inputs.

## Leakage-safe scaled data

``` text
X_train_scaled_original.csv
X_test_scaled_original.csv
y_train_original.csv
y_test_original.csv

X_train_scaled_rounded.csv
X_test_scaled_rounded.csv
y_train_rounded.csv
y_test_rounded.csv
```

## SMOTE-balanced training data

``` text
X_train_smote_original.csv
y_train_smote_original.csv

X_train_smote_rounded.csv
y_train_smote_rounded.csv
```

------------------------------------------------------------------------

# 14. How to Run

## Requirements

Python 3.x is recommended.

Install the main packages:

``` bash
pip install pandas numpy matplotlib seaborn scikit-learn imbalanced-learn jupyter
```

## Open the project

Open the `Student_burnout_analysis` folder in VS Code or another
Jupyter-compatible environment.

The notebooks use project-relative paths so that they can be run without
computer-specific Windows paths.

## Recommended individual notebook order

1.  `IT25100604_Data_Cleaning.ipynb`
2.  `IT25100885_Outlier_Removal.ipynb`
3.  `IT25101235_Feature_Engineering.ipynb`
4.  `IT25101463_Encoding.ipynb`
5.  `IT25101414_Scaling.ipynb`
6.  `IT25100689_Class_Balancing.ipynb`

The integrated workflow is represented by:

7.  `group_pipeline.ipynb`

------------------------------------------------------------------------

# 15. Important Processing Decisions

### Missing values

No missing values were found, so imputation was unnecessary.

### Duplicates

No duplicate observations were found.

### Statistical outliers

Potential outliers were investigated using IQR-based analysis.
Observations were not removed solely because they were statistically
flagged.

### Feature selection

Redundant, derived, or leakage-prone variables were excluded from the
classification predictor set.

### Encoding

Gender uses one-hot encoding. Academic year retains its ordered
representation. The classification target uses numerical labels.

### Scaling

StandardScaler is used for the selected numerical predictor features.
The final scaler is fitted using training data only.

### Class imbalance

The original imbalance is preserved until the training stage. SMOTE is
then applied only to the training data.

### Precision comparison

Original and rounded branches are maintained separately and use the same
train/test observations.

------------------------------------------------------------------------

# 16. Reproducibility

Fixed random states are used where stochastic operations are required:

-   Train/test split: `random_state=42`
-   SMOTE: `random_state=42`
-   Stratified splitting based on `risk_level`

The same train/test membership is maintained for the original and
rounded branches.

------------------------------------------------------------------------

# 17. Progress Review / Viva

The assignment requires each group member to:

1.  Explain their preprocessing technique.
2.  Justify why it was needed.
3.  Show the implementation and output.
4.  Present at least one EDA visualization.
5.  Interpret the visualization.

The group must also demonstrate a combined preprocessing pipeline that
integrates the members' work. fileciteturn31file0L21-L40

------------------------------------------------------------------------

# 18. Future Machine-Learning Work

The current repository prepares the data for the subsequent modelling
stage.

Future work includes:

-   Classification model development.
-   Regression model development where required.
-   Hyperparameter tuning.
-   Cross-validation.
-   Model evaluation using appropriate metrics.
-   Model comparison.
-   Interpretation of final model results.

No final model performance claims are made in this README until those
stages have been completed.

------------------------------------------------------------------------

# 19. Final Status

### Completed

-   [x] Raw dataset included
-   [x] Data cleaning and validation
-   [x] Initial EDA
-   [x] Numerical outlier analysis
-   [x] Original and rounded data versions
-   [x] Feature selection and leakage analysis
-   [x] Categorical encoding
-   [x] Train/test split
-   [x] Numerical scaling
-   [x] SMOTE class balancing
-   [x] EDA visualizations
-   [x] Individual preprocessing notebooks
-   [x] Integrated preprocessing pipeline
-   [x] Preprocessing decision logs

### Subsequent stage

-   [ ] Machine-learning model development
-   [ ] Hyperparameter tuning
-   [ ] Cross-validation
-   [ ] Model evaluation
-   [ ] Model comparison
-   [ ] Final interpretation

------------------------------------------------------------------------

# 20. Group Information

**Module:** IT2011 -- Artificial Intelligence and Machine Learning

**Academic Year:** Year 2 Semester 1 -- 2026

**Project:** Student Burnout Analysis

  IT Number    Name           Contribution
  ------------ -------------- -----------------------------------------
  IT25100604   \[Add name\]   Data Cleaning and Initial Validation
  IT25100689   Jeniviya       Class Balancing using SMOTE
  IT25100885   \[Add name\]   Outlier Analysis and Treatment
  IT25101235   \[Add name\]   Feature Engineering / Feature Selection
  IT25101414   \[Add name\]   Feature Scaling
  IT25101463   Anfas          Categorical Encoding

------------------------------------------------------------------------

## Summary

The project establishes a modular preprocessing workflow for the Student
Burnout Dataset. It validates the raw data, investigates outliers and
feature relationships, removes inappropriate or redundant classification
predictors, encodes categorical variables, performs leakage-safe
scaling, and addresses the severe `risk_level` class imbalance using
SMOTE only on the training data.

The six individual notebooks document the group members' preprocessing
contributions, while `group_pipeline.ipynb` integrates the preprocessing
stages into a single workflow.
