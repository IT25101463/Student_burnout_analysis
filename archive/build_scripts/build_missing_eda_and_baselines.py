from pathlib import Path
import textwrap

import nbformat as nbf
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
BASELINES = NOTEBOOKS / "model_training" / "baselines"
BASELINES.mkdir(parents=True, exist_ok=True)


def md(text: str):
    return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())


def code(text: str):
    lines = text.strip("\n").splitlines()
    remove_outer_indent = bool(lines and lines[0].startswith("    "))
    source = "\n".join(
        line[4:] if remove_outer_indent and line.startswith("    ") else line for line in lines
    )
    return nbf.v4.new_code_cell(source.rstrip())


def write_and_execute(path: Path, cells: list):
    notebook = nbf.v4.new_notebook()
    notebook["cells"] = cells
    notebook["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3"},
    }
    nbf.write(notebook, path)
    executed = nbf.read(path, as_version=4)
    NotebookClient(
        executed,
        timeout=600,
        kernel_name="python3",
        resources={"metadata": {"path": str(ROOT)}},
    ).execute()
    nbf.write(executed, path)
    print(f"Generated and executed: {path.relative_to(ROOT)}")


setup = r'''
from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook")
pd.set_option("display.max_columns", 50)

ROOT = Path.cwd()
OUTPUTS = ROOT / "results" / "outputs"
EDA = ROOT / "results" / "eda_visualizations"
RESULTS = ROOT / "results" / "model_results"
CLASS_PLOTS = ROOT / "results" / "model_visualizations" / "classification"
REG_PLOTS = ROOT / "results" / "model_visualizations" / "regression"
MODELS = ROOT / "results" / "saved_models"
for folder in [EDA, RESULTS, CLASS_PLOTS, REG_PLOTS, MODELS]:
    folder.mkdir(parents=True, exist_ok=True)
RANDOM_STATE = 42
'''


