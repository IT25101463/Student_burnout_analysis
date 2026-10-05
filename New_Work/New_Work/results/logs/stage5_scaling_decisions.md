# Stage 5 - Split and Scaling Decisions

- Split: 80/20 stratified by `risk_level`, random_state=42, made on stable row IDs.
- Train/test rows: 1600/400; same students in full and realistic versions.
- Classification training distribution: {'Low': 1223, 'Medium': 358, 'High': 19}.
- Classification test distribution: {'Low': 306, 'Medium': 89, 'High': 5}.
- Scaling method: StandardScaler on 14 numeric predictors; gender is one-hot encoded and not scaled.
- Scaler fitted on training rows only, separately for full and realistic precision.
- Targets (`burnout_score`, `risk_level`) are never scaled and never used as predictors.
- Final models refit the scaler inside every CV training fold (checked in section 7).
- Demonstration files are for inspection only and must not be cross-validated directly.
- Not produced: any scaled file fitted on the full dataset (that would leak test information).
