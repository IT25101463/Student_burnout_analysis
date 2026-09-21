# Student Burnout Analysis — IT2011 Artificial Intelligence and Machine Learning

## Group Project

This repository contains the complete implementation of our IT2011 Artificial Intelligence and Machine Learning group project based on the assigned Student Burnout dataset.

The project covers:

- Data cleaning
- Exploratory Data Analysis (EDA)
- Feature selection
- Encoding
- Outlier treatment
- Scaling
- Class balancing using SMOTE
- Regression
- Classification
- Hyperparameter tuning
- Model evaluation
- Model comparison
- Ethical considerations and bias mitigation

---

# 1. IMPORTANT — READ THIS FIRST

Before modifying or creating any notebook, every group member MUST read this section.

The most important rule in this project is:

> **NEVER use the test set to make decisions about preprocessing, hyperparameters, feature selection, or model selection.**

The test set is treated as completely unseen data.

The correct workflow is:

```text
Raw Dataset
     |
     v
Cleaning
     |
     v
Feature Selection
     |
     v
Encoding
     |
     v
Train/Test Split
     |
     +----------------------+
     |                      |
     v                      v
Training Data           Test Data
     |                      |
     v                      |
Scaling                    |
     |                      |
     v                      |
SMOTE (classification)    |
     |                      |
     v                      |
Hyperparameter Tuning      |
     |                      |
     v                      |
Cross-Validation           |
     |                      |
     v                      |
Best Model                 |
     |                      |
     +----------+-----------+
                |
                v
        Final Test Evaluation
```

## NEVER do this

```text
Train model
      |
      v
Check test score
      |
      v
Change hyperparameters
      |
      v
Check test score again
      |
      v
Choose the best test score
```

This is **data leakage** because the test set is influencing model development.

---

# 2. PROJECT OBJECTIVE

The project investigates student burnout using machine learning.

We investigate two related machine learning tasks:

## Task 1 — Regression

Predict:

```text
burnout_score
```

This is a continuous numerical target.

Regression models predict the numerical burnout score.

---

## Task 2 — Classification

Predict:

```text
risk_level
```

The classes are:

```text
Low
Medium
High
```

Classification models predict the burnout-risk category.

---

# 3. DATASET

The assigned dataset contains:

```text
2,000 observations
23 variables
```

The target distribution for `risk_level` is highly imbalanced:

```text
Low       1529
Medium     447
High        24
```

This imbalance is important when evaluating classification models.

Therefore, accuracy alone should not be used as the only classification metric.

---

# 4. FINAL REPOSITORY STRUCTURE

The final repository should follow this structure:

```text
Student_burnout_analysis/
│
├── README.md
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── student_burnout_sample_2000.csv
│   │
│   └── external/
│       └── .gitkeep
│
├── notebooks/
│   │
│   ├── IT25100604_Data_Cleaning.ipynb
│   ├── IT25100689_Class_Balancing.ipynb
│   ├── IT25100885_Outlier_Removal.ipynb
│   ├── IT25101235_Feature_Engineering.ipynb
│   ├── IT25101414_Scaling.ipynb
│   ├── IT25101463_Encoding.ipynb
│   │
│   ├── group_pipeline.ipynb
│   │
│   └── model_training/
│       │
│       ├── regression/
│       │   ├── IT25100604_RandomForest_Regressor.ipynb
│       │   ├── IT25100689_SVR.ipynb
│       │   ├── IT25100885_ExtraTrees_Regressor.ipynb
│       │   ├── IT25101235_GradientBoosting_Regressor.ipynb
│       │   ├── IT25101414_XGBoost_Regressor.ipynb
│       │   └── IT25101463_LightGBM_Regressor.ipynb
│       │
│       ├── classification/
│       │   ├── IT25100604_XGBoost_Classifier.ipynb
│       │   ├── IT25100689_KNN_Classifier.ipynb
│       │   ├── IT25100885_LightGBM_Classifier.ipynb
│       │   ├── IT25101235_RandomForest_Classifier.ipynb
│       │   ├── IT25101414_SVM_Classifier.ipynb
│       │   └── IT25101463_ExtraTrees_Classifier.ipynb
│       │
│       ├── baselines/
│       │   ├── Linear_Regression_Baseline.ipynb
│       │   └── Logistic_Regression_Baseline.ipynb
│       │
│       └── optional/
│           ├── ANN_Regression.ipynb
│           └── ANN_Classification.ipynb
│
├── results/
│   │
│   ├── eda_visualizations/
│   │
│   ├── logs/
│   │
│   ├── outputs/
│   │
│   ├── model_results/
│   │
│   └── model_visualizations/
│       ├── regression/
│       └── classification/
│
├── docs/
│   ├── MODEL_TRAINING_README.md
│   ├── data_cleaning_decisions.md
│   ├── categorical_eda_target_analysis.md
│   ├── outlier_treatment_decisions.md
│   ├── feature_selection_findings.md
│   ├── encoding_decisions.md
│   └── smote_decisions.md
│
└── report/
    └── GROUP_ID.pdf
```