eda_cells = [
    md('''
    # Supplementary Exploratory Data Analysis

    **Purpose:** Restore the useful EDA coverage found in the original ZIP while keeping the
    rebuilt project's leakage-safe decisions unchanged. These plots describe the assigned data;
    they do not select model hyperparameters or use the test set to alter the pipeline.

    The notebook covers feature types, numerical distributions, outlier-aware boxplots,
    categorical distributions, categorical relationships with `risk_level`, correlations, and
    the effect of encoding. Interpretations are intentionally cautious because the High-risk
    class contains only 24 observations in the complete dataset.
    '''),
    code(setup),
    code(r'''
    raw = pd.read_csv(ROOT / "data" / "raw" / "student_burnout_sample_2000.csv")
    reviewed = pd.read_csv(OUTPUTS / "student_burnout_outlier_reviewed.csv")
    realistic = pd.read_csv(OUTPUTS / "student_burnout_features_realistic_precision.csv")
    feature_sets = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))
    predictors = feature_sets["classification_predictors"]
    numeric_predictors = [column for column in predictors if column != "gender"]
    assert raw.shape == (2000, 23)
    assert len(reviewed) == len(realistic) == 2000
    display(raw.head())
    print("Risk distribution:", raw["risk_level"].value_counts().to_dict())
    '''),
    md('''
    ## 1. Feature-type distribution

    Most variables are numeric measurements or ratings. Categorical and derived variables must be
    handled according to meaning, not converted to arbitrary numbers merely for convenience.
    '''),
    code(r'''
    type_counts = pd.Series({
        "Numeric": int(raw.select_dtypes(include=np.number).shape[1]),
        "Categorical": int(raw.select_dtypes(exclude=np.number).shape[1]),
    })
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    sns.barplot(x=type_counts.index, y=type_counts.values, palette="Set2", ax=ax)
    for index, value in enumerate(type_counts.values):
        ax.text(index, value + 0.25, str(value), ha="center")
    ax.set(title="Feature types in the assigned dataset", xlabel="Feature type", ylabel="Number of columns")
    fig.tight_layout()
    fig.savefig(EDA / "feature_type_distribution.png", dpi=160)
    plt.show()
    '''),
    md('''
    ## 2. Numerical distributions and boxplots

    The predictors use different physical scales, which supports fold-fitted scaling for linear,
    distance-based, and margin-based models. Skewness and IQR flags are descriptive; all values
    remain inside plausible domains, so no row is automatically removed.
    '''),
    code(r'''
    plot_columns = numeric_predictors + ["burnout_score"]
    fig, axes = plt.subplots(4, 4, figsize=(17, 13))
    for ax, column in zip(axes.flat, plot_columns):
        sns.histplot(raw[column], bins=20, kde=True, ax=ax, color="#4c78a8")
        ax.set_title(column.replace("_", " "))
    for ax in list(axes.flat)[len(plot_columns):]:
        ax.axis("off")
    fig.suptitle("Numerical distributions - original precision", fontsize=16, y=1.01)
    fig.tight_layout()
    fig.savefig(EDA / "distributions_original.png", dpi=150, bbox_inches="tight")
    plt.show()

    fig, axes = plt.subplots(4, 4, figsize=(17, 13))
    for ax, column in zip(axes.flat, plot_columns):
        sns.boxplot(x=raw[column], ax=ax, color="#72b7b2")
        ax.set_title(column.replace("_", " "))
    for ax in list(axes.flat)[len(plot_columns):]:
        ax.axis("off")
    fig.suptitle("Boxplots - original precision", fontsize=16, y=1.01)
    fig.tight_layout()
    fig.savefig(EDA / "boxplots_original.png", dpi=150, bbox_inches="tight")
    plt.show()
    '''),
    md('''
    ## 3. Realistic-input distributions

    Quantization creates visible steps but does not change row membership or either target. These
    plots document the deployment-input representation rather than claiming it improves scores.
    '''),
    code(r'''
    fig, axes = plt.subplots(4, 4, figsize=(17, 13))
    realistic_columns = [column for column in numeric_predictors if column in realistic.columns]
    for ax, column in zip(axes.flat, realistic_columns):
        sns.histplot(realistic[column], bins=20, ax=ax, color="#f58518")
        ax.set_title(column.replace("_", " "))
    for ax in list(axes.flat)[len(realistic_columns):]:
        ax.axis("off")
    fig.suptitle("Predictor distributions - realistic input precision", fontsize=16, y=1.01)
    fig.tight_layout()
    fig.savefig(EDA / "distributions_realistic.png", dpi=150, bbox_inches="tight")
    plt.show()
    '''),
    md('''
    ## 4. Categorical distributions

    The target is severely imbalanced. Gender is much more evenly represented, while academic year
    is an ordered predictor and is shown as categories only for descriptive clarity.
    '''),
    code(r'''
    categorical = ["gender", "academic_year", "risk_level", "age_group", "stress_group", "support_group"]
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    for ax, column in zip(axes.flat, categorical):
        order = raw[column].value_counts().index
        sns.countplot(data=raw, x=column, order=order, ax=ax, color="#54a24b")
        ax.set_title(column.replace("_", " "))
        ax.tick_params(axis="x", rotation=25)
    fig.suptitle("Categorical distributions", fontsize=16, y=1.01)
    fig.tight_layout()
    fig.savefig(EDA / "categorical_distributions.png", dpi=150, bbox_inches="tight")
    plt.show()
    '''),
    md('''
    ## 5. Categorical predictors versus risk level

    Proportions are used so differently sized groups can be compared. The chart is exploratory;
    cells involving High risk can represent very few students and should not be over-interpreted.
    '''),
    code(r'''
    compare_columns = ["gender", "academic_year", "age_group", "stress_group", "support_group"]
    fig, axes = plt.subplots(2, 3, figsize=(17, 10))
    risk_order = ["Low", "Medium", "High"]
    for ax, column in zip(axes.flat, compare_columns):
        table = pd.crosstab(raw[column], raw["risk_level"], normalize="index").reindex(columns=risk_order, fill_value=0)
        table.plot(kind="bar", stacked=True, ax=ax, color=["#59a14f", "#f28e2b", "#e15759"])
        ax.set_title(f"{column.replace('_', ' ')} vs risk")
        ax.set_ylabel("Within-group proportion")
        ax.tick_params(axis="x", rotation=25)
        ax.legend(title="Risk", fontsize=8)
    axes.flat[-1].axis("off")
    fig.suptitle("Categorical variables versus risk level", fontsize=16, y=1.01)
    fig.tight_layout()
    fig.savefig(EDA / "categorical_vs_target.png", dpi=150, bbox_inches="tight")
    plt.show()
    '''),
    md('''
    ## 6. Predictor correlations and encoding

    Correlations are inspected to understand redundancy, not to reintroduce excluded target
    proxies. One-hot encoding keeps gender nominal and avoids imposing a false order.
    '''),
    code(r'''
    corr = raw[numeric_predictors + ["burnout_score"]].corr()
    fig, ax = plt.subplots(figsize=(13, 10))
    sns.heatmap(corr, cmap="vlag", center=0, ax=ax)
    ax.set_title("Selected predictors and regression target - correlation heatmap")
    fig.tight_layout()
    fig.savefig(EDA / "feature_engineering_correlation_heatmap.png", dpi=150)
    plt.show()

    encoded_gender = pd.get_dummies(raw["gender"], prefix="gender", dtype=int)
    counts = encoded_gender.sum().sort_values(ascending=False)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    sns.countplot(data=raw, x="gender", order=raw["gender"].value_counts().index, ax=axes[0], color="#b279a2")
    sns.barplot(x=counts.index, y=counts.values, ax=axes[1], color="#ff9da6")
    axes[0].set_title("Gender before encoding")
    axes[1].set_title("One-hot column totals after encoding")
    axes[1].tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(EDA / "encoding_distributions.png", dpi=150)
    plt.show()
    '''),
    code(r'''
    expected = [
        "feature_type_distribution.png", "distributions_original.png", "boxplots_original.png",
        "distributions_realistic.png", "categorical_distributions.png", "categorical_vs_target.png",
        "feature_engineering_correlation_heatmap.png", "encoding_distributions.png",
    ]
    missing = [name for name in expected if not (EDA / name).exists()]
    assert not missing, missing
    summary = """# Supplementary EDA Summary

- Restored the feature-type, numerical-distribution, categorical-distribution,
  categorical-vs-target, correlation, and encoding views present in the original ZIP.
- Retained the rebuild's leakage-safe feature exclusions and realistic-input terminology.
- No rows, targets, split assignments, or modelling decisions were changed by this EDA.
- High-risk comparisons remain uncertain because the full dataset has only 24 High-risk rows.
"""
    (ROOT / "results" / "logs" / "supplementary_eda_summary.md").write_text(summary, encoding="utf-8")
    print("Created", len(expected), "supplementary EDA visualizations.")
    '''),
    md('''
    ## Conclusion

    The supplementary views close the presentation gaps found during the ZIP comparison. They
    support, but do not change, the existing decisions to retain plausible outliers, exclude
    leakage-prone variables, encode gender nominally, and judge classification with class-aware
    metrics.
    '''),
]


