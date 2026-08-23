# Outlier Treatment Decisions

**Notebook:** `notebooks/IT25100885_Outlier_Removal.ipynb`
**Prepared by:** Rithika R.K.
**Input dataset:** `C:/Users/geeth/Student_burnout_analysis/results/outputs/student_burnout_clean.csv` (original + rounded versions)
**Method:** IQR (Interquartile Range), 1.5× multiplier

---

## Method Summary

For each numerical column:
- Q1 = 25th percentile, Q3 = 75th percentile
- IQR = Q3 − Q1
- Lower bound = Q1 − 1.5 × IQR
- Upper bound = Q3 + 1.5 × IQR
- Values outside [lower bound, upper bound] were flagged as potential statistical outliers.

Outliers were **not** automatically removed. Each flagged variable was investigated using:
1. **Physical validity** — is the value within the known valid range for that field?
2. **Context/coherence** — does it align sensibly with related columns?
3. **Prior team notes** — did a teammate already flag this column as a data quality concern?

---

## Prior Team Notes on Outliers

Dharshan's `data_cleaning_decisions.md` confirms outlier treatment was intentionally deferred to this stage:

> "Potential statistical outliers were not removed during the initial cleaning stage. Outlier analysis will be performed during the numerical EDA stage."

No column-specific data quality concerns were flagged during cleaning.

---

## IQR Outlier Counts (actual notebook output)

### Original dataset (n = 2000)
| Column                | Outliers found |

| study_hours_per_day   | 30             |
| exam_pressure         | 7              |
| academic_performance  | 12             |
| stress_level          | 3              |
| anxiety_score         | 2              |
| depression_score      | 6              |
| screen_time           | 3              |
| internet_usage        | 6              |
| family_expectation    | 7              |
| burnout_score         | 7              |
| mental_health_index   | 7              |
| dropout_risk          | 18             |
| financial_stress      | 0              |
| *(all other columns)* | 0              |

### Rounded dataset (n = 2000)
| Column                | Outliers found |

| study_hours_per_day   | 25            |
| exam_pressure         | 2             |
| academic_performance  | 12            |
| stress_level          | 13            |
| anxiety_score         | 2             |
| depression_score      | 3             |
| social_support        | 53            |
| screen_time           | 1             |
| internet_usage        | 6             |
| financial_stress      | 49            |
| family_expectation    | 22            |
| burnout_score         | 7             |
| mental_health_index   | 7             |
| dropout_risk          | 18            |
| *(all other columns)* | 0             |

**Note:** rounding shifts some values across the IQR boundary, which is why counts differ between the two versions for several columns (e.g. `financial_stress` goes from 0 outliers in the original to 49 in the rounded version, and `social_support` similarly only shows up as flagged after rounding). This is expected — integer/step rounding changes exact quantile boundaries slightly.

---

## Detailed Investigation

### `financial_stress`
- **Outliers found:** 0 in the original dataset; 49 in the rounded dataset (rounding pushed several borderline values across the IQR boundary)
- **Physical validity:** All values fall within the valid 0–10 scale — no physically invalid entries in either version (`outside_valid_range` = 0 in the validity report)
- **Context/coherence:** Direct row-level comparison against `financial_stress` outlier rows in the original dataset returned no matches (0 outliers), so no context comparison was possible there. For the rounded dataset, the flagged rows are simply values sitting near the natural boundary of the 0–10 scale, consistent with a real, if less common, response value rather than an error.
- **Teammate notes check:** No prior flag from Dharshan's cleaning stage
- **Decision:** RETAIN
- **Justification:** No physically invalid values were found in either version. The outliers that appear after rounding are an artifact of integer rounding shifting values across the statistical boundary, not evidence of bad data. Financial stress is also directly relevant to predicting `risk_level`, so retaining these values preserves potentially meaningful signal.

### `study_hours_per_day`
- **Outliers found:** 30 (original), 25 (rounded)
- **Physical validity:** Within the valid range (0–12 hours)
- **Context/coherence:** Not individually investigated beyond the validity check; distribution shape (seen in the histograms/boxplots) suggests a right-skewed spread rather than isolated anomalies
- **Teammate notes check:** No prior flag
- **Decision:** RETAIN (default — no explicit remove/cap applied)
- **Justification:** Values are within the physically valid range; flagged purely by the statistical IQR rule due to the skewed distribution shape

### Other flagged columns
(`exam_pressure`, `academic_performance`, `stress_level`, `anxiety_score`, `depression_score`, `internet_usage`, `family_expectation`, `burnout_score`, `mental_health_index`, `dropout_risk`, `screen_time`, `social_support`)

- **Outliers found:** See counts table above (ranges from 1–53 depending on column and dataset version)
- **Physical validity:** All checked against `valid_ranges` in the validity report; none were found outside the physically valid range for their scale
- **Context/coherence:** Not individually investigated row-by-row beyond the validity check
- **Teammate notes check:** No prior flag from Dharshan's cleaning stage
- **Decision:** RETAIN (default — no explicit remove/cap applied in the treatment plan)
- **Justification:** No column showed values outside its physically valid range. Given the sample size (n = 2000) and that these are self-reported survey-style scores where a wider spread near the tails is expected and behaviorally meaningful (e.g. high `burnout_score`, high `dropout_risk`), removing or capping them would risk discarding real signal for the `risk_level` target rather than correcting genuine errors.

---

## Final Treatment Plan Applied

```python
treatment_plan = {
    "financial_stress": {"action": "retain"},
}
```

All other flagged columns were implicitly retained (no entry in the treatment plan = no change applied). This was confirmed by comparing dataset shapes before and after treatment:

| Dataset | Before | After |
|---|---|---|
| Original | (2000, 23) | (2000, 23) |
| Rounded | (2000, 23) | (2000, 23) |

No rows were removed and no values were capped in either version.

---

## Overall Summary

- IQR flagged outliers in **12–14 columns** depending on dataset version, ranging from 1 to 53 rows per column.
- **No values were found outside their physically valid ranges** in either the original or rounded dataset.
- Rounding shifted some values across statistical IQR boundaries (most notably `financial_stress` and `social_support`), which explains the differences in outlier counts between the two dataset versions — this is a byproduct of rounding, not a data quality issue.
- All flagged values were judged to be legitimate, plausible observations relevant to predicting burnout `risk_level`. **No outliers were removed or capped** in the final treatment plan.
- The same treatment logic (retain-all) was applied consistently to both the **original-precision** and **rounded-precision** datasets, satisfying the group's requirement for a fair comparison between the two.

*Note: `study_hours_per_day` and the remaining flagged columns were not each individually run through the row-level context comparison (Cell 13's style of check) that was done for `financial_stress`. If time allows, repeating that same related-column comparison for the higher-count columns (`social_support`: 53, `financial_stress` rounded: 49, `dropout_risk`: 18) would strengthen this documentation further.*
