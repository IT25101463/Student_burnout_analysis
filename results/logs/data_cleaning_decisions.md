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

---

## Update: Finalization and Initial EDA (IT25100604_Data_Cleaning.ipynb)

The sections below document the finalization of the data-cleaning notebook and the initial EDA work. All decisions above remain unchanged; nothing was deleted or reversed. This update only adds verification detail and documents the EDA graphs that were created.

### Dataset Size (re-verified)
- 2,000 observations
- 23 variables
Re-verified by reloading the raw dataset and the saved cleaned dataset. Shapes match.

### Missing Values (re-verified)
0 missing values across all 23 columns. Confirmed identical after save/reload.

### Duplicate Rows (re-verified)
0 duplicate rows. Confirmed identical after save/reload.

### Categorical Validation (re-verified)
- `gender`: Male, Female, Other (3 categories)
- `risk_level`: Low, Medium, High (3 categories)
- `stress_group`: Low (0-3), Medium (4-7), High (8-10) (3 categories)
- `support_group`: Low (0-3), Medium (4-7), High (8-10) (3 categories)
- `age_group`: <20, 21-23, >23 (3 categories)

No inconsistent labels or formatting issues found.

### Numerical Validation (re-verified)
No negative values, no infinite values across all 18 numerical columns. Some variables (`study_hours_per_day`, `screen_time`, `internet_usage`) contain values slightly above 10, consistent with the original assessment — retained as not clearly invalid; flagged for the outlier-analysis stage.

### Target Variable (re-verified)
`risk_level` retained as categorical text (Low/Medium/High). Not encoded.

### Class Imbalance (re-verified)
- Low: 1,529 (76.45%)
- Medium: 447 (22.35%)
- High: 24 (1.20%)

Matches prior documentation exactly. Not modified.

### Feature Redundancy Observation (re-verified)
Confirmed grouped/numerical correspondences:
- `age` → `age_group`
- `stress_level` → `stress_group`
- `social_support` → `support_group`

All three retained; no feature selection performed in this notebook.

### Outlier Handling
Statistical outliers were visually identified via boxplots (see `numerical_boxplots.png` below) but **not removed, capped, or winsorized**. Deferred to `IT25100885_Outlier_Removal.ipynb`.

### Rounding
No rounding applied (`round()`, `np.round()`, etc. not used). Original numerical precision preserved in the saved dataset.

### Encoding / Scaling / Balancing
None performed. Deferred to `IT25101463_Encoding.ipynb`, `IT25101414_Scaling.ipynb`, `IT25100604_Class_Balancing.ipynb`, and `IT25100689_SMOTE_Class_Balancing.ipynb` respectively.

### Repository Path Correction
The notebook previously referenced an outdated repository layout (`../../01_data/raw/...`, `../../01_data/processed/...`). These have been corrected to match the current repository structure:
- Raw data: `data/raw/student_burnout_sample_2000.csv`
- Cleaned output: `results/outputs/student_burnout_clean.csv`
- EDA visualizations: `results/eda_visualizations/`

### EDA Visualizations Created

All saved to `results/eda_visualizations/`:

- `risk_level_distribution.png` — bar chart of `risk_level` class counts and percentages; used to visualize target class imbalance.
- `numerical_distributions.png` — histograms of all 18 numerical variables in a single compact multi-subplot figure; used to understand numerical feature distributions.
- `numerical_boxplots.png` — boxplots of all numerical variables; used to visually identify potential statistical outliers for later investigation. No observations were removed at this stage.
- `categorical_distributions.png` — count plots for `gender`, `academic_year`, `age_group`, `stress_group`, `support_group`, and `risk_level`; used to understand categorical feature frequencies.
- `numerical_correlation_heatmap.png` — correlation heatmap computed on numerical variables only (no categorical encoding performed for this purpose); used to investigate relationships among numerical variables. Not used for feature removal.
- `burnout_relationship_plots.png` — scatter plots of `stress_level`, `anxiety_score`, and `depression_score` against `burnout_score`; included because these are the conceptually central variables in a burnout dataset, and the plots provide a sanity check that they behave as expected (positive association with burnout) before downstream modeling work.

### Cleaned Dataset Output
Saved to `results/outputs/student_burnout_clean.csv`. Reloaded and re-verified: shape (2000, 23), 0 missing values, 0 duplicate rows, 0 infinite values, target distribution unchanged, all 23 original columns retained.