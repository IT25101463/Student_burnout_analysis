# Stage 9 Group Model Comparison Summary

## Status

Stage 9 is complete. Six classifiers and six regressors were compared using their saved Stage 8
cross-validation and final-test results. Simple majority-class and mean-prediction baselines were
added. No model was retuned using the final test set.

## Classification recommendation

**Extra Trees Classifier (IT25101463)** is the most defensible classification choice.
Its realistic-input CV macro F1 is 0.631, realistic test macro
F1 is 0.623, and training-CV gap is
0.107. Its High-risk recall is
0.60, meaning it found three of the five High-risk test cases,
but High-risk precision is only 0.25. Five cases are too
few for a reliable real-world claim.

XGBoost achieved the highest realistic CV macro F1 by only about 0.004, but Extra Trees had the
stronger combination of final confirmation and a smaller overfitting gap. KNN is not recommended
because its realistic training-CV gap is about 0.426.

## Regression recommendation

**Gradient Boosting Regressor (IT25101235)** is the most defensible regression choice.
Its realistic-input CV RMSE is 0.915, realistic test RMSE is
0.934, and RMSE gap is 0.085.
XGBoost's CV RMSE is only about 0.001 lower, which is not a meaningful practical advantage here.
Gradient Boosting is easier to justify, has the lowest realistic test RMSE, and shows less
overfitting. Random Forest is not recommended because its realistic RMSE gap is about 0.370.

## Precision decision

The realistic-to-realistic condition remains the recommended deployment setup. Rounding causes a
small regression performance decrease, but it matches how users actually enter values. The
full-to-realistic mismatch results are retained as a robustness check and are not used to replace
the deployment condition.

## Limitations

- The High-risk class contains only 19 genuine training cases and five test cases.
- SMOTE cannot create new real-world information; it only interpolates the few available cases.
- The dataset appears educational or constructed and is not evidence of clinical validity.
- The models are screening demonstrations and must not diagnose burnout or replace professional support.
- A larger independent dataset is required before real deployment.

Stage 10 may now prepare the report and viva material from the locked Stage 9 conclusions.
