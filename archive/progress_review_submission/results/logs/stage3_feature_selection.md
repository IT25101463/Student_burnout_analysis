# Stage 3 - Feature Selection Decisions

- Retained 15 direct, interpretable predictors for both tasks.
- Excluded `burnout_score` from classification because it exactly determines `risk_level`.
- Excluded `risk_level` from regression.
- Excluded grouped columns to avoid repeated concepts; support_group and age_group are exact, while stress_group overlaps with stress_level but is not an exact threshold copy.
- Excluded `mental_health_index`, `dropout_risk`, and `internet_usage` conservatively.
- PCA is not used in the main pipeline because interpretability is more valuable here.
