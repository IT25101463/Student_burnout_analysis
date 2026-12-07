# README Baseline Model Summary

## Logistic Regression classification baseline

- Realistic-input five-fold CV macro F1: 0.655
- Realistic-input final-test macro F1: 0.572
- Realistic-input final-test balanced accuracy: 0.692
- The CV-selected realistic configuration uses class weighting. It is a competitive linear
  reference and must be discussed honestly, but it does not replace the six assigned member models.

## Linear Regression baseline

- Realistic-input five-fold CV RMSE: 0.928
- Realistic-input final-test RMSE: 0.942
- Realistic-input final-test R-squared: 0.661
- The nonlinear Gradient Boosting member model remains slightly stronger by realistic CV RMSE.

## Interpretation rule

The member-only Stage 9 winners remain the assigned-model recommendations. The extended tables add
the README baselines and dummy lower bounds so the report can show whether model complexity adds
value. Final-test differences are confirmation only and were not used for tuning.
