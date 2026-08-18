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
- Do NOT remove statistical outliers.
- Do NOT encode categorical variables.
- Do NOT scale numerical variables.
- Do NOT apply SMOTE or any other class-balancing technique.
- Do NOT perform feature selection.
- Do NOT round numerical values.

**Outputs:**
- `notebooks/IT25100689_Data_Cleaning.ipynb`
- `results/eda_visualizations/`
- `results/outputs/student_burnout_clean.csv`
- Updated `data_cleaning_decisions.md`

---

## Step 2 – Rithika

### Numerical EDA and Outlier Analysis

**Input:**
`results/outputs/student_burnout_clean.csv`

**Tasks:**
- Perform detailed numerical EDA.
- Analyze numerical feature distributions.
- Investigate potential statistical outliers.
- Use appropriate statistical methods such as IQR where applicable.
- Document which variables contain potential outliers.
- Determine and document the recommended outlier treatment.
- Do not perform encoding, scaling, feature selection, or SMOTE.

**Outputs:**
- `notebooks/IT25100885_Outlier_Removal.ipynb`
- Numerical EDA visualizations in:
  `results/eda_visualizations/`
- Outlier analysis/findings for the feature-selection/preprocessing stages.

---

## Step 3 – Nivetha

### Categorical EDA and Target Analysis

**Input:**
`results/outputs/student_burnout_clean.csv`

**Tasks:**
- Analyze categorical variables.
- Analyze the target variable `risk_level`.
- Visualize categorical distributions.
- Analyze target class distribution.
- Document the class imbalance.
- Investigate relationships between important categorical variables and the target.
- Do not encode the variables at this stage.
- Do not apply SMOTE.

**Outputs:**
- `notebooks/IT25101414_Scaling.ipynb`
- Categorical/target EDA visualizations in:
  `results/eda_visualizations/`
- Findings for the feature-selection and class-balancing stages.

---

## Step 4 – Aakil

### Relationships, Correlation and Feature Selection

**Input:**
- `results/outputs/student_burnout_clean.csv`
- Rithika's numerical EDA/outlier findings
- Nivetha's categorical EDA/target findings

**Tasks:**
- Investigate relationships between features.
- Analyze correlations between numerical variables.
- Investigate relationships between categorical variables and the target.
- Investigate possible redundancy between variables.
- Specifically investigate:
  - `age_group`
  - `stress_group`
  - `support_group`
- Decide which features should be retained or removed.
- Document the reasoning behind feature-selection decisions.
- Do not perform final encoding, scaling, or SMOTE.

**Outputs:**
- `notebooks/IT25101235_Feature_Engineering.ipynb`
- `04_decisions/feature_decisions.csv`
- Feature-selection findings/documentation.

---

## Step 5 – Anfas

### Encoding

**Input:**
- `results/outputs/student_burnout_clean.csv`
- `04_decisions/feature_decisions.csv`
- Aakil's feature-selection findings

**Tasks:**
- Apply the agreed feature-selection decisions.
- Identify categorical variables requiring encoding.
- Select appropriate encoding methods.
- Encode the categorical predictor variables.
- Handle the target variable `risk_level` according to the agreed modelling strategy.
- Document the encoding decisions.
- Ensure the encoding process does not introduce data leakage.
- Prepare a reusable encoding pipeline for the final preprocessing stage.

**Outputs:**
- `notebooks/IT25101463_Encoding.ipynb`
- `04_decisions/encoding_decisions.csv`
- Encoding pipeline.

---

## Step 6 – Nivetha

### Scaling

**Input:**
- Feature-selected dataset
- Encoded dataset / encoding pipeline from Anfas

**Tasks:**
- Identify numerical features that require scaling.
- Compare appropriate scaling approaches.
- Select the agreed scaling method.
- Ensure the scaler is fitted using training data only.
- Prepare a reusable scaling pipeline for the final preprocessing stage.
- Do not apply SMOTE at this stage.

**Outputs:**
- Scaling notebook/work.
- Scaling decision/documentation.
- Reusable scaling component for the final preprocessing pipeline.

---

## Step 7 – Jeniviya

### Class Balancing using SMOTE

**Input:**
- Final training data after feature selection, encoding and scaling.
- Target variable `risk_level`.
- Encoding and preprocessing pipeline from Anfas and Nivetha.

**Tasks:**
- Analyze the class imbalance in the training data.
- Apply SMOTE to the training data only.
- Do NOT apply SMOTE to the test set.
- Compare class distributions before and after SMOTE.
- Verify that the test set remains untouched.
- Document the SMOTE configuration and decisions.
- Prepare the balanced training dataset for model training.

**Outputs:**
- `notebooks/IT25100689_SMOTE_Class_Balancing.ipynb`
- SMOTE/class-distribution visualizations in:
  `results/eda_visualizations/`
- Balanced training data / SMOTE preprocessing component.

---

# Step 8 – Dharshan

### Final Preprocessing and Dataset Preparation

**Input:**
- Clean dataset
- `04_decisions/feature_decisions.csv`
- `04_decisions/encoding_decisions.csv`
- Encoding pipeline
- Scaling pipeline
- SMOTE preprocessing decisions

**Tasks:**
- Integrate all agreed preprocessing steps into the final preprocessing pipeline.
- Perform the train/test split correctly.
- Ensure preprocessing is fitted using training data only where applicable.
- Create the original-precision version of the dataset.
- Create the rounded numerical version of the dataset.
- Apply SMOTE only to the training data.
- Keep the test data untouched by SMOTE.
- Verify the final datasets.
- Ensure the same preprocessing logic is used for both the original and rounded experiments.

**Outputs:**
- `notebooks/group_pipeline.ipynb`
- `results/outputs/X_train_original.csv`
- `results/outputs/X_test_original.csv`
- `results/outputs/X_train_rounded.csv`
- `results/outputs/X_test_rounded.csv`
- `results/outputs/y_train.csv`
- `results/outputs/y_test.csv`
- Balanced training datasets / preprocessing pipeline as required.

---

# Step 9 – Everyone

## Model Training

Each group member trains **2 models**.

### Model 1 – Original Precision

Use the final dataset where numerical values retain their original precision.

### Model 2 – Rounded Precision

Use the final dataset where the agreed numerical variables have been rounded.

**Important:**
- Use the final preprocessing pipeline prepared by the group.
- Do not independently change preprocessing.
- Do not independently remove features.
- Do not independently encode variables.
- Do not independently scale variables.
- Do not independently apply SMOTE.
- Use the same train/test split strategy for fair comparison.
- Document the model, parameters, evaluation metrics and results.

---

# Final Project Pipeline

The overall workflow is:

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
Feature Relationships + Feature Selection
↓
Encoding
↓
Train/Test Split
↓
Scaling
↓
SMOTE on Training Data Only
↓
Two Preprocessing Versions
├── Original Numerical Precision
└── Rounded Numerical Precision
↓
Model Training
↓
Model Evaluation
↓
Comparison of Results