# Stage 5 - Split and Scaling Decisions

- Split: 80% training (1600 rows), 20% test (400 rows).
- Random state: 42.
- Stratification target: risk_level.
- Same row IDs used for full, realistic, and mismatch precision experiments.
- Training classes: {'Low': 1223, 'Medium': 358, 'High': 19}.
- Test classes: {'Low': 306, 'Medium': 89, 'High': 5}.
- Reference scaler is fitted on training data only.
- Model GridSearchCV must fit a fresh scaler inside every CV fold.
