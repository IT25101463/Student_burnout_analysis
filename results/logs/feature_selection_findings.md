# Feature Relationships and Feature-Selection Findings

**Prepared by:** Aakil Ahamed - IT25101235  
**Notebook:** `notebooks/IT25101235_Feature_Engineering.ipynb`  
**Regression target:** `burnout_score`  
**Classification target:** `risk_level`

## Scope

This stage investigated relationships, correlation, redundant features, derived
features and possible target leakage. It prepared feature-selection decisions for
both regression and classification. No final encoding, scaling, SMOTE, train/test
split or model training was performed.

## Dataset Versions and Fairness

The original and rounded datasets both contain 2,000 rows and 23 columns. Their
column order, categorical values and target values are the same. The original
version preserves numerical precision, while the rounded version contains the
agreed precision changes.

For the final comparison, both versions must use the same selected features,
train/test rows, encoding, scaling, SMOTE configuration, model and parameters.
Only numerical precision should differ. `internet_usage` was rounded to the
nearest half-hour only in the rounded dataset. This is acceptable as a rounding
experiment if the rule is agreed by the group and applied in the final pipeline.

## Target Leakage

`risk_level` is derived directly from `burnout_score`:

- Low: `burnout_score` below 3
- Medium: `burnout_score` from 3 to below 6
- High: `burnout_score` of 6 or above

These thresholds reproduced all 2,000 target labels correctly. Therefore,
`risk_level` is removed from the regression predictors and `burnout_score` is
removed from the classification predictors.

## Numerical Relationships

The strongest numerical relationships were:

| Feature 1 | Feature 2 | Pearson correlation |
|---|---|---:|
| `stress_level` | `mental_health_index` | -0.951 |
| `screen_time` | `internet_usage` | 0.889 |
| `anxiety_score` | `mental_health_index` | -0.873 |
| `burnout_score` | `mental_health_index` | -0.787 |
| `study_hours_per_day` | `exam_pressure` | 0.772 |
| `stress_level` | `anxiety_score` | 0.767 |
| `stress_level` | `burnout_score` | 0.749 |

For regression, the strongest relationships with `burnout_score` were
`mental_health_index` (-0.787), `stress_level` (0.749), `dropout_risk` (0.698),
`anxiety_score` (0.660), and `depression_score` (0.628).

For classification, after excluding the directly leaking `burnout_score`, the
strongest ordered relationships with `risk_level` were `mental_health_index`
(-0.607), `stress_level` (0.589), `dropout_risk` (0.546), `anxiety_score` (0.501),
and `depression_score` (0.487).

## Categorical Relationships

| Feature | Chi-square p-value | Cramer's V | Interpretation |
|---|---:|---:|---|
| `gender` | 0.496 | 0.029 | Weak and not significant |
| `academic_year` | 0.484 | 0.037 | Weak and not significant |
| `stress_group` | <0.001 | 0.154 | Significant relationship |
| `support_group` | <0.001 | 0.129 | Significant relationship |
| `age_group` | 0.573 | 0.027 | Weak and not significant |

Although `stress_group` and `support_group` were significant, they were not
automatically retained because they duplicate continuous variables.

## Derived and Redundant Features

- `age_group` is produced from `age`. Its `<20` label includes age 20, making the
  displayed label slightly misleading. The numerical `age` feature retains more
  detail.
- `stress_group` is produced from `financial_stress`, despite its name suggesting
  `stress_level`. The numerical `financial_stress` feature retains more detail.
- `support_group` is produced from `social_support`. The numerical
  `social_support` feature retains more detail.
- A simple linear regression was fitted with `stress_level`, `anxiety_score` and
  `depression_score` as inputs and `mental_health_index` as the output. It
  produced R-squared = 1.0, intercept = 10, and coefficients -0.4, -0.3 and
  -0.3. Therefore, within this dataset, `mental_health_index` can be reconstructed
  exactly from those three variables and adds no independent information. This
  relationship was discovered from the data; the original generation formula
  was not provided.
- `screen_time` and `internet_usage` are strongly correlated, while both have
  approximately zero individual relationship with the two targets. `screen_time`
  is retained as the broader measure and `internet_usage` is removed.
- `dropout_risk` is an outcome-like risk score and is strongly associated with
  both targets. Its creation time and formula are not documented, so it is
  excluded conservatively as possible proxy leakage. This choice should be
  confirmed with the group or an official data dictionary.

## Final Decisions

The following features are removed from both predictor sets:

- `age_group`
- `stress_group`
- `support_group`
- `mental_health_index`
- `internet_usage`
- `dropout_risk` (pending group confirmation about when and how it is calculated)

For regression, `burnout_score` is the target and `risk_level` is removed. For
classification, `risk_level` is the target and `burnout_score` is removed.

The remaining features are retained. Weak correlation alone was not used as a
reason for removal because features may still provide useful interaction or
non-linear information in later models.

## Handoff to Later Stages

The agreed decisions will be recorded in `04_decisions/feature_decisions.csv` with
separate regression and classification decisions. The exact same predictor set
must be applied to the original and rounded versions. Encoding, scaling,
train/test splitting and SMOTE must be fitted or applied only in their assigned
pipeline stages, with SMOTE restricted to training data.
