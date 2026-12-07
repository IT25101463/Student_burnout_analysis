from __future__ import annotations

from pathlib import Path
import textwrap

import nbformat as nbf
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
CLASS_DIR = ROOT / "notebooks" / "model_training" / "classification"
REG_DIR = ROOT / "notebooks" / "model_training" / "regression"


def md(text: str):
    return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())


def code(text: str):
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    first = next((line for line in lines if line.strip()), "")
    indent = len(first) - len(first.lstrip())
    normalized = [line[indent:] if line.startswith(" " * indent) else line for line in lines]
    return nbf.v4.new_code_cell("\n".join(normalized))


def write_notebook(path: Path, cells: list):
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.14"},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, path)


classification_specs = [
    {
        "filename": "IT25100604_XGBoost_Classifier.ipynb", "member": "IT25100604",
        "name": "XGBoost", "slug": "IT25100604_XGBoost",
        "import": "from xgboost import XGBClassifier",
        "model": 'XGBClassifier(random_state=RANDOM_STATE, n_jobs=1, eval_metric="mlogloss", tree_method="hist")',
        "grid": '{"model__n_estimators": [80, 140], "model__max_depth": [2, 3], "model__learning_rate": [0.05], "model__subsample": [0.8], "model__colsample_bytree": [0.8]}',
        "suitability": "XGBoost combines many small decision trees and can learn nonlinear interactions among academic, lifestyle, and mental-health predictors.",
        "risk": "Deep trees and too many boosting rounds can memorize a small dataset.",
        "control": "Use shallow depths, a modest learning rate, subsampling, and CV-based selection."
    },
    {
        "filename": "IT25100689_KNN_Classifier.ipynb", "member": "IT25100689",
        "name": "K-Nearest Neighbours", "slug": "IT25100689_KNN",
        "import": "from sklearn.neighbors import KNeighborsClassifier",
        "model": "KNeighborsClassifier()",
        "grid": '{"model__n_neighbors": [9, 21], "model__weights": ["uniform", "distance"], "model__p": [1]}',
        "suitability": "KNN is a simple distance-based classifier that predicts risk from students with similar standardized profiles.",
        "risk": "A very small neighbour count can memorize individual training cases, while unscaled features distort distance.",
        "control": "Scale inside each fold and compare moderate neighbour counts using CV."
    },
    {
        "filename": "IT25100885_LightGBM_Classifier.ipynb", "member": "IT25100885",
        "name": "LightGBM", "slug": "IT25100885_LightGBM",
        "import": "from lightgbm import LGBMClassifier",
        "model": 'LGBMClassifier(random_state=RANDOM_STATE, n_jobs=1, verbosity=-1)',
        "grid": '{"model__n_estimators": [80, 140], "model__num_leaves": [7, 15], "model__max_depth": [4], "model__learning_rate": [0.05], "model__min_child_samples": [20]}',
        "suitability": "LightGBM is a tree-boosting classifier that can represent nonlinear predictor relationships while remaining efficient on tabular data.",
        "risk": "Too many leaves can fit small minority-class patterns too closely.",
        "control": "Restrict leaves and depth, require reasonable child sizes, and select by macro-F1 CV."
    },
    {
        "filename": "IT25101235_RandomForest_Classifier.ipynb", "member": "IT25101235",
        "name": "Random Forest", "slug": "IT25101235_RandomForest",
        "import": "from sklearn.ensemble import RandomForestClassifier",
        "model": "RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=1)",
        "grid": '{"model__n_estimators": [150], "model__max_depth": [5, 10], "model__min_samples_leaf": [2, 5], "model__max_features": ["sqrt"]}',
        "suitability": "Random Forest averages many decision trees and is suitable for nonlinear tabular relationships without strong distribution assumptions.",
        "risk": "Unrestricted trees with tiny leaves can memorize the training rows.",
        "control": "Limit depth, require multiple rows per leaf, and compare train versus CV macro F1."
    },
    {
        "filename": "IT25101414_SVM_Classifier.ipynb", "member": "IT25101414",
        "name": "Support Vector Machine", "slug": "IT25101414_SVM",
        "import": "from sklearn.svm import SVC",
        "model": 'SVC(kernel="rbf")',
        "grid": '{"model__C": [0.5, 2.0], "model__gamma": ["scale", 0.05]}',
        "suitability": "An RBF SVM can model nonlinear class boundaries in a moderate-sized standardized feature space.",
        "risk": "Large C or gamma values can create a boundary that follows training noise.",
        "control": "Scale inside CV and compare only moderate C and gamma values."
    },
    {
        "filename": "IT25101463_ExtraTrees_Classifier.ipynb", "member": "IT25101463",
        "name": "Extra Trees", "slug": "IT25101463_ExtraTrees",
        "import": "from sklearn.ensemble import ExtraTreesClassifier",
        "model": "ExtraTreesClassifier(random_state=RANDOM_STATE, n_jobs=1)",
        "grid": '{"model__n_estimators": [150], "model__max_depth": [5, 10], "model__min_samples_leaf": [2, 5], "model__max_features": ["sqrt"]}',
        "suitability": "Extra Trees uses randomized decision trees and can capture nonlinear effects while averaging variance across trees.",
        "risk": "Deep randomized trees can still memorize a small balanced training sample.",
        "control": "Constrain depth and leaf size and judge the model by CV rather than training score."
    },
]


