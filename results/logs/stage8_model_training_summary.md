# Stage 8 Model Training Summary

## Completion status

Stage 8 is complete. Twelve member notebooks were built and executed: six classifiers and six
regressors. Every notebook ran from top to bottom with eight executed code cells, no stored errors,
and no standard-error output.

The notebooks use the common 1,600-row training split and untouched 400-row test split created in
Stage 5. Encoding, scaling, and optional SMOTE are fitted inside each cross-validation training
fold. This prevents validation information from influencing preprocessing.

## Models completed

Classification:

- XGBoost Classifier
- K-Nearest Neighbours Classifier
- LightGBM Classifier
- Random Forest Classifier
- Support Vector Machine Classifier
- Extra Trees Classifier

Regression:

- Random Forest Regressor
- Support Vector Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor
- XGBoost Regressor
- LightGBM Regressor

## Selection and evaluation rules

- Four small, understandable model configurations were compared per algorithm.
- Classification also compared each configuration with and without fold-safe SMOTE.
- Five-fold CV macro F1 selected classifier settings because accuracy alone can hide weak minority-class performance.
- Five-fold CV RMSE selected regressor settings; MAE and R-squared were retained for interpretation.
- The final test set was evaluated only after selection.
- Each selected model was tested under full/full, realistic/realistic, and full/realistic input conditions.
- No final group winner is declared here; that is the purpose of Stage 9.

## Main observations about overfitting

Overfitting is visible when training performance is much better than validation-fold performance.
It is not treated as a mysterious failure:

- The High-risk class has only 19 real training observations and five test observations. This makes
  its estimated performance unstable even when SMOTE is used correctly.
- KNN showed the clearest classification overfitting, especially for realistic inputs: training
  macro F1 reached 1.000 while CV macro F1 was 0.574, a gap of 0.426.
- LightGBM and SVM also showed sizeable classification training-CV gaps. Extra Trees had smaller
  gaps of about 0.095 to 0.107, although a smaller gap alone does not prove it is the best model.
- Random Forest showed the largest regression training-CV RMSE gap, about 0.411 for full precision
  and 0.370 for realistic precision. Gradient Boosting had the smallest realistic-input gap among
  the tested tree/boosting regressors, about 0.085.
- Realistic rounding slightly reduced most regression results. Classification changes were mixed,
  which is why all three precision conditions are preserved for Stage 9 instead of choosing based
  on one isolated score.

## Simple solutions already applied

- Limited tree depth and leaf size rather than unrestricted trees.
- Moderate SVM/SVR settings rather than extreme `C` and `gamma` values.
- Larger KNN neighbourhood candidates rather than relying on very small `k` values.
- Shallow boosting configurations and modest learning rates.
- Small search grids chosen before final test evaluation.
- SMOTE inside CV folds, never on the full dataset before CV.
- Train-versus-CV charts, confusion matrices, per-class reports, and actual-versus-predicted plots
  saved so weak behaviour remains visible.

## Output inventory

- 12 executed model notebooks
- 66 CSV result files, including CV summaries, tuning tables, predictions, test metrics, and class reports
- 24 diagnostic plots
- 24 fitted pipelines: one full-precision and one realistic-input pipeline for each model

Stage 9 should use these saved files to add dummy baselines, compare the members fairly, and make
the final recommendation. It should not rerun model selection against the test set.