---

# 5. WHO DOES WHAT?

## Preprocessing responsibilities

| IT Number | Responsibility |
|---|---|
| IT25100604 | Data Cleaning |
| IT25100689 | Class Balancing / SMOTE |
| IT25100885 | Outlier Removal |
| IT25101235 | Feature Engineering / Feature Selection |
| IT25101414 | Scaling |
| IT25101463 | Encoding |

---

# 6. MODEL RESPONSIBILITIES

Each member has one regression model and one classification model.

| IT Number | Regression | Classification |
|---|---|---|
| IT25100604 | Random Forest Regressor | XGBoost Classifier |
| IT25100689 | SVR | KNN Classifier |
| IT25100885 | Extra Trees Regressor | LightGBM Classifier |
| IT25101235 | Gradient Boosting Regressor | Random Forest Classifier |
| IT25101414 | XGBoost Regressor | SVM Classifier |
| IT25101463 | LightGBM Regressor | Extra Trees Classifier |

---

# 7. BASELINE MODELS

The following models are separate baselines:

### Regression

```text
Linear Regression
```

### Classification

```text
Logistic Regression
```

Baselines are used as simple reference models.

They are NOT replacements for the six main regression and six main classification models.

---

# 8. OPTIONAL MODELS

If time permits, additional experiments may be performed:

```text
ANN / MLP Regressor
ANN / MLP Classifier
```

These are optional and should not interfere with the main implementation.

PCA is also optional and is not part of the required main pipeline.

---

# 9. FEATURE SELECTION

For the classification task, the following predictors are retained:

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

After one-hot encoding of `gender`, the predictor matrix contains 17 predictor columns.

---

# 10. IMPORTANT — TARGET LEAKAGE

## Classification target

The classification target is:

```text
risk_level
```

Do NOT use `burnout_score` as an input feature for classification.

Why?

Because `burnout_score` is directly related to the burnout outcome being classified.

Using it as a predictor would give the model information about the outcome it is supposed to predict.

Therefore:

```text
Classification

X = predictors
y = risk_level
```

and:

```text
burnout_score
```

must NOT be included in `X`.

---

## Other excluded variables

The following variables were excluded from the final classification feature set:

```text
burnout_score
mental_health_index
internet_usage
dropout_risk
age_group
stress_group
support_group
```

These were excluded because of target leakage, redundancy, proxy/outcome information, or duplicated information from existing numerical variables.

---

# 11. REGRESSION TARGET

For regression:

```text
y = burnout_score
```

Therefore:

```text
burnout_score
```

is the target and must NOT be present in the regression feature matrix `X`.

The regression dataset should follow:

```text
X = predictor variables
y = burnout_score
```

---

# 12. TRAIN/TEST SPLIT

The final evaluation uses an 80/20 train/test split.

Conceptually:

```text
2000 observations
       |
       v
+-------------------+
|                   |
|   80% TRAIN       | ---> model development
|                   |
+-------------------+
|                   |
|   20% TEST        | ---> final evaluation ONLY
|                   |
+-------------------+
```

The test set must remain untouched during:

- Feature selection
- Hyperparameter tuning
- Model selection
- SMOTE
- Cross-validation decisions
- Threshold selection
- Choosing between preprocessing alternatives

---

# 13. CLASSIFICATION PIPELINE

Use this workflow for classification:

```text
Raw Dataset
      |
      v
Cleaning
      |
      v
Feature Selection
      |
      v
Encoding
      |
      v
Train/Test Split
      |
      +----------------------------+
      |                            |
      v                            v
Training Set                   Test Set
      |                            |
      v                            |
Scaling                           |
      |                            |
      v                            |
SMOTE                              |
      |                            |
      v                            |
Hyperparameter Tuning              |
      |                            |
      v                            |
Cross-Validation                  |
      |                            |
      v                            |
Best Model                         |
      |                            |
      +-------------+--------------+
                    |
                    v
             Test Evaluation
```