regression_specs = [
    {
        "filename": "IT25100604_RandomForest_Regressor.ipynb", "member": "IT25100604",
        "name": "Random Forest Regressor", "slug": "IT25100604_RandomForest",
        "import": "from sklearn.ensemble import RandomForestRegressor",
        "model": "RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=1)",
        "grid": '{"model__n_estimators": [150], "model__max_depth": [5, 10], "model__min_samples_leaf": [2, 5], "model__max_features": ["sqrt"]}',
        "suitability": "Random Forest can model nonlinear burnout relationships and interactions without requiring a linear relationship.",
        "risk": "Deep trees and small leaves can memorize individual score values.",
        "control": "Limit depth and leaf size and select the lowest CV RMSE."
    },
    {
        "filename": "IT25100689_SVR_Regressor.ipynb", "member": "IT25100689",
        "name": "Support Vector Regressor", "slug": "IT25100689_SVR",
        "import": "from sklearn.svm import SVR",
        "model": 'SVR(kernel="rbf", gamma="scale")',
        "grid": '{"model__C": [0.5, 2.0], "model__epsilon": [0.1, 0.2]}',
        "suitability": "SVR is suitable for a moderate-sized standardized dataset and can model smooth nonlinear score relationships.",
        "risk": "Large C values can force the model to follow noise; very small epsilon can make it overly sensitive.",
        "control": "Use scaling inside CV and compare moderate C and epsilon values."
    },
    {
        "filename": "IT25100885_ExtraTrees_Regressor.ipynb", "member": "IT25100885",
        "name": "Extra Trees Regressor", "slug": "IT25100885_ExtraTrees",
        "import": "from sklearn.ensemble import ExtraTreesRegressor",
        "model": "ExtraTreesRegressor(random_state=RANDOM_STATE, n_jobs=1)",
        "grid": '{"model__n_estimators": [150], "model__max_depth": [5, 10], "model__min_samples_leaf": [2, 5], "model__max_features": ["sqrt"]}',
        "suitability": "Extra Trees provides a simple ensemble for nonlinear tabular regression and allows clear feature-importance discussion.",
        "risk": "Very deep randomized trees can achieve excellent training performance without generalizing.",
        "control": "Restrict depth and leaf size and report the train-CV gap."
    },
    {
        "filename": "IT25101235_GradientBoosting_Regressor.ipynb", "member": "IT25101235",
        "name": "Gradient Boosting Regressor", "slug": "IT25101235_GradientBoosting",
        "import": "from sklearn.ensemble import GradientBoostingRegressor",
        "model": "GradientBoostingRegressor(random_state=RANDOM_STATE, max_depth=2, min_samples_leaf=5)",
        "grid": '{"model__n_estimators": [80, 140], "model__learning_rate": [0.03, 0.07]}',
        "suitability": "Gradient Boosting builds small trees sequentially and can capture nonlinear burnout patterns with a clear learning-rate trade-off.",
        "risk": "Too many trees or a large learning rate can fit residual noise.",
        "control": "Use shallow component trees, modest learning rates, and CV RMSE selection."
    },
    {
        "filename": "IT25101414_XGBoost_Regressor.ipynb", "member": "IT25101414",
        "name": "XGBoost Regressor", "slug": "IT25101414_XGBoost",
        "import": "from xgboost import XGBRegressor",
        "model": 'XGBRegressor(random_state=RANDOM_STATE, n_jobs=1, objective="reg:squarederror", tree_method="hist")',
        "grid": '{"model__n_estimators": [80, 140], "model__max_depth": [2, 3], "model__learning_rate": [0.05], "model__subsample": [0.8], "model__colsample_bytree": [0.8]}',
        "suitability": "XGBoost provides regularized boosted trees for nonlinear tabular regression.",
        "risk": "Excessive tree depth or boosting rounds can memorize the training residuals.",
        "control": "Use shallow trees, subsampling, a modest learning rate, and CV RMSE."
    },
    {
        "filename": "IT25101463_LightGBM_Regressor.ipynb", "member": "IT25101463",
        "name": "LightGBM Regressor", "slug": "IT25101463_LightGBM",
        "import": "from lightgbm import LGBMRegressor",
        "model": 'LGBMRegressor(random_state=RANDOM_STATE, n_jobs=1, verbosity=-1)',
        "grid": '{"model__n_estimators": [80, 140], "model__num_leaves": [7, 15], "model__max_depth": [4], "model__learning_rate": [0.05], "model__min_child_samples": [20]}',
        "suitability": "LightGBM is efficient for tabular regression and can represent nonlinear predictor relationships.",
        "risk": "Too many leaves can partition a small dataset into overly specific groups.",
        "control": "Restrict leaves and depth and compare training and CV errors."
    },
]


