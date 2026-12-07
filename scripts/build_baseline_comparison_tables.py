"""Rebuild the Stage 9 comparison tables that add the README baselines and dummy lower bounds.

Run from anywhere inside the repository after the model notebooks and the Stage 9 comparison
notebook have been executed:

    python scripts/build_baseline_comparison_tables.py

Writes:
    results/model_results/stage9_classification_with_baselines.csv
    results/model_results/stage9_regression_with_baselines.csv
    results/logs/readme_baseline_summary.md
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Produce comparison tables that include both the README baselines and the lower-bound dummy models
# without changing the already locked Stage 9 member-only ranking.
import pandas as pd

classification = pd.read_csv(ROOT / "results" / "model_results" / "stage9_classification_group_comparison.csv")
regression = pd.read_csv(ROOT / "results" / "model_results" / "stage9_regression_group_comparison.csv")
dummy_c = pd.read_csv(ROOT / "results" / "model_results" / "stage9_dummy_classification_baseline.csv")
dummy_r = pd.read_csv(ROOT / "results" / "model_results" / "stage9_dummy_regression_baseline.csv")
log_cv = pd.read_csv(ROOT / "results" / "model_results" / "baseline_logistic_classification_cv_summary.csv").set_index("precision_condition")
log_test = pd.read_csv(ROOT / "results" / "model_results" / "baseline_logistic_classification_test_metrics.csv").set_index("condition")
lin_cv = pd.read_csv(ROOT / "results" / "model_results" / "baseline_linear_regression_cv_summary.csv").set_index("precision_condition")
lin_test = pd.read_csv(ROOT / "results" / "model_results" / "baseline_linear_regression_test_metrics.csv").set_index("condition")

class_rows = classification.copy()
class_rows.insert(0, "row_type", "assigned model")
log_row = {column: pd.NA for column in class_rows.columns}
log_row.update({
    "row_type": "README baseline", "member": "Group", "model": "Logistic Regression baseline",
    "cv_macro_f1_full": log_cv.loc["full", "best_cv_macro_f1"],
    "cv_macro_f1_realistic": log_cv.loc["realistic", "best_cv_macro_f1"],
    "train_macro_f1_realistic": log_cv.loc["realistic", "best_train_macro_f1"],
    "train_cv_gap_realistic": log_cv.loc["realistic", "train_cv_gap"],
    "smote_selected_realistic": False,
    "test_macro_f1_full": log_test.loc["full_to_full", "macro_f1"],
    "test_macro_f1_realistic": log_test.loc["realistic_to_realistic", "macro_f1"],
    "test_macro_f1_mismatch": log_test.loc["full_to_realistic", "macro_f1"],
    "test_accuracy_realistic": log_test.loc["realistic_to_realistic", "accuracy"],
    "test_balanced_accuracy_realistic": log_test.loc["realistic_to_realistic", "balanced_accuracy"],
    "rounding_change_test_macro_f1": log_test.loc["realistic_to_realistic", "macro_f1"] - log_test.loc["full_to_full", "macro_f1"],
    "mismatch_change_vs_full": log_test.loc["full_to_realistic", "macro_f1"] - log_test.loc["full_to_full", "macro_f1"],
})
dummy_row = {column: pd.NA for column in class_rows.columns}
dummy_row.update({"row_type": "lower-bound baseline", "member": "Group", "model": dummy_c.loc[0, "model"],
                  **{column: dummy_c.loc[0, column] for column in dummy_c.columns if column in dummy_row}})
class_rows = pd.concat([class_rows, pd.DataFrame([log_row, dummy_row])], ignore_index=True)
class_rows.to_csv(ROOT / "results" / "model_results" / "stage9_classification_with_baselines.csv", index=False)

reg_rows = regression.copy()
reg_rows.insert(0, "row_type", "assigned model")
lin_row = {column: pd.NA for column in reg_rows.columns}
lin_row.update({
    "row_type": "README baseline", "member": "Group", "model": "Linear Regression baseline",
    "cv_rmse_full": lin_cv.loc["full", "cv_rmse"],
    "cv_rmse_realistic": lin_cv.loc["realistic", "cv_rmse"],
    "train_rmse_realistic": lin_cv.loc["realistic", "train_rmse"],
    "rmse_gap_realistic": lin_cv.loc["realistic", "rmse_gap"],
    "test_rmse_full": lin_test.loc["full_to_full", "rmse"],
    "test_rmse_realistic": lin_test.loc["realistic_to_realistic", "rmse"],
    "test_rmse_mismatch": lin_test.loc["full_to_realistic", "rmse"],
    "test_mae_realistic": lin_test.loc["realistic_to_realistic", "mae"],
    "test_r2_realistic": lin_test.loc["realistic_to_realistic", "r2"],
    "rounding_change_test_rmse": lin_test.loc["realistic_to_realistic", "rmse"] - lin_test.loc["full_to_full", "rmse"],
    "mismatch_change_vs_full": lin_test.loc["full_to_realistic", "rmse"] - lin_test.loc["full_to_full", "rmse"],
})
dummy_row = {column: pd.NA for column in reg_rows.columns}
dummy_row.update({"row_type": "lower-bound baseline", "member": "Group", "model": dummy_r.loc[0, "model"],
                  **{column: dummy_r.loc[0, column] for column in dummy_r.columns if column in dummy_row}})
reg_rows = pd.concat([reg_rows, pd.DataFrame([lin_row, dummy_row])], ignore_index=True)
reg_rows.to_csv(ROOT / "results" / "model_results" / "stage9_regression_with_baselines.csv", index=False)

baseline_summary = f"""# README Baseline Model Summary

## Logistic Regression classification baseline

- Realistic-input five-fold CV macro F1: {log_cv.loc['realistic', 'best_cv_macro_f1']:.3f}
- Realistic-input final-test macro F1: {log_test.loc['realistic_to_realistic', 'macro_f1']:.3f}
- Realistic-input final-test balanced accuracy: {log_test.loc['realistic_to_realistic', 'balanced_accuracy']:.3f}
- The CV-selected realistic configuration uses class weighting. It is a competitive linear
  reference and must be discussed honestly, but it does not replace the six assigned member models.

## Linear Regression baseline

- Realistic-input five-fold CV RMSE: {lin_cv.loc['realistic', 'cv_rmse']:.3f}
- Realistic-input final-test RMSE: {lin_test.loc['realistic_to_realistic', 'rmse']:.3f}
- Realistic-input final-test R-squared: {lin_test.loc['realistic_to_realistic', 'r2']:.3f}
- The nonlinear Gradient Boosting member model remains slightly stronger by realistic CV RMSE.

## Interpretation rule

The member-only Stage 9 winners remain the assigned-model recommendations. The extended tables add
the README baselines and dummy lower bounds so the report can show whether model complexity adds
value. Final-test differences are confirmation only and were not used for tuning.
"""
(ROOT / "results" / "logs" / "readme_baseline_summary.md").write_text(baseline_summary, encoding="utf-8")

print("Saved Stage 9 extended comparison tables with README baselines.")
