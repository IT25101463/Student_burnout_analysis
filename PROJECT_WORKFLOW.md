# Project Workflow

## Step 1 – Dharshan

### Data Cleaning and Initial EDA

**Input:**

`data/raw/student_burnout_sample_2000.csv`

**Tasks:**

- Inspect and validate the raw dataset.
- Check dataset shape and data types.
- Check for missing values.
- Check for duplicate rows.
- Check categorical value consistency.
- Check numerical values for invalid, negative, or infinite values.
- Analyze the target variable `risk_level`.
- Document the existing class imbalance.
- Generate initial EDA visualizations.
- Generate numerical distribution plots.
- Generate numerical boxplots for potential outlier identification.
- Generate categorical distribution plots.
- Generate a numerical correlation heatmap.
- Document all cleaning decisions.

**Important:**

Dharshan must NOT:

- Remove statistical outliers.
- Encode categorical variables.
- Scale numerical variables.
- Apply SMOTE.
- Perform feature selection.
- Round numerical values.

**Input/Output:**

Input:

`data/raw/student_burnout_sample_2000.csv`

Outputs:

`notebooks/IT25100689_Data_Cleaning.ipynb`

`results/outputs/student_burnout_clean.csv`

`results/eda_visualizations/`

`data_cleaning_decisions.md`

---

## Step 2 – Rithika

### Numerical EDA and Outlier Analysis

**Input:**

`results/outputs/student_burnout_clean.csv`

**Tasks:**

- Perform detailed numerical EDA.
- Analyze numerical feature distributions.
- Generate appropriate numerical visualizations.
- Investigate potential statistical outliers.
- Use appropriate statistical methods such as IQR where applicable.
- Document potential outliers.
- Determine and document recommended outlier treatment.
- Provide findings to the feature-selection/final preprocessing stages.

**Important:**

Rithika should not independently perform:

- Encoding.
- Scaling.
- SMOTE.
- Final feature selection.

**Outputs:**

`notebooks/IT25100885_Outlier_Removal.ipynb`

Numerical EDA visualizations:

`results/eda_visualizations/`

Outlier analysis/findings for the group.

---

## Step 3 – Nivetha

### Categorical EDA and Target Analysis

**Input:**

`results/outputs/student_burnout_clean.csv`

**Tasks:**

- Analyze categorical variables.
- Analyze the target variable `risk_level`.
- Generate categorical distribution visualizations.
- Analyze the distribution of the target classes.
- Document the class imbalance.
- Investigate relationships between important categorical variables and `risk_level`.
- Provide findings for feature selection and class balancing.

**Important:**

Do not encode the categorical variables at this stage.

Do not apply SMOTE at this stage.

**Outputs:**

`notebooks/03_categorical_EDA/`

Categorical and target visualizations:

`results/eda_visualizations/`

Categorical EDA and target-analysis findings.

---

## Step 4 – Aakil

### Relationships, Correlation and Feature Selection

**Input:**

`results/outputs/student_burnout_clean.csv`

Rithika's numerical EDA and outlier findings.

Nivetha's categorical EDA and target findings.

**Tasks:**

- Investigate relationships between features.
- Analyze numerical correlations.
- Investigate relationships between categorical variables and the target.
- Identify potentially redundant variables.
- Specifically investigate:
  - `age_group`
  - `stress_group`
  - `support_group`
- Decide which features should be retained or removed.
- Document the reasoning behind each feature-selection decision.

**Important:**

Do not independently perform the final encoding, scaling, or SMOTE.

**Outputs:**

`notebooks/IT25101235_Feature_Engineering.ipynb`

`04_decisions/feature_decisions.csv`

Feature-selection findings/documentation.

---

## Step 5 – Anfas

### Encoding

**Input:**

`results/outputs/student_burnout_clean.csv`

`04_decisions/feature_decisions.csv`

Aakil's feature-selection findings.

**Tasks:**

- Apply the agreed feature-selection decisions.
- Identify categorical variables that require encoding.
- Select appropriate encoding methods.
- Encode the predictor variables according to the agreed approach.
- Prepare the target variable according to the agreed modelling strategy.
- Document all encoding decisions.
- Ensure the encoding process does not cause data leakage.
- Create a reusable encoding pipeline.

**Outputs:**

`notebooks/IT25101463_Encoding.ipynb`