common_imports = r'''
from pathlib import Path
import json
import os
import warnings

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
warnings.filterwarnings("ignore")

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import GridSearchCV, StratifiedKFold, KFold
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix,
    mean_absolute_error, mean_squared_error, r2_score
)
from sklearn.pipeline import Pipeline as SkPipeline
from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.over_sampling import SMOTE

sns.set_theme(style="whitegrid", context="notebook")
ROOT = Path.cwd()
OUTPUTS = ROOT / "results" / "outputs"
RESULTS = ROOT / "results" / "model_results"
CLASS_PLOTS = ROOT / "results" / "model_visualizations" / "classification"
REG_PLOTS = ROOT / "results" / "model_visualizations" / "regression"
MODELS = ROOT / "results" / "saved_models"
for folder in [RESULTS, CLASS_PLOTS, REG_PLOTS, MODELS]:
    folder.mkdir(parents=True, exist_ok=True)
RANDOM_STATE = 42
'''


def classification_notebook(spec):
    return [
        md(f'''
        # {spec['member']} - {spec['name']} Classification

        **Stage:** 8 - Individual model implementation  
        **Primary metric:** Macro F1  
        **Validation:** Five-fold stratified cross-validation on training data only

        ## Suitability

        {spec['suitability']}

        ## Overfitting concern

        {spec['risk']} {spec['control']}

        This notebook compares four understandable parameter variants under both no-SMOTE and
        fold-safe SMOTE conditions. It selects a configuration using training CV only, then performs
        one final evaluation for full/full, realistic/realistic, and full/realistic input mismatch.
        '''),
        code(common_imports + "\n" + spec["import"]),
        code(r'''
        feature_sets = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))
        predictors = feature_sets["classification_predictors"]
        numeric = [c for c in predictors if c != "gender"]

        train_full = pd.read_csv(OUTPUTS / "train_full_precision.csv")
        test_full = pd.read_csv(OUTPUTS / "test_full_precision.csv")
        train_realistic = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
        test_realistic = pd.read_csv(OUTPUTS / "test_realistic_precision.csv")

        class_mapping = {"Low": 0, "Medium": 1, "High": 2}
        inverse_mapping = {value: key for key, value in class_mapping.items()}

        assert train_full["row_id"].equals(train_realistic["row_id"])
        assert test_full["row_id"].equals(test_realistic["row_id"])
        assert train_full["risk_level"].equals(train_realistic["risk_level"])
        assert set(predictors).isdisjoint({"risk_level", "burnout_score", "row_id"})
        print("Training rows:", len(train_full), train_full["risk_level"].value_counts().to_dict())
        print("Final test rows:", len(test_full), test_full["risk_level"].value_counts().to_dict())
        '''),
        md('''
        ## Leakage-safe pipeline

        Scaling, gender encoding, and optional SMOTE are inside the pipeline passed to
        GridSearchCV. Therefore, every validation fold remains unseen by these steps.
        '''),
        code(f'''
        def make_preprocessor():
            return ColumnTransformer([
                ("numeric", StandardScaler(), numeric),
                ("gender", OneHotEncoder(
                    categories=[["Female", "Male", "Other"]],
                    handle_unknown="ignore", sparse_output=False
                ), ["gender"]),
            ], verbose_feature_names_out=False)

        base_model = {spec['model']}
        model_grid = {spec['grid']}
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
        scoring = {{
            "macro_f1": "f1_macro", "weighted_f1": "f1_weighted",
            "accuracy": "accuracy", "macro_recall": "recall_macro"
        }}
        print("Parameter variants per balancing condition:", int(np.prod([len(v) for v in model_grid.values()])))
        '''),
        code(r'''
        def tune_condition(label, frame):
            pipeline = ImbPipeline([
                ("preprocess", make_preprocessor()),
                ("smote", "passthrough"),
                ("model", clone(base_model)),
            ])
            grid = dict(model_grid)
            grid["smote"] = ["passthrough", SMOTE(random_state=RANDOM_STATE, k_neighbors=5)]
            search = GridSearchCV(
                pipeline, grid, cv=cv, scoring=scoring, refit="macro_f1",
                return_train_score=True, n_jobs=1
            )
            search.fit(frame[predictors], frame["risk_level"].map(class_mapping))
            table = pd.DataFrame(search.cv_results_)
            table.insert(0, "precision_condition", label)
            best = table.iloc[search.best_index_]
            summary = {
                "precision_condition": label,
                "best_cv_macro_f1": search.best_score_,
                "best_train_macro_f1": best["mean_train_macro_f1"],
                "train_cv_gap": best["mean_train_macro_f1"] - search.best_score_,
                "cv_accuracy": best["mean_test_accuracy"],
                "cv_macro_recall": best["mean_test_macro_recall"],
                "cv_weighted_f1": best["mean_test_weighted_f1"],
                "smote_selected": str(search.best_params_["smote"]) != "passthrough",
                "best_parameters": str(search.best_params_),
            }
            return search.best_estimator_, table, summary

        best_models, tuning_tables, selection_rows = {}, [], []
        for label, frame in [("full", train_full), ("realistic", train_realistic)]:
            model, table, summary = tune_condition(label, frame)
            best_models[label] = model
            tuning_tables.append(table)
            selection_rows.append(summary)
            print(label, summary)

        tuning_results = pd.concat(tuning_tables, ignore_index=True)
        selection_summary = pd.DataFrame(selection_rows)
        display(selection_summary)
        '''),
        md('''
        ## Final test evaluation

        The final test rows are used only after both precision-specific configurations have been
        selected using CV. The mismatch condition deliberately applies the full-precision model to
        realistically rounded test inputs.
        '''),
        code(r'''
        conditions = {
            "full_to_full": (best_models["full"], test_full),
            "realistic_to_realistic": (best_models["realistic"], test_realistic),
            "full_to_realistic": (best_models["full"], test_realistic),
        }
        metric_rows, reports, predictions = [], {}, []
        for condition, (model, frame) in conditions.items():
            y_true = frame["risk_level"].map(class_mapping)
            y_pred = model.predict(frame[predictors])
            metric_rows.append({
                "condition": condition,
                "accuracy": accuracy_score(y_true, y_pred),
                "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
                "macro_precision": precision_score(y_true, y_pred, average="macro", zero_division=0),
                "macro_recall": recall_score(y_true, y_pred, average="macro", zero_division=0),
                "macro_f1": f1_score(y_true, y_pred, average="macro", zero_division=0),
                "weighted_f1": f1_score(y_true, y_pred, average="weighted", zero_division=0),
            })
            reports[condition] = pd.DataFrame(classification_report(
                y_true, y_pred, labels=[0, 1, 2], target_names=["Low", "Medium", "High"],
                output_dict=True, zero_division=0
            )).T
            predictions.append(pd.DataFrame({
                "row_id": frame["row_id"], "condition": condition,
                "actual": y_true.map(inverse_mapping),
                "predicted": pd.Series(y_pred).map(inverse_mapping).to_numpy()
            }))
        final_metrics = pd.DataFrame(metric_rows)
        final_predictions = pd.concat(predictions, ignore_index=True)
        display(final_metrics)
        for condition, report in reports.items():
            print("\n", condition)
            display(report)
        '''),
        code(f'''
        prefix = "{spec['slug']}"
        tuning_results.to_csv(RESULTS / f"{{prefix}}_classification_tuning.csv", index=False)
        selection_summary.to_csv(RESULTS / f"{{prefix}}_classification_cv_summary.csv", index=False)
        final_metrics.to_csv(RESULTS / f"{{prefix}}_classification_test_metrics.csv", index=False)
        final_predictions.to_csv(RESULTS / f"{{prefix}}_classification_predictions.csv", index=False)
        for condition, report in reports.items():
            report.to_csv(RESULTS / f"{{prefix}}_{{condition}}_class_report.csv")

        joblib.dump(best_models["full"], MODELS / f"{{prefix}}_classification_full.joblib")
        joblib.dump(best_models["realistic"], MODELS / f"{{prefix}}_classification_realistic.joblib")
        print("Saved model results and fitted pipelines.")
        '''),
        code(f'''
        fig, axes = plt.subplots(1, 3, figsize=(15, 4.3))
        for ax, (condition, (model, frame)) in zip(axes, conditions.items()):
            y_pred = model.predict(frame[predictors])
            y_true = frame["risk_level"].map(class_mapping)
            matrix = confusion_matrix(y_true, y_pred, labels=[0, 1, 2])
            sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax,
                        xticklabels=["Low", "Medium", "High"], yticklabels=["Low", "Medium", "High"])
            ax.set(title=condition.replace("_", " "), xlabel="Predicted", ylabel="Actual")
        fig.suptitle("{spec['name']} - final confusion matrices", fontsize=15)
        fig.tight_layout()
        fig.savefig(CLASS_PLOTS / f"{{prefix}}_confusion_matrices.png", dpi=150)
        plt.show()

        fig, ax = plt.subplots(figsize=(7, 4.5))
        positions = np.arange(len(selection_summary))
        ax.bar(positions - 0.18, selection_summary["best_train_macro_f1"], 0.36, label="Train CV score")
        ax.bar(positions + 0.18, selection_summary["best_cv_macro_f1"], 0.36, label="Validation CV score")
        ax.set_xticks(positions, selection_summary["precision_condition"])
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Macro F1")
        ax.set_title("{spec['name']} - overfitting check")
        ax.legend()
        fig.tight_layout()
        fig.savefig(CLASS_PLOTS / f"{{prefix}}_train_vs_cv.png", dpi=150)
        plt.show()
        '''),
        code(r'''
        def gap_label(value):
            if value > 0.15:
                return "clear overfitting"
            if value > 0.08:
                return "moderate overfitting"
            return "limited train-validation gap"

        interpretation = selection_summary[["precision_condition", "train_cv_gap"]].copy()
        interpretation["interpretation"] = interpretation["train_cv_gap"].map(gap_label)
        display(interpretation)
        high_f1 = {
            condition: float(report.loc["High", "f1-score"])
            for condition, report in reports.items()
        }
        print("High-risk F1 by condition:", high_f1)
        print("Caution: the test set has only five High-risk rows, so one prediction changes this result substantially.")
        '''),
        md(f'''
        ## Limitations and viva summary

        - **Why this model?** {spec['suitability']}
        - **How was overfitting controlled?** {spec['control']}
        - **Why macro F1?** Each class contributes equally despite the severe imbalance.
        - **Why compare SMOTE and no SMOTE?** Balancing is retained only when training CV supports it.
        - **Why not trust accuracy alone?** Low risk represents more than three quarters of the data.
        - **Main limitation:** only 19 real High-risk training rows and five High-risk test rows exist.
        - **Correct conclusion:** discuss the observed trade-offs and uncertainty; do not claim clinical readiness.
        ''')
    ]


