# Outlier Treatment Decisions

**Notebook:** `notebooks/IT25100885_Outlier_Removal.ipynb`
**Prepared by:** Rithika
**Input dataset:** `results/outputs/student_burnout_clean.csv` (and rounded version)
**Method:** IQR (Interquartile Range), 1.5× multiplier

---

## Method Summary

For each numerical column:
- Q1 = 25th percentile, Q3 = 75th percentile
- IQR = Q3 − Q1
- Lower bound = Q1 − 1.5 × IQR
- Upper bound = Q3 + 1.5 × IQR
- Values outside [lower bound, upper bound] were flagged as potential statistical outliers and investigated individually before deciding on treatment.

Outliers were **not** automatically removed. Each flagged variable was checked for (a) physical plausibility, (b) consistency with related columns, and (c) prior notes from teammates' EDA before a final decision was made.

---

## Decisions by Column

### `age`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** All values fall within a plausible student age range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `academic_year`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Discrete/categorical-like numeric values (1–4), all within expected range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `study_hours_per_day`
- **Outliers found:** 0 flagged by 1.5×IQR rule (IQR itself is wide due to skew, so bounds are loose)
- **Investigation notes:** Distribution is bimodal — a large cluster of values near 0 and a separate cluster around 10+ hours. This is a distribution-shape issue rather than a classic outlier issue.
- **Decision:** RETAIN (no IQR-based treatment applied)
- **Justification:** Not statistical outliers by the IQR definition. The bimodal shape likely reflects two real subgroups of students (e.g., minimal studiers vs. heavy crammers) rather than noise or data errors. Flagged for team awareness as it may affect modelling assumptions downstream.

### `exam_pressure`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `academic_performance`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `stress_level`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `anxiety_score`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `depression_score`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `sleep_hours`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** All values fall within a physically plausible sleep range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `physical_activity`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `social_support`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `screen_time`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `internet_usage`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `financial_stress`
- **Outliers found:** Flagged at both ends — values below ~2.05 and above ~8.11 (IQR bounds)
- **Investigation notes:** Values range from 0.12 to 9.25 on what appears to be a 0–10 scale. Low- and high-end values align sensibly with related columns (e.g., low financial_stress rows also tend to show low dropout_risk) — no signs of data entry errors or implausible values.
- **Decision:** RETAIN
- **Justification:** These are plausible extreme-but-real values, not errors. Financial stress is directly relevant to predicting `risk_level`/burnout outcomes, so removing or capping these rows would discard meaningful signal rather than noise.

### `family_expectation`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `burnout_score`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `mental_health_index`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

### `dropout_risk`
- **Outliers found:** None flagged by IQR rule
- **Investigation notes:** Values spread smoothly across plausible range
- **Decision:** RETAIN
- **Justification:** No outliers detected; no treatment needed

---

## Overall Summary

- Out of 18 numerical variables, only **`financial_stress`** showed statistically flagged outliers (by the 1.5×IQR rule), and these were investigated and **retained** as legitimate extreme values.
- **`study_hours_per_day`** was not flagged by IQR but showed a notable bimodal distribution shape, noted for team awareness.
- No columns were removed or capped in the final treatment plan — all extreme values found were judged to be legitimate observations relevant to predicting burnout `risk_level`, not data errors.
- This same treatment logic (retain-all, per current findings) was applied consistently to both the **original-precision** and **rounded-precision** versions of the dataset, per the group's requirement for a fair comparison between the two.

*Note: The decisions above reflect a "no strong outliers found.*
