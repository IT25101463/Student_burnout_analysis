# Project Workflow

## Step 1 – Jeniviya
Data cleaning

Input:
01_data/raw/student_burnout_sample_2000.csv

Output:
01_data/processed/student_burnout_clean.csv

---

## Step 2 – Rithika
Numerical EDA and outlier analysis

Input:
01_data/processed/student_burnout_clean.csv

Output:
02_notebooks/02_numerical_EDA/
03_visualizations/numerical/

---

## Step 3 – Nivetha
Categorical EDA and target analysis

Input:
01_data/processed/student_burnout_clean.csv

Output:
02_notebooks/03_categorical_EDA/
03_visualizations/categorical/

---

## Step 4 – Aakil
Relationships, correlation and feature selection

Input:
student_burnout_clean.csv
Rithika's findings
Nivetha's findings

Output:
04_decisions/feature_decisions.csv

---

## Step 5 – Anfas
Encoding

Input:
student_burnout_clean.csv
feature_decisions.csv

Output:
04_decisions/encoding_decisions.csv
Encoding pipeline

---

## Step 6 – Dharshan
Final preprocessing

Input:
student_burnout_clean.csv
feature_decisions.csv
encoding_decisions.csv
Encoding pipeline

Output:
student_burnout_rounded_2dp.csv
X_train_original.csv
X_test_original.csv
X_train_rounded.csv
X_test_rounded.csv
y_train.csv
y_test.csv

---

## Step 7 – Everyone
Train 2 models each.

Use the final datasets prepared by Dharshan.

Do not independently change preprocessing.