logistic_cells = [
    md('''
    # Logistic Regression Classification Baseline

    **README requirement:** a separate Logistic Regression baseline.  
    **Primary metric:** macro F1.  
    **Validation:** five-fold stratified cross-validation on training rows only.

    Logistic Regression is an interpretable linear decision-boundary reference. It is not a
    replacement for the six assigned classifiers. The notebook compares default and balanced
    class weights using cross-validation, then evaluates the CV-selected configuration once on the
    held-out test set under the same three precision conditions used by the member models.
    '''),
    code(setup + r'''
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_score,
                             recall_score, f1_score, classification_report, confusion_matrix)
'''),
    code(r'''
    feature_sets = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))
    predictors = feature_sets["classification_predictors"]
    numeric = [column for column in predictors if column != "gender"]
    train_full = pd.read_csv(OUTPUTS / "train_full_precision.csv")
    test_full = pd.read_csv(OUTPUTS / "test_full_precision.csv")
    train_realistic = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
    test_realistic = pd.read_csv(OUTPUTS / "test_realistic_precision.csv")
    assert train_full["row_id"].equals(train_realistic["row_id"])
    assert test_full["row_id"].equals(test_realistic["row_id"])
    assert set(predictors).isdisjoint({"risk_level", "burnout_score", "row_id"})
    print("Train/test:", len(train_full), len(test_full))
    print(train_full["risk_level"].value_counts())
    '''),
    code(r'''
    def make_pipeline():
        preprocessing = ColumnTransformer([
            ("numeric", StandardScaler(), numeric),
            ("gender", OneHotEncoder(categories=[["Female", "Male", "Other"]],
                                     handle_unknown="ignore", sparse_output=False), ["gender"]),
        ], verbose_feature_names_out=False)
        return Pipeline([
            ("preprocess", preprocessing),
            ("model", LogisticRegression(max_iter=2000, random_state=RANDOM_STATE)),
        ])

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    grid = {"model__C": [0.1, 1.0, 10.0], "model__class_weight": [None, "balanced"]}

    def tune(label, frame):
        search = GridSearchCV(make_pipeline(), grid, scoring="f1_macro", cv=cv,
                              return_train_score=True, n_jobs=1)
        search.fit(frame[predictors], frame["risk_level"])
        table = pd.DataFrame(search.cv_results_)[[
            "params", "mean_train_score", "mean_test_score", "std_test_score", "rank_test_score"
        ]].sort_values("rank_test_score")
        table.insert(0, "precision_condition", label)
        return search, table

    full_search, full_table = tune("full", train_full)
    realistic_search, realistic_table = tune("realistic", train_realistic)
    tuning = pd.concat([full_table, realistic_table], ignore_index=True)
    tuning.to_csv(RESULTS / "baseline_logistic_tuning.csv", index=False)
    display(tuning)
    '''),
    code(r'''
    cv_rows = []
    for label, search in [("full", full_search), ("realistic", realistic_search)]:
        index = search.best_index_
        cv_rows.append({
            "precision_condition": label,
            "best_params": json.dumps(search.best_params_),
            "best_train_macro_f1": search.cv_results_["mean_train_score"][index],
            "best_cv_macro_f1": search.best_score_,
            "cv_std_macro_f1": search.cv_results_["std_test_score"][index],
            "train_cv_gap": search.cv_results_["mean_train_score"][index] - search.best_score_,
        })
    cv_summary = pd.DataFrame(cv_rows)
    cv_summary.to_csv(RESULTS / "baseline_logistic_classification_cv_summary.csv", index=False)

    evaluations = [
        ("full_to_full", full_search.best_estimator_, test_full),
        ("realistic_to_realistic", realistic_search.best_estimator_, test_realistic),
        ("full_to_realistic", full_search.best_estimator_, test_realistic),
    ]
    metric_rows, predictions = [], []
    reports = {}
    for condition, model, frame in evaluations:
        actual = frame["risk_level"]
        predicted = model.predict(frame[predictors])
        metric_rows.append({
            "condition": condition,
            "accuracy": accuracy_score(actual, predicted),
            "balanced_accuracy": balanced_accuracy_score(actual, predicted),
            "macro_precision": precision_score(actual, predicted, average="macro", zero_division=0),
            "macro_recall": recall_score(actual, predicted, average="macro", zero_division=0),
            "macro_f1": f1_score(actual, predicted, average="macro", zero_division=0),
            "weighted_f1": f1_score(actual, predicted, average="weighted", zero_division=0),
        })
        predictions.append(pd.DataFrame({"row_id": frame["row_id"], "condition": condition,
                                         "actual": actual, "predicted": predicted}))
        reports[condition] = pd.DataFrame(classification_report(actual, predicted, output_dict=True,
                                                                 zero_division=0)).T
    metrics = pd.DataFrame(metric_rows)
    metrics.to_csv(RESULTS / "baseline_logistic_classification_test_metrics.csv", index=False)
    pd.concat(predictions, ignore_index=True).to_csv(
        RESULTS / "baseline_logistic_classification_predictions.csv", index=False)
    reports["realistic_to_realistic"].to_csv(
        RESULTS / "baseline_logistic_realistic_to_realistic_class_report.csv")
    joblib.dump(full_search.best_estimator_, MODELS / "baseline_logistic_classification_full.joblib")
    joblib.dump(realistic_search.best_estimator_, MODELS / "baseline_logistic_classification_realistic.joblib")
    display(cv_summary)
    display(metrics)
    '''),
    code(r'''
    labels = ["Low", "Medium", "High"]
    realistic_predictions = predictions[1]
    cm = confusion_matrix(realistic_predictions["actual"], realistic_predictions["predicted"], labels=labels)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels, ax=axes[0])
    axes[0].set(title="Logistic baseline - realistic inputs", xlabel="Predicted", ylabel="Actual")
    plot_metrics = metrics.set_index("condition")[["accuracy", "macro_f1", "balanced_accuracy"]]
    plot_metrics.plot(kind="bar", ax=axes[1], color=["#4c78a8", "#f58518", "#54a24b"])
    axes[1].set(title="Logistic baseline across precision conditions", ylabel="Score", ylim=(0, 1))
    axes[1].tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(CLASS_PLOTS / "baseline_logistic_classification_diagnostics.png", dpi=160)
    plt.show()
    '''),
    md('''
    ## Interpretation and limitations

    The baseline establishes what a regularized linear classifier can achieve without SMOTE or a
    nonlinear boundary. Class weighting is selected only if training-fold CV supports it. Results
    for High risk remain unstable because the final test set contains only five genuine cases.
    The model is a screening demonstration, not a clinical diagnostic system.
    '''),
]


