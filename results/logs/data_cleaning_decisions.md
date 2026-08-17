# Data Cleaning Decisions

## Dataset
Student Burnout Dataset

## Dataset Size
- 2,000 observations
- 23 variables

## Missing Values
No missing values were detected. Therefore, no missing-value imputation was required.

## Duplicate Rows
No duplicate observations were identified. Therefore, no duplicate rows were removed.

## Categorical Variables
The categorical variables were checked for inconsistent values and formatting issues. No apparent inconsistencies were detected.

## Numerical Variables
Numerical variables were checked for minimum and maximum values, negative values, and infinite values. No negative or infinite values were detected, and no clearly impossible values were identified during the initial validation.

## Outliers
Potential statistical outliers were not removed during the initial cleaning stage. Outlier analysis will be performed during the numerical EDA stage.

## Target Variable
The target variable `risk_level` was retained in its original categorical form. Encoding will be performed during the later encoding stage.

## Class Imbalance
The target variable is highly imbalanced:
- Low: 1,529
- Medium: 447
- High: 24

The class distribution was not modified during the initial cleaning stage. The imbalance will be considered during model development and evaluation.

## Feature Relationships
`age_group`, `stress_group`, and `support_group` appear to represent grouped versions of existing numerical variables. They were retained during the cleaning stage. Their usefulness and potential redundancy will be investigated during feature selection.

## Rounding
No numerical rounding was performed. Original numerical precision was preserved for the later comparison between the original-precision and rounded datasets.

## Encoding and Scaling
No encoding, normalization, or standardization was performed during the initial cleaning stage.