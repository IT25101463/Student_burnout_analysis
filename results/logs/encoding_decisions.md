# Categorical and Target Encoding Decisions

**Step:** Step 5 – Categorical & Target Encoding  
**Prepared by:** Anfas - IT25101463  
**Notebook:** `notebooks/IT25101463_Encoding.ipynb`  
**Input Datasets:**
- `results/outputs/student_burnout_outlier_treated_original.csv` (Original Precision)
- `results/outputs/student_burnout_outlier_treated_rounded.csv` (Rounded Precision)
- `results/outputs/feature_decisions.csv` (Agreed 15 Predictor Features)

---

## 1. Overview and Scope

Following the upstream feature selection decisions (Step 4 by Aakil), 15 predictor variables were retained for model training. The purpose of Step 5 is to:
1. Identify all categorical predictor variables and target variables requiring numerical conversion.
2. Select statistically sound and machine learning-compatible encoding methods.
3. Apply identical transformations to both the **Original-Precision** and **Rounded-Precision** datasets to ensure fair downstream comparison.
4. Prevent data leakage by structuring the transformations within a reusable, scikit-learn compatible transformer (`BurnoutEncoder`).
5. Document all decisions and export the encoded datasets for Step 6 (Scaling by Nivetha) and Step 8 (Group Pipeline by Dharshan).

---

## 2. Upstream Context Summary (Steps 1 – 4)

- **Step 1 (Data Cleaning - Dharshan):** Validated raw dataset (2,000 rows, 23 columns). Verified 0 missing values, 0 duplicate rows, and documented severe class imbalance (Low: 76.45%, Medium: 22.35%, High: 1.20%).
- **Step 2 (Outlier Treatment - Rithika):** Applied 1.5× IQR outlier detection across numerical variables. Confirmed all flagged values were within physically valid bounds representing genuine survey responses. Retained all rows and values across both original and rounded versions.
- **Step 3 (Categorical EDA - Nivetha):** Visualized distributions of `gender`, `academic_year`, `stress_group`, `support_group`, and `risk_level`. Identified strong relationships between stress/support groups and risk level.
- **Step 4 (Feature Selection - Aakil):** Discovered target leakage (`risk_level` deterministic from `burnout_score`), exact multicollinearity (`mental_health_index` composite of stress, anxiety, depression), high collinearity (`screen_time` vs `internet_usage`), and redundant grouped variables (`age_group`, `stress_group`, `support_group`). Finalized 15 retained predictors.

---

## 3. Categorical Variable Evaluation & Encoding Decisions

### 3.1 Predictor Variables

| Variable | Type | Categories / Unique Values | Selected Encoding Method | Output Columns | Rationale |
|---|---|---|---|---|---|
| `gender` | Nominal Categorical | Male (968), Female (960), Other (72) | **One-Hot Encoding** (`handle_unknown='ignore'`) | `gender_Female`, `gender_Male`, `gender_Other` | Nominal feature with no intrinsic ranking. One-hot encoding creates binary indicators, avoiding the false assumption of numeric distance between categories. |
| `academic_year` | Ordinal Integer | 1 (505), 2 (506), 3 (480), 4 (509) | **Inherent Ordinal Integer** | `academic_year` | Represents undergraduate year (1st to 4th year). Inherently numerical and naturally ordered (1 < 2 < 3 < 4). Retained without modification. |
| *Remaining 13 Predictors* | Continuous / Discrete Numerical | Continuous ranges (e.g. `stress_level`, `sleep_hours`, etc.) | **No Encoding** | Original column names | Continuous numerical variables requiring numerical scaling (Step 6) rather than categorical encoding. |

### 3.2 Target Variables

| Target Variable | Problem Type | Original Values | Encoding Method | Encoded Output | Rationale |
|---|---|---|---|---|---|
| `risk_level` | Multi-class Classification | 'Low' (1529), 'Medium' (447), 'High' (24) | **Ordinal / Integer Mapping** | 0: Low, 1: Medium, 2: High | Risk levels possess natural severity ordering (Low < Medium < High). Integer mapping preserves ordinal semantics and is required by standard ML classification algorithms and evaluation metrics. |
| `burnout_score` | Regression | Continuous float (1.000 to 8.650) | **No Encoding (Continuous)** | `burnout_score` | Continuous target variable for regression modeling. Retained in original numerical precision. |

---

## 4. Reusable Transformer Architecture (`BurnoutEncoder`)

To guarantee **zero data leakage**, the encoding logic is packaged inside a custom transformer class `BurnoutEncoder(BaseEstimator, TransformerMixin)`:
- **`fit(X, y=None)`**: Learns categorical categories exclusively from the training dataset.
- **`transform(X)`**: Applies learned One-Hot Encoding transformations to any input DataFrame (training, validation, or test set) and aligns output columns.
- **Unseen Categories Handling**: Sets `handle_unknown='ignore'`, ensuring that unexpected categories in test/production data result in all-zero indicator vectors rather than throwing execution errors.
- **Target Utilities**: Provides explicit `.encode_target()` and `.decode_target()` methods for seamless bi-directional target mapping.

---

## 5. Fair Comparison: Original vs Rounded Datasets

Both dataset versions were transformed using the exact same `BurnoutEncoder` pipeline:
- **Feature Shape:** Both $X_{original}$ and $X_{rounded}$ result in identical matrix dimensions $(2,000 	ext{ rows} 	imes 17 	ext{ features})$.
- **Column Schema:** Feature names, ordering, and data types match identically.
- **Precision Preservation:** Original floating-point precision is preserved in `student_burnout_encoded_original.csv`, while rounded step-precision is preserved in `student_burnout_encoded_rounded.csv`.
- **Target Distribution:** Target classes match perfectly ($0: 1529, 1: 447, 2: 24$).

---

## 6. Generated Outputs

1. **Notebook:** `notebooks/IT25101463_Encoding.ipynb`
2. **Decision Log:** `results/logs/encoding_decisions.md`
3. **Decisions CSV:** `results/outputs/encoding_decisions.csv`
4. **Encoded Datasets:**
   - `results/outputs/student_burnout_encoded_original.csv`
   - `results/outputs/student_burnout_encoded_rounded.csv`
5. **Visualizations:**
   - `results/eda_visualizations/encoding_distributions.png`
   - `results/eda_visualizations/encoded_feature_correlation_matrix.png`

---

## 7. Handoff to Step 6 (Scaling - Nivetha)

The 17 resulting predictor columns consist of:

- **14 numerical features to scale:** `['age', 'academic_year', 'study_hours_per_day', 'exam_pressure', 'academic_performance', 'stress_level', 'anxiety_score', 'depression_score', 'sleep_hours', 'physical_activity', 'social_support', 'screen_time', 'financial_stress', 'family_expectation']`
- **3 binary indicator features not scaled:** `['gender_Female', 'gender_Male', 'gender_Other']`

The selected scaling method is `StandardScaler`. It is fitted only on the training data after the train/test split and then applied to the corresponding test data. The same preprocessing structure is applied to both the original-precision and rounded-precision branches.