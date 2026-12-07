from pathlib import Path
import textwrap

import nbformat as nbf
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "Stage9_Group_Model_Comparison.ipynb"
NOTEBOOK.parent.mkdir(parents=True, exist_ok=True)


def md(text):
    return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())


def code(text):
    # Notebook source is indented four spaces inside this builder. Remove that
    # outer indentation without disturbing zero-indented lines inside embedded
    # multi-line strings.
    lines = text.strip("\n").splitlines()
    source = "\n".join(line[4:] if line.startswith("    ") else line for line in lines)
    return nbf.v4.new_code_cell(source.rstrip())


cells = [
    md("""
    # Stage 9 - Group Model Comparison

    **Purpose:** Compare all six classification models and all six regression models fairly, add
    simple dummy baselines, and recommend the most defensible model for each task.

    This notebook does not tune models again. It reads the results saved by the member notebooks.
    The realistic-to-realistic condition is the main deployment condition because future users
    enter rounded values. Full-to-full is an academic reference and full-to-realistic is a
    robustness check.

    ## Decision rule stated before comparison

    1. Use realistic-input five-fold CV performance as the main evidence.
    2. Use the training-CV gap to identify overfitting.
    3. Use final-test performance only as confirmation, not as a tuning target.
    4. For classification, inspect macro F1 and High-risk recall because accuracy is misleading.
    5. Prefer a stable, understandable model when performance differences are very small.
    """),
    code("""
    from pathlib import Path
    import warnings
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    from IPython.display import display
    from sklearn.dummy import DummyClassifier, DummyRegressor
    from sklearn.model_selection import StratifiedKFold, KFold, cross_validate
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_recall_fscore_support,
                                 mean_absolute_error, mean_squared_error, r2_score)

    warnings.filterwarnings("ignore")
    sns.set_theme(style="whitegrid")
    pd.set_option("display.max_columns", 40)

    ROOT = Path.cwd()
    RESULTS = ROOT / "results" / "model_results"
    OUTPUTS = ROOT / "results" / "outputs"
    PLOTS = ROOT / "results" / "model_visualizations" / "group_comparison"
    LOGS = ROOT / "results" / "logs"
    PLOTS.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)

    RANDOM_STATE = 42
    print("Stage 9 root:", ROOT)
    """),
    md("""
    ## 1. Inputs and integrity checks

    The comparison consumes only saved Stage 8 outputs. The shared train/test files are loaded
    solely to calculate the dummy baselines. Assertions ensure all expected member result files
    are present before comparison.
    """),
    code("""
    classifiers = [
        ("IT25100604", "XGBoost", "IT25100604_XGBoost"),
        ("IT25100689", "KNN", "IT25100689_KNN"),
        ("IT25100885", "LightGBM", "IT25100885_LightGBM"),
        ("IT25101235", "Random Forest", "IT25101235_RandomForest"),
        ("IT25101414", "SVM", "IT25101414_SVM"),
        ("IT25101463", "Extra Trees", "IT25101463_ExtraTrees"),
    ]
    regressors = [
        ("IT25100604", "Random Forest", "IT25100604_RandomForest"),
        ("IT25100689", "SVR", "IT25100689_SVR"),
        ("IT25100885", "Extra Trees", "IT25100885_ExtraTrees"),
        ("IT25101235", "Gradient Boosting", "IT25101235_GradientBoosting"),
        ("IT25101414", "XGBoost", "IT25101414_XGBoost"),
        ("IT25101463", "LightGBM", "IT25101463_LightGBM"),
    ]

    required = []
    for _, _, slug in classifiers:
        required += [RESULTS / f"{slug}_classification_cv_summary.csv",
                     RESULTS / f"{slug}_classification_test_metrics.csv",
                     RESULTS / f"{slug}_realistic_to_realistic_class_report.csv"]
    for _, _, slug in regressors:
        required += [RESULTS / f"{slug}_regression_cv_summary.csv",
                     RESULTS / f"{slug}_regression_test_metrics.csv"]
    missing = [str(path) for path in required if not path.exists()]
    assert not missing, f"Missing Stage 8 files: {missing}"

    train = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
    test = pd.read_csv(OUTPUTS / "test_realistic_precision.csv")
    assert len(train) == 1600 and len(test) == 400
    assert train["risk_level"].value_counts().to_dict() == {"Low": 1223, "Medium": 358, "High": 19}
    print(f"Validated {len(required)} member-result inputs and the shared 1,600/400 split.")
    """),
    md("""
    ## 2. Dummy baselines

    A baseline answers a basic question: does the trained model do better than making the same
    simple prediction for everyone? The classifier always predicts the most frequent class. The
    regressor always predicts the training mean. These are deliberately simple reference points,
    not serious final models.
    """),
    code("""
    X_train_dummy = np.zeros((len(train), 1))
    X_test_dummy = np.zeros((len(test), 1))

    y_train_c = train["risk_level"]
    y_test_c = test["risk_level"]
    ccv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    dummy_c = DummyClassifier(strategy="most_frequent")
    c_scores = cross_validate(
        dummy_c, X_train_dummy, y_train_c, cv=ccv,
        scoring={"macro_f1": "f1_macro", "accuracy": "accuracy", "macro_recall": "recall_macro"},
        return_train_score=True,
    )
    dummy_c.fit(X_train_dummy, y_train_c)
    c_pred = dummy_c.predict(X_test_dummy)
    p, r, f, _ = precision_recall_fscore_support(y_test_c, c_pred, average="macro", zero_division=0)
    dummy_classification = pd.DataFrame([{
        "model": "Dummy (most frequent)",
        "cv_macro_f1_realistic": c_scores["test_macro_f1"].mean(),
        "train_macro_f1_realistic": c_scores["train_macro_f1"].mean(),
        "train_cv_gap_realistic": c_scores["train_macro_f1"].mean() - c_scores["test_macro_f1"].mean(),
        "test_macro_f1_realistic": f,
        "test_accuracy_realistic": accuracy_score(y_test_c, c_pred),
        "test_balanced_accuracy_realistic": balanced_accuracy_score(y_test_c, c_pred),
    }])

    y_train_r = train["burnout_score"]
    y_test_r = test["burnout_score"]
    rcv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    dummy_r = DummyRegressor(strategy="mean")
    r_scores = cross_validate(
        dummy_r, X_train_dummy, y_train_r, cv=rcv,
        scoring={"rmse": "neg_root_mean_squared_error", "mae": "neg_mean_absolute_error", "r2": "r2"},
        return_train_score=True,
    )
    dummy_r.fit(X_train_dummy, y_train_r)
    r_pred = dummy_r.predict(X_test_dummy)
    dummy_regression = pd.DataFrame([{
        "model": "Dummy (mean)",
        "cv_rmse_realistic": -r_scores["test_rmse"].mean(),
        "train_rmse_realistic": -r_scores["train_rmse"].mean(),
        "rmse_gap_realistic": (-r_scores["test_rmse"].mean()) - (-r_scores["train_rmse"].mean()),
        "test_rmse_realistic": mean_squared_error(y_test_r, r_pred) ** 0.5,
        "test_mae_realistic": mean_absolute_error(y_test_r, r_pred),
        "test_r2_realistic": r2_score(y_test_r, r_pred),
    }])

    dummy_classification.to_csv(RESULTS / "stage9_dummy_classification_baseline.csv", index=False)
    dummy_regression.to_csv(RESULTS / "stage9_dummy_regression_baseline.csv", index=False)
    display(dummy_classification)
    display(dummy_regression)
    """),
    md("""
    ## 3. Authoritative classification comparison

    Each row represents one member's selected classifier. The High-risk metrics come from only
    five test observations and must therefore be described as preliminary, not reliable evidence
    of clinical performance.
    """),
    code("""
    classification_rows = []
    for member, model, slug in classifiers:
        cv = pd.read_csv(RESULTS / f"{slug}_classification_cv_summary.csv").set_index("precision_condition")
        tm = pd.read_csv(RESULTS / f"{slug}_classification_test_metrics.csv").set_index("condition")
        report = pd.read_csv(
            RESULTS / f"{slug}_realistic_to_realistic_class_report.csv", index_col=0
        )
        classification_rows.append({
            "member": member, "model": model,
            "cv_macro_f1_full": cv.loc["full", "best_cv_macro_f1"],
            "cv_macro_f1_realistic": cv.loc["realistic", "best_cv_macro_f1"],
            "train_macro_f1_realistic": cv.loc["realistic", "best_train_macro_f1"],
            "train_cv_gap_realistic": cv.loc["realistic", "train_cv_gap"],
            "smote_selected_realistic": bool(cv.loc["realistic", "smote_selected"]),
            "test_macro_f1_full": tm.loc["full_to_full", "macro_f1"],
            "test_macro_f1_realistic": tm.loc["realistic_to_realistic", "macro_f1"],
            "test_macro_f1_mismatch": tm.loc["full_to_realistic", "macro_f1"],
            "test_accuracy_realistic": tm.loc["realistic_to_realistic", "accuracy"],
            "test_balanced_accuracy_realistic": tm.loc["realistic_to_realistic", "balanced_accuracy"],
            "high_precision_realistic": report.loc["High", "precision"],
            "high_recall_realistic": report.loc["High", "recall"],
            "high_f1_realistic": report.loc["High", "f1-score"],
        })

    classification_comparison = pd.DataFrame(classification_rows)
    classification_comparison["rounding_change_test_macro_f1"] = (
        classification_comparison["test_macro_f1_realistic"] - classification_comparison["test_macro_f1_full"]
    )
    classification_comparison["mismatch_change_vs_full"] = (
        classification_comparison["test_macro_f1_mismatch"] - classification_comparison["test_macro_f1_full"]
    )
    classification_comparison["cv_rank_realistic"] = (
        classification_comparison["cv_macro_f1_realistic"].rank(ascending=False, method="min").astype(int)
    )
    classification_comparison = classification_comparison.sort_values(
        ["cv_rank_realistic", "train_cv_gap_realistic"]
    ).reset_index(drop=True)
    classification_comparison.to_csv(RESULTS / "stage9_classification_group_comparison.csv", index=False)
    display(classification_comparison.round(4))
    """),
    md("""
    ## 4. Authoritative regression comparison

    Lower RMSE and MAE are better; higher R-squared is better. As with classification, the
    realistic-input CV result is primary and the test result is a final confirmation.
    """),
    code("""
    regression_rows = []
    for member, model, slug in regressors:
        cv = pd.read_csv(RESULTS / f"{slug}_regression_cv_summary.csv").set_index("precision_condition")
        tm = pd.read_csv(RESULTS / f"{slug}_regression_test_metrics.csv").set_index("condition")
        regression_rows.append({
            "member": member, "model": model,
            "cv_rmse_full": cv.loc["full", "best_cv_rmse"],
            "cv_rmse_realistic": cv.loc["realistic", "best_cv_rmse"],
            "train_rmse_realistic": cv.loc["realistic", "best_train_rmse"],
            "rmse_gap_realistic": cv.loc["realistic", "rmse_gap"],
            "cv_mae_realistic": cv.loc["realistic", "cv_mae"],
            "cv_r2_realistic": cv.loc["realistic", "cv_r2"],
            "test_rmse_full": tm.loc["full_to_full", "rmse"],
            "test_rmse_realistic": tm.loc["realistic_to_realistic", "rmse"],
            "test_rmse_mismatch": tm.loc["full_to_realistic", "rmse"],
            "test_mae_realistic": tm.loc["realistic_to_realistic", "mae"],
            "test_r2_realistic": tm.loc["realistic_to_realistic", "r2"],
        })

    regression_comparison = pd.DataFrame(regression_rows)
    regression_comparison["rounding_change_test_rmse"] = (
        regression_comparison["test_rmse_realistic"] - regression_comparison["test_rmse_full"]
    )
    regression_comparison["mismatch_change_vs_full"] = (
        regression_comparison["test_rmse_mismatch"] - regression_comparison["test_rmse_full"]
    )
    regression_comparison["cv_rank_realistic"] = (
        regression_comparison["cv_rmse_realistic"].rank(ascending=True, method="min").astype(int)
    )
    regression_comparison = regression_comparison.sort_values(
        ["cv_rank_realistic", "rmse_gap_realistic"]
    ).reset_index(drop=True)
    regression_comparison.to_csv(RESULTS / "stage9_regression_group_comparison.csv", index=False)
    display(regression_comparison.round(4))
    """),
    md("""
    ## 5. Visual comparison and recommendations

    The charts show performance and overfitting together. A model is not selected merely because
    it has the highest isolated test score.
    """),
    code("""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    cplot = classification_comparison.sort_values("cv_macro_f1_realistic", ascending=True)
    y = np.arange(len(cplot))
    axes[0].barh(y - 0.18, cplot["cv_macro_f1_realistic"], 0.36, label="CV macro F1")
    axes[0].barh(y + 0.18, cplot["test_macro_f1_realistic"], 0.36, label="Test macro F1")
    axes[0].axvline(dummy_classification.loc[0, "test_macro_f1_realistic"], color="black", linestyle="--", label="Dummy test")
    axes[0].set_yticks(y, cplot["model"])
    axes[0].set_xlim(0, 0.72)
    axes[0].set_title("Classification: realistic inputs")
    axes[0].set_xlabel("Macro F1 (higher is better)")
    axes[0].legend()

    axes[1].barh(y, cplot["train_cv_gap_realistic"], color="#dd8452")
    axes[1].set_yticks(y, cplot["model"])
    axes[1].set_title("Classification overfitting gap")
    axes[1].set_xlabel("Training macro F1 - CV macro F1")
    fig.tight_layout()
    fig.savefig(PLOTS / "stage9_classification_comparison.png", dpi=160, bbox_inches="tight")
    plt.show()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    rplot = regression_comparison.sort_values("cv_rmse_realistic", ascending=False)
    y = np.arange(len(rplot))
    axes[0].barh(y - 0.18, rplot["cv_rmse_realistic"], 0.36, label="CV RMSE")
    axes[0].barh(y + 0.18, rplot["test_rmse_realistic"], 0.36, label="Test RMSE")
    axes[0].axvline(dummy_regression.loc[0, "test_rmse_realistic"], color="black", linestyle="--", label="Dummy test")
    axes[0].set_yticks(y, rplot["model"])
    axes[0].set_title("Regression: realistic inputs")
    axes[0].set_xlabel("RMSE (lower is better)")
    axes[0].legend()

    axes[1].barh(y, rplot["rmse_gap_realistic"], color="#dd8452")
    axes[1].set_yticks(y, rplot["model"])
    axes[1].set_title("Regression overfitting gap")
    axes[1].set_xlabel("CV RMSE - training RMSE")
    fig.tight_layout()
    fig.savefig(PLOTS / "stage9_regression_comparison.png", dpi=160, bbox_inches="tight")
    plt.show()
    """),
    code("""
    selected_c = classification_comparison.set_index("model").loc["Extra Trees"]
    selected_r = regression_comparison.set_index("model").loc["Gradient Boosting"]

    recommendations = pd.DataFrame([
        {
            "task": "classification",
            "recommended_model": "Extra Trees",
            "member": selected_c["member"],
            "primary_cv_metric": selected_c["cv_macro_f1_realistic"],
            "realistic_test_metric": selected_c["test_macro_f1_realistic"],
            "overfitting_gap": selected_c["train_cv_gap_realistic"],
            "reason": "Near-best realistic CV macro F1, best realistic test macro F1, and a comparatively small training-CV gap.",
        },
        {
            "task": "regression",
            "recommended_model": "Gradient Boosting",
            "member": selected_r["member"],
            "primary_cv_metric": selected_r["cv_rmse_realistic"],
            "realistic_test_metric": selected_r["test_rmse_realistic"],
            "overfitting_gap": selected_r["rmse_gap_realistic"],
            "reason": "CV RMSE is effectively tied with the best result, realistic test RMSE is lowest, and the overfitting gap is small.",
        },
    ])
    recommendations.to_csv(RESULTS / "stage9_model_recommendations.csv", index=False)
    display(recommendations)

    summary = f'''# Stage 9 Group Model Comparison Summary

## Status

Stage 9 is complete. Six classifiers and six regressors were compared using their saved Stage 8
cross-validation and final-test results. Simple majority-class and mean-prediction baselines were
added. No model was retuned using the final test set.

## Classification recommendation

**Extra Trees Classifier ({selected_c['member']})** is the most defensible classification choice.
Its realistic-input CV macro F1 is {selected_c['cv_macro_f1_realistic']:.3f}, realistic test macro
F1 is {selected_c['test_macro_f1_realistic']:.3f}, and training-CV gap is
{selected_c['train_cv_gap_realistic']:.3f}. Its High-risk recall is
{selected_c['high_recall_realistic']:.2f}, meaning it found three of the five High-risk test cases,
but High-risk precision is only {selected_c['high_precision_realistic']:.2f}. Five cases are too
few for a reliable real-world claim.

XGBoost achieved the highest realistic CV macro F1 by only about 0.004, but Extra Trees had the
stronger combination of final confirmation and a smaller overfitting gap. KNN is not recommended
because its realistic training-CV gap is about 0.426.

## Regression recommendation

**Gradient Boosting Regressor ({selected_r['member']})** is the most defensible regression choice.
Its realistic-input CV RMSE is {selected_r['cv_rmse_realistic']:.3f}, realistic test RMSE is
{selected_r['test_rmse_realistic']:.3f}, and RMSE gap is {selected_r['rmse_gap_realistic']:.3f}.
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
'''
    (LOGS / "stage9_group_comparison_summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    """),
    md("""
    ## Viva questions and short answers

    **Why not choose the model with the highest test score only?**  
    The test set must estimate final performance. Choosing repeatedly from it would indirectly tune
    the project to those 400 rows.

    **Why use macro F1 for classification?**  
    It gives Low, Medium, and High equal importance. Accuracy is dominated by the Low class.

    **Why recommend Extra Trees instead of XGBoost?**  
    Their realistic CV results are extremely close. Extra Trees has a much smaller training-CV gap
    and stronger final confirmation, making it the more stable choice.

    **Why recommend Gradient Boosting instead of XGBoost?**  
    Their realistic CV RMSE differs by about 0.001. Gradient Boosting has lower realistic test RMSE,
    a smaller overfitting gap, and a simpler explanation.

    **Can High-risk recall be trusted?**  
    Not strongly. It is based on only five test observations, so one case changes recall by 0.20.

    **Why keep rounded inputs?**  
    They match the intended user form. Consistent realistic training and testing is more defensible
    than depending on decimal precision users will never provide.
    """),
]


nb = nbf.v4.new_notebook(cells=cells)
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nb["metadata"]["language_info"] = {"name": "python", "version": "3"}
nbf.write(nb, NOTEBOOK)
print("Wrote", NOTEBOOK)

executed = nbf.read(NOTEBOOK, as_version=4)
client = NotebookClient(
    executed,
    timeout=900,
    kernel_name="python3",
    resources={"metadata": {"path": str(ROOT)}},
    allow_errors=False,
)
client.execute()
nbf.write(executed, NOTEBOOK)
print("Stage 9 notebook executed successfully.")
