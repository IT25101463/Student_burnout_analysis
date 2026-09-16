# Categorical EDA and Target Analysis

**Notebook:** `notebooks/IT25101414_Scaling.ipynb`
**Prepared by:** Nivetha
**Input dataset:** `results/outputs/student_burnout_clean.csv`
**Scope:** Categorical variable distributions, target variable (`risk_level`) analysis, class imbalance documentation, and categorical-vs-target relationship analysis.

---

## Method Summary

Four categorical variables were analyzed:
- gender
- stress_group
- support_group
- age_group
- Target: risk_level

For each categorical variable:
1. Computed value counts and percentage distribution.
2. Visualized distribution with count plots.
3. Cross-tabulated against `risk_level` (row-normalized %) to check for relationships.
4. Visualized relationships with stacked bar charts.

No encoding of categorical variables and no SMOTE were applied at this stage, per task scope — both are left for later pipeline stages.

---

## Categorical Variable Distributions

| Variable | Distribution |
|---|---|
| `gender` | Male 48.4%, Female 48.0%, Other 3.6% |
| `stress_group` | Medium 67.8%, Low 16.6%, High 15.6% |
| `support_group` | Medium 68.4%, High 16.7%, Low 14.8% |
| `age_group` | >23 48.0%, <20 29.6%, 21–23 22.4% |

**Finding:** `gender` is close to evenly split between Male and Female with a small Other category. `stress_group` and `support_group` are both dominated by the Medium bucket. `age_group` skews toward the >23 group.

---

## Target Variable (`risk_level`) Distribution

| Class | Count | % |
|---|---|---|
| Low | 1,529 | 76.4% |
| Medium | 447 | 22.4% |
| High | 24 | 1.2% |

**Class imbalance — severe.** The High-risk class is under 2% of the dataset, with only 24 rows. This is documented here explicitly for the class-balancing stage: a model trained naively on this distribution would rarely predict High risk at all, and simple oversampling of 24 rows may not be sufficient on its own.

---

## Relationships Between Categorical Variables and Target

| Variable | Relationship with `risk_level` |
|---|---|
| `gender` | Weak — proportions barely shift across Male/Female/Other. Not a strong predictor. |
| `age_group` | Weak — proportions nearly identical across all three age groups. Not a strong predictor. |
| `stress_group` | **Strong.** High-stress students: 42.1% Medium/High risk vs 10.8% for Low-stress students. |
| `support_group` | **Strong (protective).** High-support students: 11.7% Medium/High risk vs 37.0% for Low-support students. |

**Finding:** `stress_group` and `support_group` showed clearer relationships with `risk_level` than `gender` and `age_group`. However, the subsequent feature-selection stage found that `stress_group` and `support_group` are grouped/derived versions of numerical variables and therefore removed them to avoid redundancy while retaining the more informative numerical features.

---

## Outputs Produced

- `results/eda_visualizations/categorical_distributions.png`
- `results/eda_visualizations/target_distribution.png`
- `results/eda_visualizations/categorical_vs_target.png`

---

## Overall Summary

- Four categorical variables were analyzed; `stress_group` and `support_group` showed a clear relationship with the target, while `gender` and `age_group` did not.
- `risk_level` has a severe class imbalance (Low 76.4%, Medium 22.4%, High 1.2%), which needs to be addressed at the class-balancing stage — the High class is especially small at only 24 rows.
- No encoding or SMOTE was applied, keeping this stage strictly to analysis and documentation, per task scope.
- These findings are handed off to: (1) feature selection — to prioritize `stress_group`/`support_group` as likely useful predictors, and (2) class balancing — to address the severe High-risk underrepresentation.