def regression_notebook(spec):
    return [
        md(f'''
        # {spec['member']} - {spec['name']}

        **Stage:** 8 - Individual model implementation  
        **Primary metric:** RMSE  
        **Validation:** Five-fold shuffled K-fold CV on training data only

        ## Suitability

        {spec['suitability']}

        ## Overfitting concern

        {spec['risk']} {spec['control']}

        Four understandable parameter combinations are compared for full and realistic input
        precision. Selection uses CV only; final test evaluation occurs afterward.
        '''),
        code(common_imports + "\n" + spec["import"]),
        code(r'''
        feature_sets = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))
        predictors = feature_sets["regression_predictors"]
        numeric = [c for c in predictors if c != "gender"]

        train_full = pd.read_csv(OUTPUTS / "train_full_precision.csv")
        test_full = pd.read_csv(OUTPUTS / "test_full_precision.csv")
        train_realistic = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
        test_realistic = pd.read_csv(OUTPUTS / "test_realistic_precision.csv")

        assert train_full["row_id"].equals(train_realistic["row_id"])
        assert test_full["row_id"].equals(test_realistic["row_id"])
        assert np.allclose(train_full["burnout_score"], train_realistic["burnout_score"])
        assert set(predictors).isdisjoint({"risk_level", "burnout_score", "row_id"})
        print("Training rows:", len(train_full), "Test rows:", len(test_full))
        print("Training target range:", train_full["burnout_score"].min(), train_full["burnout_score"].max())
        '''),
        md('''
        ## Leakage-safe pipeline

        Encoding and scaling are fitted inside every CV training fold. Although tree models do not
        require scaling, the same transparent preprocessor is retained for fair input handling.
        '''),
        code(f'''
        def make_preprocessor():
            return ColumnTransformer([
                ("numeric", StandardScaler(), numeric),
                ("gender", OneHotEncoder(
                    categories=[["Female", "Male", "Other"]],
                    handle_unknown="ignore", sparse_output=False
                ), ["gender"]),
            ], verbose_feature_names_out=False)

        base_model = {spec['model']}
        model_grid = {spec['grid']}
        cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
        scoring = {{"rmse": "neg_root_mean_squared_error", "mae": "neg_mean_absolute_error", "r2": "r2"}}
        print("Parameter combinations:", int(np.prod([len(v) for v in model_grid.values()])))
        '''),
        code(r'''
        def tune_condition(label, frame):
            pipeline = SkPipeline([
                ("preprocess", make_preprocessor()),
                ("model", clone(base_model)),
            ])
            search = GridSearchCV(
                pipeline, model_grid, cv=cv, scoring=scoring, refit="rmse",
                return_train_score=True, n_jobs=1
            )
            search.fit(frame[predictors], frame["burnout_score"])
            table = pd.DataFrame(search.cv_results_)
            table.insert(0, "precision_condition", label)
            best = table.iloc[search.best_index_]
            summary = {
                "precision_condition": label,
                "best_cv_rmse": -search.best_score_,
                "best_train_rmse": -best["mean_train_rmse"],
                "rmse_gap": (-search.best_score_) - (-best["mean_train_rmse"]),
                "cv_mae": -best["mean_test_mae"],
                "cv_r2": best["mean_test_r2"],
                "train_r2": best["mean_train_r2"],
                "r2_gap": best["mean_train_r2"] - best["mean_test_r2"],
                "best_parameters": str(search.best_params_),
            }
            return search.best_estimator_, table, summary

        best_models, tuning_tables, selection_rows = {}, [], []
        for label, frame in [("full", train_full), ("realistic", train_realistic)]:
            model, table, summary = tune_condition(label, frame)
            best_models[label] = model
            tuning_tables.append(table)
            selection_rows.append(summary)
            print(label, summary)

        tuning_results = pd.concat(tuning_tables, ignore_index=True)
        selection_summary = pd.DataFrame(selection_rows)
        display(selection_summary)
        '''),
        md('''
        ## Final test evaluation

        MAE gives the average absolute error, RMSE penalizes large mistakes more strongly, and R-squared
        measures explained variation. All three are interpreted together.
        '''),
        code(r'''
        conditions = {
            "full_to_full": (best_models["full"], test_full),
            "realistic_to_realistic": (best_models["realistic"], test_realistic),
            "full_to_realistic": (best_models["full"], test_realistic),
        }
        metric_rows, predictions = [], []
        for condition, (model, frame) in conditions.items():
            y_true = frame["burnout_score"]
            y_pred = model.predict(frame[predictors])
            metric_rows.append({
                "condition": condition,
                "mae": mean_absolute_error(y_true, y_pred),
                "mse": mean_squared_error(y_true, y_pred),
                "rmse": mean_squared_error(y_true, y_pred) ** 0.5,
                "r2": r2_score(y_true, y_pred),
            })
            predictions.append(pd.DataFrame({
                "row_id": frame["row_id"], "condition": condition,
                "actual": y_true, "predicted": y_pred,
                "residual": y_true - y_pred,
            }))
        final_metrics = pd.DataFrame(metric_rows)
        final_predictions = pd.concat(predictions, ignore_index=True)
        display(final_metrics)
        '''),
        code(f'''
        prefix = "{spec['slug']}"
        tuning_results.to_csv(RESULTS / f"{{prefix}}_regression_tuning.csv", index=False)
        selection_summary.to_csv(RESULTS / f"{{prefix}}_regression_cv_summary.csv", index=False)
        final_metrics.to_csv(RESULTS / f"{{prefix}}_regression_test_metrics.csv", index=False)
        final_predictions.to_csv(RESULTS / f"{{prefix}}_regression_predictions.csv", index=False)
        joblib.dump(best_models["full"], MODELS / f"{{prefix}}_regression_full.joblib")
        joblib.dump(best_models["realistic"], MODELS / f"{{prefix}}_regression_realistic.joblib")
        print("Saved model results and fitted pipelines.")
        '''),
        code(f'''
        fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
        for ax, condition in zip(axes, conditions):
            subset = final_predictions[final_predictions["condition"] == condition]
            ax.scatter(subset["actual"], subset["predicted"], alpha=0.55, s=22)
            limits = [min(subset["actual"].min(), subset["predicted"].min()),
                      max(subset["actual"].max(), subset["predicted"].max())]
            ax.plot(limits, limits, "--", color="black", linewidth=1)
            ax.set(title=condition.replace("_", " "), xlabel="Actual", ylabel="Predicted")
        fig.suptitle("{spec['name']} - actual versus predicted", fontsize=15)
        fig.tight_layout()
        fig.savefig(REG_PLOTS / f"{{prefix}}_actual_vs_predicted.png", dpi=150)
        plt.show()

        fig, ax = plt.subplots(figsize=(7, 4.5))
        positions = np.arange(len(selection_summary))
        ax.bar(positions - 0.18, selection_summary["best_train_rmse"], 0.36, label="Train RMSE")
        ax.bar(positions + 0.18, selection_summary["best_cv_rmse"], 0.36, label="Validation RMSE")
        ax.set_xticks(positions, selection_summary["precision_condition"])
        ax.set_ylabel("RMSE (lower is better)")
        ax.set_title("{spec['name']} - overfitting check")
        ax.legend()
        fig.tight_layout()
        fig.savefig(REG_PLOTS / f"{{prefix}}_train_vs_cv.png", dpi=150)
        plt.show()
        '''),
        code(r'''
        def gap_label(value):
            if value > 0.15:
                return "clear overfitting"
            if value > 0.08:
                return "moderate overfitting"
            return "limited train-validation gap"

        interpretation = selection_summary[["precision_condition", "r2_gap", "rmse_gap"]].copy()
        interpretation["interpretation"] = interpretation["r2_gap"].map(gap_label)
        display(interpretation)
        print("A performance decrease in full-to-realistic indicates sensitivity to user-input precision.")
        '''),
        md(f'''
        ## Limitations and viva summary

        - **Why this model?** {spec['suitability']}
        - **How was overfitting controlled?** {spec['control']}
        - **Why RMSE?** It gives additional weight to large burnout-score errors.
        - **Why also report MAE and R-squared?** One metric cannot describe every aspect of error.
        - **Why test full-to-realistic?** It reveals whether unrealistic precision creates a fragile model.
        - **Main limitation:** the assigned dataset is small and appears constructed from strongly related burnout variables.
        - **Correct conclusion:** explain the training-CV gap and precision sensitivity rather than claiming the model is universally accurate.
        ''')
    ]


all_paths = []
for spec in classification_specs:
    path = CLASS_DIR / spec["filename"]
    write_notebook(path, classification_notebook(spec))
    all_paths.append(path)
    print("Wrote", path.name)

for spec in regression_specs:
    path = REG_DIR / spec["filename"]
    write_notebook(path, regression_notebook(spec))
    all_paths.append(path)
    print("Wrote", path.name)


for path in all_paths:
    print("Executing", path.name, flush=True)
    nb = nbf.read(path, as_version=4)
    client = NotebookClient(
        nb, timeout=1800, kernel_name="python3",
        resources={"metadata": {"path": str(ROOT)}}, allow_errors=False,
    )
    client.execute()
    nbf.write(nb, path)
    print("Completed", path.name, flush=True)


print("All Stage 8 model notebooks generated and executed successfully.", flush=True)