`04_decisions/encoding_decisions.csv`

Encoding pipeline.

---

## Step 6 – Nivetha

### Scaling

**Input:**

The feature-selected and encoded dataset.

Anfas's encoding pipeline.

**Tasks:**

- Identify numerical features that require scaling.
- Evaluate appropriate scaling methods.
- Select the agreed scaling method.
- Prepare the scaling pipeline.
- Ensure the scaler is fitted using training data only.
- Document the scaling decision.

**Important:**

Do not apply SMOTE at this stage.

**Outputs:**

Scaling notebook/work.

Scaling decision/documentation.

Reusable scaling component for the final preprocessing pipeline.

---

## Step 7 – Jeniviya

### Class Balancing Using SMOTE

**Input:**

Final training data after the required feature selection, encoding and scaling.

Target variable:

`risk_level`

**Tasks:**

- Analyze the class distribution of the training data.
- Apply SMOTE to the training data only.
- Do NOT apply SMOTE to the test set.
- Compare class distributions before and after SMOTE.
- Generate class-distribution visualizations.
- Verify that the test set remains untouched.
- Document the SMOTE configuration and decisions.
- Prepare the balanced training data/preprocessing component for the final pipeline.

**Outputs:**

`notebooks/IT25100689_SMOTE_Class_Balancing.ipynb`

SMOTE/class-distribution visualizations:

`results/eda_visualizations/`

Balanced training data/preprocessing component.

---

## Step 8 – Final Preprocessing Pipeline

### Group Integration

**Responsible:**

Dharshan + relevant preprocessing members

**Inputs:**

- Clean dataset
- `04_decisions/feature_decisions.csv`
- `04_decisions/encoding_decisions.csv`
- Encoding pipeline
- Scaling pipeline
- SMOTE preprocessing component

**Tasks:**

- Integrate all agreed preprocessing decisions.
- Apply the agreed feature-selection decisions.
- Apply encoding.
- Perform the train/test split correctly.
- Ensure preprocessing steps that learn from data are fitted using training data only.
- Apply scaling correctly.
- Apply SMOTE to training data only.
- Keep the test set untouched by SMOTE.
- Create the original-precision dataset.
- Create the rounded numerical dataset.
- Verify the final datasets.

**Important:**

The final preprocessing pipeline must be agreed upon by the group.

No member should independently change another member's preprocessing decisions.

**Main output:**

`notebooks/group_pipeline.ipynb`

---

## Step 9 – Final Datasets

### Original Precision vs Rounded Precision

The project will compare two preprocessing/model-training conditions.

### Version 1 – Original Precision

Numerical values retain their original precision.

Outputs should include:

`X_train_original.csv`

`X_test_original.csv`

### Version 2 – Rounded Precision

The agreed numerical variables are rounded to the selected number of decimal places.

Outputs should include:

`X_train_rounded.csv`

`X_test_rounded.csv`

### Target Data

The corresponding target datasets:

`y_train.csv`

`y_test.csv`

**Important:**

The same train/test split must be used for a fair comparison between the original-precision and rounded versions.

---

## Step 10 – Everyone

### Model Training

Each group member trains **2 models**.

### Model 1 – Original Precision

Use the final original-precision training and testing datasets.

### Model 2 – Rounded Precision

Use the final rounded training and testing datasets.

**Important:**

All members must:

- Use the final preprocessing pipeline.
- Use the agreed feature set.
- Use the agreed encoding.
- Use the agreed scaling.
- Use the agreed SMOTE procedure.
- Use the same train/test split.
- Not independently modify preprocessing.
- Document model parameters.
- Record evaluation metrics.
- Save model results for comparison.

---

# Overall Project Pipeline

Raw Dataset
↓
Data Cleaning + Initial EDA
↓
Clean Dataset
↓
Numerical EDA + Outlier Analysis
↓
Categorical EDA + Target Analysis
↓
Relationships + Correlation + Feature Selection
↓
Encoding
↓
Train/Test Split
↓
Scaling
↓
SMOTE on Training Data Only
↓
Final Preprocessing Pipeline
↓
Two Dataset Versions
│
├── Original Numerical Precision
│
└── Rounded Numerical Precision
↓
Model Training
↓
Model Evaluation
↓
Original vs Rounded Model Comparison