---

# 14. SMOTE — VERY IMPORTANT

The classification dataset is highly imbalanced.

Therefore, SMOTE is applied to the training data.

Example:

Before SMOTE:

```text
Low       1223
Medium     358
High        19
```

After SMOTE:

```text
Low       1223
Medium    1223
High      1223
```

The test set is NEVER SMOTEd.

### WRONG

```text
Full dataset
     |
     v
SMOTE
     |
     v
Train/Test split
```

Do NOT do this.

### CORRECT

```text
Full dataset
     |
     v
Train/Test split
     |
     +----------------+
     |                |
     v                v
   Train             Test
     |
     v
   SMOTE
```

---

# 15. SCALING — VERY IMPORTANT

Scaling must also be performed without allowing information from the test set to influence the scaler.

Correct:

```python
scaler.fit(X_train[numeric_columns])

X_train_scaled = scaler.transform(
    X_train[numeric_columns]
)

X_test_scaled = scaler.transform(
    X_test[numeric_columns]
)
```

The important point is:

```text
fit()       → TRAIN ONLY
transform() → TRAIN + TEST
```

Never do:

```python
scaler.fit(X)
```

on the entire dataset before the train/test split for the final modelling pipeline.

That allows information from the test distribution to influence preprocessing.

---

# 16. FULL-DATA SCALING FILES

The project contains:

```text
student_burnout_full_data_scaled_original.csv
student_burnout_full_data_scaled_rounded.csv
```

These are exploratory/reference outputs.

They are NOT the final leakage-safe modelling inputs.

For final modelling, use:

```text
X_train_scaled_original.csv
X_test_scaled_original.csv
```

or:

```text
X_train_scaled_rounded.csv
X_test_scaled_rounded.csv
```

depending on the experiment.

---

# 17. CLASSIFICATION FILES

For classification, use:

## Original precision

Training:

```text
X_train_smote_original.csv
y_train_smote_original.csv
```

Testing:

```text
X_test_scaled_original.csv
y_test_original.csv
```

## Rounded version

Training:

```text
X_train_smote_rounded.csv
y_train_smote_rounded.csv
```

Testing:

```text
X_test_scaled_rounded.csv
y_test_rounded.csv
```

---

# 18. REGRESSION FILES

For regression, use the scaled train/test features:

```text
X_train_scaled_original.csv
X_test_scaled_original.csv
```

and the corresponding burnout-score targets:

```text
y_train_burnout_original.csv
y_test_burnout_original.csv
```

For the rounded experiment:

```text
X_train_scaled_rounded.csv
X_test_scaled_rounded.csv
```

with:

```text
y_train_burnout_rounded.csv
y_test_burnout_rounded.csv
```

The regression target is:

```text
burnout_score
```

---

# 19. DO NOT MIX CLASSIFICATION AND REGRESSION TARGETS

This is extremely important.

### Classification

```text
X → student characteristics
y → risk_level
```

### Regression

```text
X → student characteristics
y → burnout_score
```

Do not use:

```text
y_train_original.csv
```

as the regression target.

That file contains the classification target.

---

# 20. MODEL TRAINING REQUIREMENTS

Every student should evaluate multiple configurations of their assigned model.

The purpose is not simply to train one default model.

Each member should demonstrate:

1. Initial/default model
2. Different hyperparameter configurations
3. Validation/CV performance
4. Selection of the best configuration
5. Final test evaluation

Example:

```text
Model
 |
 +-- Configuration 1
 |
 +-- Configuration 2
 |
 +-- Configuration 3
 |
 +-- Configuration 4
 |
 v
Cross-validation
 |
 v
Best configuration
 |
 v
Final test evaluation
```

---

# 21. HYPERPARAMETER TUNING

Possible approaches include:

```text
GridSearchCV
RandomizedSearchCV
Manual tuning
```

The chosen method must be clearly documented.

For example:

```python
GridSearchCV(
    estimator=model,
    param_grid=param_grid,
    cv=5,
    scoring=...
)
```

The exact parameter ranges depend on the assigned model.

---

# 22. CROSS-VALIDATION

Cross-validation should be performed using the training data.

The test set must NOT be included in cross-validation.

Conceptually:

```text
TRAINING DATA
     |
     v
+----+----+----+----+----+
| F1 | F2 | F3 | F4 | F5 |
+----+----+----+----+----+
        5-Fold CV
             |
             v
      Average CV score
```

Then:

```text
Best hyperparameters
        |
        v
Train final model
        |
        v
Evaluate ONCE on test set
```

---

# 23. REGRESSION METRICS

Every regression model should report:

### MAE

Mean Absolute Error.

Lower is better.

### MSE

Mean Squared Error.

Lower is better.

### RMSE

Root Mean Squared Error.

Lower is better.

### R²

Coefficient of determination.

Higher is better.

---

# 24. CLASSIFICATION METRICS

Every classification model should report:

```text
Accuracy
Precision
Recall
F1-score
Macro Precision
Macro Recall
Macro F1
Weighted F1
```

A confusion matrix should also be generated.

Because the dataset is highly imbalanced, pay particular attention to:

```text
Macro F1
Recall
Precision
Confusion Matrix
```

Do not rely only on accuracy.

---

# 25. MODEL VISUALIZATIONS

## Regression

Useful visualizations include:

```text
Actual vs Predicted
Residual Plot
Model Metric Comparison
```

## Classification

Useful visualizations include:

```text
Confusion Matrix
Metric Comparison
Class-wise Performance
```

Save final visualizations under:

```text
results/model_visualizations/
```

---

# 26. FINAL MODEL RESULTS

After all six members finish their models, create:

```text
results/model_results/
```

At minimum:

```text
regression_results.csv
classification_results.csv
```

Recommended additional files:

```text
regression_tuning_results.csv
classification_tuning_results.csv
```

---

# 27. REGRESSION COMPARISON TABLE

The final regression comparison should contain something similar to:

| Model | MAE | MSE | RMSE | R² |
|---|---:|---:|---:|---:|
| Random Forest | | | | |
| Extra Trees | | | | |
| Gradient Boosting | | | | |
| XGBoost | | | | |
| LightGBM | | | | |
| SVR | | | | |
| Linear Regression Baseline | | | | |

Use the actual recorded results.

---

# 28. CLASSIFICATION COMPARISON TABLE

Use:

| Model | Accuracy | Precision | Recall | F1 | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | | | | | | |
| Extra Trees | | | | | | |
| SVM | | | | | | |
| KNN | | | | | | |
| XGBoost | | | | | | |
| LightGBM | | | | | | |
| Logistic Regression Baseline | | | | | | |

---

# 29. IMPORTANT — DO NOT RANK MODELS WITHOUT CONTEXT

Model performance should be discussed using the appropriate metrics and validation results.

For classification, because of the severe class imbalance, accuracy should not be interpreted in isolation.

For regression, compare the relevant error metrics and R² together.

The final report should explain:

- What the metrics show
- How preprocessing affected performance
- How tuning affected performance
- Limitations of the experiments
- Possible improvements

---

# 30. ORIGINAL VS ROUNDED DATA

Two versions of the data are available:

```text
Original precision
Rounded precision
```

The purpose is to investigate whether numerical rounding affects model performance.

The same train/test split must be maintained between the two versions.

Compare:

```text
Original training → Original test
```

against:

```text
Rounded training → Rounded test
```

Do NOT compare models using different test observations.

---

# 31. OUTLIERS

Outlier treatment was performed as a separate preprocessing stage.

The output files include:

```text
student_burnout_outlier_treated_original.csv
student_burnout_outlier_treated_rounded.csv
```

Do not independently repeat or change the outlier treatment inside each model notebook unless the experiment is explicitly documented.

The group preprocessing decisions should remain consistent.

---

# 32. FEATURE SELECTION

The final classification features were selected to avoid:

- Target leakage
- Redundant variables
- Outcome/proxy variables
- Duplicated representations of existing information

Do not add excluded variables back into the model simply because they improve the score.

A higher score caused by leakage is not a valid result.

---

# 33. DO NOT MODIFY THE TEST SET

The test set must never be:

- SMOTEd
- Oversampled
- Undersampled
- Used for feature selection
- Used for hyperparameter tuning
- Used for model selection
- Used to fit the scaler
- Used to choose thresholds
- Used to repeatedly compare models during development

The test set exists to answer:

> "How does the final model perform on unseen data?"

---

# 34. COMMON DATA LEAKAGE EXAMPLES

## Leakage Example 1 — Scaling before split

WRONG:

```python
scaler.fit_transform(X)
train_test_split(...)
```

CORRECT:

```python
X_train, X_test = train_test_split(X)

scaler.fit(X_train)

X_train_scaled = scaler.transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

---

## Leakage Example 2 — SMOTE before split

WRONG:

```text
Dataset
   ↓
SMOTE
   ↓
Train/Test split
```

CORRECT:

```text
Dataset
   ↓
Train/Test split
   ↓
SMOTE training data only
```

---

## Leakage Example 3 — Using test results to tune

WRONG:

```text
Model 1 → Test score
Model 2 → Test score
Model 3 → Test score
Choose highest test score
```

CORRECT:

```text
Model 1 → CV score
Model 2 → CV score
Model 3 → CV score
Choose best CV model
             ↓
        Final test score
```

---

## Leakage Example 4 — Target included in X

WRONG:

```python
X = df.drop("risk_level")
```

if `burnout_score` is still inside `X`.

For classification, explicitly remove all excluded variables.

Always check:

```python
print(X.columns)
```

before training.

---

# 35. QUICK LEAKAGE CHECK BEFORE TRAINING

Every member should run something similar to:

```python
print("X shape:", X.shape)
print("X columns:")
print(X.columns.tolist())

print("\nTarget:")
print(y.name)
```

For classification, confirm:

```text
risk_level is y
burnout_score is NOT in X
```

For regression, confirm:

```text
burnout_score is y
burnout_score is NOT in X
```

---

# 36. MODEL NOTEBOOK TEMPLATE

Every model notebook should follow approximately this structure:

```text
1. Introduction
2. Objective
3. Import Libraries
4. Load Data
5. Define X and y
6. Verify Dataset
7. Explain Preprocessing
8. Train/Validation Strategy
9. Baseline/Initial Model
10. Hyperparameter Configurations
11. Cross-Validation
12. Hyperparameter Tuning
13. Best Model
14. Final Test Evaluation
15. Metrics
16. Visualizations
17. Interpretation
18. Limitations
19. Conclusion
```

---

# 37. EACH MEMBER MUST KNOW THEIR MODEL

Before the final viva, every student should be able to explain:

### Model theory

- What is the model?
- How does it work?
- Why is it suitable for this problem?
- What are its strengths?
- What are its limitations?

### Implementation

- Which Python library was used?
- Which function/class was used?
- What hyperparameters were tuned?
- Why were those hyperparameters chosen?
- How many configurations were tested?

### Evaluation

- Which metric was used?
- Why is that metric appropriate?
- What validation method was used?
- What was the best configuration?
- What was the final test performance?

### Data

- What is X?
- What is y?
- Which features were excluded?
- Why was `burnout_score` excluded from classification?
- Why was SMOTE used?
- Why was SMOTE applied only to training data?
- How was scaling performed without leakage?

---

# 38. FINAL REPORT

The final group report must contain:

```text
1. Introduction and Problem Statement

2. Dataset Description

3. Preprocessing & EDA

4. Model Design and Implementation

5. Evaluation and Comparison

6. Ethical Considerations and Bias Mitigation

7. AI Tool Usage Declaration and Transparency

8. Reflections and Lessons Learned