linear_cells = [
    md('''
    # Linear Regression Baseline

    **README requirement:** a separate Linear Regression baseline.  
    **Primary metric:** RMSE.  
    **Validation:** five-fold cross-validation on training rows only.

    Ordinary least squares provides an interpretable linear reference for the six assigned
    regressors. It is evaluated under the same full/full, realistic/realistic, and
    full/realistic conditions, without using final-test performance for model selection.
    '''),
    code(setup + r'''
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_validate
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
'''),
    code(r'''
    feature_sets = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))
    predictors = feature_sets["regression_predictors"]
    numeric = [column for column in predictors if column != "gender"]
    train_full = pd.read_csv(OUTPUTS / "train_full_precision.csv")
    test_full = pd.read_csv(OUTPUTS / "test_full_precision.csv")
    train_realistic = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
    test_realistic = pd.read_csv(OUTPUTS / "test_realistic_precision.csv")
    assert train_full["row_id"].equals(train_realistic["row_id"])
    assert test_full["row_id"].equals(test_realistic["row_id"])
    assert set(predictors).isdisjoint({"risk_level", "burnout_score", "row_id"})

    def make_pipeline():
        preprocessing = ColumnTransformer([
            ("numeric", StandardScaler(), numeric),
            ("gender", OneHotEncoder(categories=[["Female", "Male", "Other"]],
                                     handle_unknown="ignore", drop="first", sparse_output=False), ["gender"]),
        ], verbose_feature_names_out=False)
        return Pipeline([("preprocess", preprocessing), ("model", LinearRegression())])

    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_rows, fitted = [], {}
    for label, frame in [("full", train_full), ("realistic", train_realistic)]:
        model = make_pipeline()
        scores = cross_validate(model, frame[predictors], frame["burnout_score"], cv=cv,
                                scoring={"rmse": "neg_root_mean_squared_error",
                                         "mae": "neg_mean_absolute_error", "r2": "r2"},
                                return_train_score=True, n_jobs=1)
        train_rmse = -scores["train_rmse"].mean()
        cv_rmse = -scores["test_rmse"].mean()
        cv_rows.append({
            "precision_condition": label,
            "cv_rmse": cv_rmse,
            "cv_std_rmse": (-scores["test_rmse"]).std(),
            "train_rmse": train_rmse,
            "rmse_gap": cv_rmse - train_rmse,
            "cv_mae": -scores["test_mae"].mean(),
            "cv_r2": scores["test_r2"].mean(),
        })
        model.fit(frame[predictors], frame["burnout_score"])
        fitted[label] = model
    cv_summary = pd.DataFrame(cv_rows)
    cv_summary.to_csv(RESULTS / "baseline_linear_regression_cv_summary.csv", index=False)
    display(cv_summary)
    '''),
    code(r'''
    evaluations = [
        ("full_to_full", fitted["full"], test_full),
        ("realistic_to_realistic", fitted["realistic"], test_realistic),
        ("full_to_realistic", fitted["full"], test_realistic),
    ]
    metric_rows, predictions = [], []
    for condition, model, frame in evaluations:
        actual = frame["burnout_score"].to_numpy()
        predicted = model.predict(frame[predictors])
        metric_rows.append({
            "condition": condition,
            "mae": mean_absolute_error(actual, predicted),
            "mse": mean_squared_error(actual, predicted),
            "rmse": mean_squared_error(actual, predicted) ** 0.5,
            "r2": r2_score(actual, predicted),
        })
        predictions.append(pd.DataFrame({"row_id": frame["row_id"], "condition": condition,
                                         "actual": actual, "predicted": predicted,
                                         "residual": actual - predicted}))
    metrics = pd.DataFrame(metric_rows)
    metrics.to_csv(RESULTS / "baseline_linear_regression_test_metrics.csv", index=False)
    prediction_table = pd.concat(predictions, ignore_index=True)
    prediction_table.to_csv(RESULTS / "baseline_linear_regression_predictions.csv", index=False)
    joblib.dump(fitted["full"], MODELS / "baseline_linear_regression_full.joblib")
    joblib.dump(fitted["realistic"], MODELS / "baseline_linear_regression_realistic.joblib")
    display(metrics)
    '''),
    code(r'''
    realistic_predictions = predictions[1]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.scatterplot(data=realistic_predictions, x="actual", y="predicted", alpha=0.65, ax=axes[0])
    limits = [realistic_predictions[["actual", "predicted"]].min().min(),
              realistic_predictions[["actual", "predicted"]].max().max()]
    axes[0].plot(limits, limits, "--", color="black")
    axes[0].set(title="Linear baseline - actual vs predicted")
    sns.scatterplot(data=realistic_predictions, x="predicted", y="residual", alpha=0.65, ax=axes[1])
    axes[1].axhline(0, linestyle="--", color="black")
    axes[1].set(title="Linear baseline - residuals")
    fig.tight_layout()
    fig.savefig(REG_PLOTS / "baseline_linear_regression_diagnostics.png", dpi=160)
    plt.show()
    '''),
    md('''
    ## Interpretation and limitations

    Linear Regression is deliberately simple and provides a transparent reference for whether the
    nonlinear member models add value. It assumes additive linear effects and can miss interactions
    or curved relationships. The same shared split and fold-fitted preprocessing keep the comparison
    consistent with the member notebooks.
    '''),
]


write_and_execute(NOTEBOOKS / "Supplementary_EDA_Visualizations.ipynb", eda_cells)
write_and_execute(BASELINES / "Logistic_Regression_Baseline.ipynb", logistic_cells)
write_and_execute(BASELINES / "Linear_Regression_Baseline.ipynb", linear_cells)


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
