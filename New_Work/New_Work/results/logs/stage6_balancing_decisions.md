# Stage 6 - Class Balancing Decisions

- Original training distribution: {'Low': 1223, 'Medium': 358, 'High': 19}.
- Test distribution remains untouched: {'Low': 306, 'Medium': 89, 'High': 5}.
- SMOTE demonstration uses random_state=42, k_neighbors=5.
- Final model notebooks must compare no-SMOTE with SMOTE.
- SMOTE must be a step inside imblearn Pipeline used by GridSearchCV.
- Demonstration CSVs must not be cross-validated directly.
- Limitation: only 19 genuine High-risk training cases exist.