9. References
```

Maximum:

```text
15 pages
```

The report should be saved under:

```text
report/
```

with the filename:

```text
GROUP_ID.pdf
```

---

# 39. ETHICAL CONSIDERATIONS

The dataset concerns student burnout and includes variables related to:

- Academic performance
- Stress
- Anxiety
- Depression
- Sleep
- Financial stress
- Family expectations
- Social support

The report should discuss:

- Privacy
- Responsible use of student data
- Potential bias
- Class imbalance
- Limitations of predicting burnout
- Risks of treating predictions as definitive assessments
- Appropriate use of model outputs

The model should be described as a machine-learning analysis rather than a substitute for professional assessment.

---

# 40. AI TOOL USAGE

Any AI tools used during the project should be transparently declared according to the assignment requirements.

Examples of legitimate uses may include:

- Explaining programming concepts
- Debugging code
- Helping understand algorithms
- Improving documentation
- Generating initial code suggestions

The team remains responsible for:

- Verifying generated code
- Understanding the implementation
- Checking results
- Explaining the work during the viva

Do not claim that AI-generated code was independently developed if it was not.

---

# 41. GIT/GITHUB RULES

Before pushing changes:

```bash
git status
```

Check what changed.

Then:

```bash
git add .
git commit -m "Descriptive message"
git push
```

Use descriptive commit messages such as:

```text
Add Random Forest regression model
Add XGBoost classification tuning
Update model evaluation results
Fix scaling pipeline
Add confusion matrix visualizations
Update final README
```

Avoid:

```text
update
changes
final
final2
finalfinal
```

---

# 42. DO NOT COMMIT

Do not commit:

```text
.DS_Store
.ipynb_checkpoints/
__pycache__/
*.pyc
```

These are covered by `.gitignore`.

---

# 43. FINAL CHECKLIST BEFORE SUBMISSION

## Repository

- [ ] README.md exists
- [ ] `.gitignore` exists
- [ ] `data/raw/` contains the assigned dataset
- [ ] `data/external/` exists
- [ ] Six preprocessing notebooks exist
- [ ] `group_pipeline.ipynb` exists
- [ ] Six regression model notebooks exist
- [ ] Six classification model notebooks exist
- [ ] Baseline notebooks exist
- [ ] Model results are saved
- [ ] EDA visualizations are saved
- [ ] Model visualizations are saved
- [ ] Documentation files are updated
- [ ] Final report PDF exists

---

## Data leakage

- [ ] Train/test split happens before final scaling
- [ ] Scaler is fitted on training data only
- [ ] Test data is only transformed
- [ ] SMOTE is applied only to training data
- [ ] Test data is never SMOTEd
- [ ] Hyperparameter tuning uses training/CV only
- [ ] Test data is not used for feature selection
- [ ] Test data is not used to choose the best model
- [ ] Classification does not use `burnout_score`
- [ ] Regression does not use `burnout_score` as a predictor
- [ ] Same train/test observations are used for original vs rounded experiments

---

## Model training

- [ ] Every member has implemented their assigned models
- [ ] Multiple hyperparameter configurations were tested
- [ ] Cross-validation was performed
- [ ] Best configuration was selected using training/CV results
- [ ] Final test evaluation was performed
- [ ] Metrics were recorded
- [ ] Results are reproducible

---

## Classification

- [ ] SMOTE only on training data
- [ ] Accuracy reported
- [ ] Precision reported
- [ ] Recall reported
- [ ] F1 reported
- [ ] Macro F1 reported
- [ ] Weighted F1 reported
- [ ] Confusion matrix generated
- [ ] Class imbalance discussed

---

## Regression

- [ ] MAE reported
- [ ] MSE reported
- [ ] RMSE reported
- [ ] R² reported
- [ ] Actual vs predicted plot generated
- [ ] Residual analysis considered

---

## Final report

- [ ] ≤15 pages
- [ ] Introduction
- [ ] Dataset Description
- [ ] Preprocessing & EDA
- [ ] Model Design and Implementation
- [ ] Evaluation and Comparison
- [ ] Ethical Considerations and Bias Mitigation
- [ ] AI Tool Usage Declaration
- [ ] Reflections and Lessons Learned
- [ ] References

---

# 44. THE GOLDEN RULE

If you remember only one thing from this README:

> **The test set is sacred.**

Use training data to:

```text
learn
tune
cross-validate
select features
select hyperparameters
select the final model
```

Use the test data only at the end to:

```text
evaluate the final selected model
```

The test set should answer only one question:

> "After everything has been decided using the training data, how well does our final model perform on data it has never seen?"

If a decision was made because of the test set, stop and check for data leakage.

---

# 45. FINAL PIPELINE SUMMARY

```text
                    RAW DATA
                       |
                       v
                DATA CLEANING
                       |
                       v
                      EDA
                       |
                       v
               FEATURE SELECTION
                       |
                       v
                   ENCODING
                       |
                       v
                TRAIN / TEST SPLIT
                       |
              +--------+--------+
              |                 |
              v                 v
          TRAIN DATA         TEST DATA
              |                 |
              v                 |
           SCALING              |
              |                 |
       +------+-------+         |
       |              |         |
       v              v         |
 REGRESSION      CLASSIFICATION |
       |              |         |
       |            SMOTE        |
       |              |         |
       v              v         |
  6 MODELS        6 MODELS      |
       |              |         |
       v              v         |
 CROSS-VALIDATION + TUNING      |
       |              |         |
       v              v         |
 BEST MODEL      BEST MODEL     |
       |              |         |
       +-------+------+         |
               |                |
               v                |
        FINAL TEST EVALUATION <-+
               |
               v
       MODEL COMPARISON
               |
               v
          FINAL REPORT
```

---

# END OF README
