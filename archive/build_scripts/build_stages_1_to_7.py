from __future__ import annotations

from pathlib import Path
import json
import textwrap

import nbformat as nbf
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"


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


common_setup = r'''
from pathlib import Path
import json
import hashlib
import os
import warnings

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook")

ROOT = Path.cwd()
DATA_RAW = ROOT / "data" / "raw"
OUTPUTS = ROOT / "results" / "outputs"
LOGS = ROOT / "results" / "logs"
EDA = ROOT / "results" / "eda_visualizations"
for folder in [OUTPUTS, LOGS, EDA]:
    folder.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
'''


# ---------------------------------------------------------------------------
# Stage 1
# ---------------------------------------------------------------------------
stage1 = [
    md(r'''
    # IT25100604 - Data Cleaning and Dataset Audit

    **Stage:** 1 of 7  
    **Member responsibility:** Data cleaning and initial validation  
    **Input:** `data/raw/student_burnout_sample_2000.csv`

    ## Why this stage is needed

    A model should not be built until we know whether the assigned data contain missing values,
    duplicate observations, invalid ranges, inconsistent labels, or derived target information.
    This notebook deliberately does **not** round, encode, scale, balance, or train a model.

    ## Questions answered

    1. Are the shape and data types correct?
    2. Are missing values, duplicates, impossible values, or inconsistent categories present?
    3. Which columns are direct measurements, derived groups, composites, or targets?
    4. What precision would a real user reasonably enter later?
    '''),
    code(common_setup),
    code(r'''
    raw_path = DATA_RAW / "student_burnout_sample_2000.csv"
    df_raw = pd.read_csv(raw_path)
    df = df_raw.copy()
    df.insert(0, "row_id", [f"SB{i:04d}" for i in range(1, len(df) + 1)])

    print("Raw shape:", df_raw.shape)
    print("Working shape with stable row_id:", df.shape)
    display(df.head())
    '''),
    md(r'''
    ## Structural quality checks

    The checks below are explicit so that the same assertions can later be repeated by the
    integrated group pipeline.
    '''),
    code(r'''
    expected_columns = [
        "age", "gender", "academic_year", "study_hours_per_day", "exam_pressure",
        "academic_performance", "stress_level", "anxiety_score", "depression_score",
        "sleep_hours", "physical_activity", "social_support", "screen_time",
        "internet_usage", "financial_stress", "family_expectation", "burnout_score",
        "mental_health_index", "risk_level", "dropout_risk", "stress_group",
        "support_group", "age_group"
    ]
    assert df_raw.columns.tolist() == expected_columns
    assert df_raw.shape == (2000, 23)
    assert df["row_id"].is_unique

    quality = pd.DataFrame({
        "dtype": df_raw.dtypes.astype(str),
        "missing": df_raw.isna().sum(),
        "unique_values": df_raw.nunique(dropna=False),
    })
    print("Missing cells:", int(df_raw.isna().sum().sum()))
    print("Duplicate rows:", int(df_raw.duplicated().sum()))
    display(quality)
    '''),
    code(r'''
    categorical_columns = ["gender", "risk_level", "stress_group", "support_group", "age_group"]
    for column in categorical_columns:
        print(f"\n{column}: {df[column].value_counts(dropna=False).to_dict()}")

    allowed = {
        "gender": {"Female", "Male", "Other"},
        "risk_level": {"Low", "Medium", "High"},
        "stress_group": {"Low (0-3)", "Medium (4-7)", "High (8-10)"},
        "support_group": {"Low (0-3)", "Medium (4-7)", "High (8-10)"},
        "age_group": {"<20", "21-23", ">23"},
    }
    for column, values in allowed.items():
        assert set(df[column].unique()) == values
    print("\nAll categorical labels are consistent.")
    '''),
    md(r'''
    ## Numerical ranges and domain checks

    Statistical rarity is not the same as an invalid value. These checks use broad, explainable
    real-world domains. Detailed IQR analysis is left for the outlier notebook.
    '''),
    code(r'''
    numeric_summary = df_raw.select_dtypes(include=np.number).describe().T
    display(numeric_summary[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]])

    domain_rules = {
        "age": (15, 100), "academic_year": (1, 4), "study_hours_per_day": (0, 24),
        "exam_pressure": (0, 10), "academic_performance": (0, 100),
        "stress_level": (0, 10), "anxiety_score": (0, 10), "depression_score": (0, 10),
        "sleep_hours": (0, 24), "physical_activity": (0, 24), "social_support": (0, 10),
        "screen_time": (0, 24), "internet_usage": (0, 24), "financial_stress": (0, 10),
        "family_expectation": (0, 10), "burnout_score": (0, 10),
        "mental_health_index": (0, 10), "dropout_risk": (0, 10),
    }
    domain_rows = []
    for column, (lower, upper) in domain_rules.items():
        invalid = ~df[column].between(lower, upper, inclusive="both")
        domain_rows.append({
            "column": column, "valid_min": lower, "valid_max": upper,
            "observed_min": df[column].min(), "observed_max": df[column].max(),
            "invalid_count": int(invalid.sum())
        })
    domain_report = pd.DataFrame(domain_rows)
    display(domain_report)
    assert domain_report["invalid_count"].sum() == 0
    '''),
    md(r'''
    ## Derived-variable checks

    `risk_level` is not an independent label: it is exactly generated from `burnout_score` using
    score thresholds. The grouped columns also repeat information already available in continuous
    columns. These facts are documented now and handled during feature selection rather than
    silently removed during cleaning.
    '''),
    code(r'''
    expected_risk = pd.cut(
        df["burnout_score"], [-np.inf, 3, 6, np.inf],
        labels=["Low", "Medium", "High"], right=False
    ).astype(str)
    expected_stress = pd.cut(
        df["stress_level"], [-np.inf, 3, 7, np.inf],
        labels=["Low (0-3)", "Medium (4-7)", "High (8-10)"], right=True
    ).astype(str)
    expected_support = pd.cut(
        df["social_support"], [-np.inf, 3, 7, np.inf],
        labels=["Low (0-3)", "Medium (4-7)", "High (8-10)"], right=True
    ).astype(str)
    expected_age = pd.cut(
        df["age"], [-np.inf, 20, 23, np.inf],
        labels=["<20", "21-23", ">23"], right=True
    ).astype(str)

    derived_checks = pd.DataFrame({
        "derived_column": ["risk_level", "stress_group", "support_group", "age_group"],
        "source_column": ["burnout_score", "stress_level", "social_support", "age"],
        "relationship": ["exact", "overlapping but not exact", "exact", "exact"],
        "simple_rule_mismatches": [
            int((expected_risk != df["risk_level"]).sum()),
            int((expected_stress != df["stress_group"]).sum()),
            int((expected_support != df["support_group"]).sum()),
            int((expected_age != df["age_group"]).sum()),
        ]
    })
    display(derived_checks)
    assert derived_checks.loc[derived_checks["derived_column"].isin(["risk_level", "support_group", "age_group"]), "simple_rule_mismatches"].sum() == 0
    assert derived_checks.loc[derived_checks["derived_column"] == "stress_group", "simple_rule_mismatches"].iloc[0] == 756
    print("stress_group is not an exact thresholded copy of stress_level; its labels overlap across the continuous values.")
    print("Note: the '<20' age-group label includes age 20, so the label is slightly misleading.")
    '''),
    md(r'''
    ## Data dictionary and proposed input precision

    Precision is proposed from how a future form would collect each predictor. These are not
    selected by looking at model scores. The target variables are not rounded as user inputs.
    '''),
    code(r'''
    descriptions = {
        "age": "Student age in years", "gender": "Self-reported gender category",
        "academic_year": "Current academic year from 1 to 4",
        "study_hours_per_day": "Daily study time in hours", "exam_pressure": "Exam-pressure rating",
        "academic_performance": "Academic performance score out of 100",
        "stress_level": "Stress rating", "anxiety_score": "Anxiety rating",
        "depression_score": "Depression rating", "sleep_hours": "Daily sleep hours",
        "physical_activity": "Daily physical-activity hours", "social_support": "Social-support rating",
        "screen_time": "Daily screen time in hours", "internet_usage": "Daily internet use in hours",
        "financial_stress": "Financial-stress rating", "family_expectation": "Family-expectation rating",
        "burnout_score": "Continuous regression target", "mental_health_index": "Composite mental-health measure",
        "risk_level": "Classification target derived from burnout_score",
        "dropout_risk": "Outcome/proxy-like dropout-risk measure", "stress_group": "Grouped stress category with overlap across stress_level values",
        "support_group": "Group derived from social_support", "age_group": "Group derived from age",
    }
    precision = {
        "age": "integer", "gender": "category", "academic_year": "integer",
        "study_hours_per_day": "0.5 hour", "exam_pressure": "integer rating",
        "academic_performance": "0.1 point", "stress_level": "integer rating",
        "anxiety_score": "integer rating", "depression_score": "integer rating",
        "sleep_hours": "0.5 hour", "physical_activity": "0.5 hour",
        "social_support": "integer rating", "screen_time": "0.5 hour",
        "internet_usage": "0.5 hour", "financial_stress": "integer rating",
        "family_expectation": "integer rating", "burnout_score": "target - do not round for user input",
        "mental_health_index": "derived - exclude", "risk_level": "target label",
        "dropout_risk": "proxy/outcome - exclude", "stress_group": "derived - exclude",
        "support_group": "derived - exclude", "age_group": "derived - exclude",
    }
    role = {column: "candidate predictor" for column in expected_columns}
    role.update({"burnout_score": "regression target", "risk_level": "classification target",
                 "mental_health_index": "composite", "dropout_risk": "proxy/outcome",
                 "stress_group": "overlapping grouped measure", "support_group": "derived", "age_group": "derived"})

    dictionary_rows = []
    for column in expected_columns:
        numeric = pd.api.types.is_numeric_dtype(df[column])
        dictionary_rows.append({
            "column": column, "description": descriptions[column], "role": role[column],
            "dtype": str(df[column].dtype), "missing": int(df[column].isna().sum()),
            "unique_values": int(df[column].nunique()),
            "observed_min": float(df[column].min()) if numeric else "",
            "observed_max": float(df[column].max()) if numeric else "",
            "proposed_real_world_precision": precision[column],
        })
    data_dictionary = pd.DataFrame(dictionary_rows)
    data_dictionary.to_csv(OUTPUTS / "data_dictionary.csv", index=False)
    display(data_dictionary)
    '''),
    md(r'''
    ## EDA visualization and interpretation

    The High-risk class is extremely rare. Accuracy alone would therefore be misleading during
    classification evaluation.
    '''),
    code(r'''
    order = ["Low", "Medium", "High"]
    counts = df["risk_level"].value_counts().reindex(order)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.barplot(x=counts.index, y=counts.values, ax=ax, palette="Blues_d")
    for i, value in enumerate(counts.values):
        ax.text(i, value + 20, f"{value}\n({value/len(df):.1%})", ha="center")
    ax.set(title="Risk-level distribution", xlabel="Risk level", ylabel="Number of students")
    ax.set_ylim(0, counts.max() * 1.14)
    fig.tight_layout()
    fig.savefig(EDA / "stage1_target_distribution.png", dpi=160)
    plt.show()
    print("Interpretation: High risk has only", counts["High"], "rows, so per-class recall and macro F1 are essential.")
    '''),
    md(r'''
    ## Cleaning decision and outputs

    No rows or values are changed because no missing values, duplicates, inconsistent labels, or
    impossible domain values were found. A stable `row_id` is added for traceable splitting.
    '''),
    code(r'''
    clean_path = OUTPUTS / "student_burnout_clean.csv"
    df.to_csv(clean_path, index=False)
    log = f"""# Stage 1 - Data Cleaning Decisions

- Raw shape: {df_raw.shape}
- Missing cells: {int(df_raw.isna().sum().sum())}
- Duplicate rows: {int(df_raw.duplicated().sum())}
- Invalid domain values: {int(domain_report['invalid_count'].sum())}
- Rows removed: 0
- Values imputed: 0
- Stable row IDs added: yes
- `risk_level` threshold mismatches: {int((expected_risk != df['risk_level']).sum())}
- Decision: retain all 2,000 observations and defer statistical outlier review to Stage 2.
"""
    (LOGS / "stage1_data_cleaning_decisions.md").write_text(log, encoding="utf-8")
    print("Saved:", clean_path)
    print("Saved:", OUTPUTS / "data_dictionary.csv")
    print("Saved:", EDA / "stage1_target_distribution.png")
    '''),
    md(r'''
    ## Viva summary

    - **Why was cleaning needed?** To verify data quality before transformations or modelling.
    - **Why were no rows removed?** Every value passed the documented domain checks; rarity alone
      is not proof of an error.
    - **Main finding:** `risk_level` is exactly derived from `burnout_score`, and the High class is
      extremely rare.
    - **Next stage:** investigate statistical outliers without automatically deleting them.
    ''')
]


# ---------------------------------------------------------------------------
# Stage 2
# ---------------------------------------------------------------------------
stage2 = [
    md(r'''
    # IT25100885 - Outlier Analysis and Treatment

    **Stage:** 2 of 7  
    **Input:** `results/outputs/student_burnout_clean.csv`

    ## Purpose

    IQR flags identify unusual observations, not necessarily errors. This notebook combines IQR
    counts with broad domain validity and retains plausible student responses.
    '''),
    code(common_setup),
    code(r'''
    df = pd.read_csv(OUTPUTS / "student_burnout_clean.csv")
    numeric_columns = [c for c in df.select_dtypes(include=np.number).columns if c != "row_id"]
    print("Input shape:", df.shape)
    display(df.head())
    '''),
    code(r'''
    rows = []
    for column in numeric_columns:
        q1, q3 = df[column].quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = (df[column] < lower) | (df[column] > upper)
        rows.append({
            "column": column, "q1": q1, "q3": q3, "iqr": iqr,
            "lower_bound": lower, "upper_bound": upper,
            "iqr_flagged_rows": int(mask.sum()),
            "observed_min": df[column].min(), "observed_max": df[column].max(),
        })
    outlier_summary = pd.DataFrame(rows)
    outlier_summary.to_csv(OUTPUTS / "outlier_summary.csv", index=False)
    display(outlier_summary.sort_values("iqr_flagged_rows", ascending=False))
    '''),
    md(r'''
    ## Domain validity

    Hours are checked against 0-24, survey ratings and burnout-related scores against 0-10,
    academic performance against 0-100, and academic year against 1-4. All IQR-flagged values
    remain within these broad valid domains.
    '''),
    code(r'''
    domain_rules = {
        "age": (15, 100), "academic_year": (1, 4), "study_hours_per_day": (0, 24),
        "exam_pressure": (0, 10), "academic_performance": (0, 100), "stress_level": (0, 10),
        "anxiety_score": (0, 10), "depression_score": (0, 10), "sleep_hours": (0, 24),
        "physical_activity": (0, 24), "social_support": (0, 10), "screen_time": (0, 24),
        "internet_usage": (0, 24), "financial_stress": (0, 10), "family_expectation": (0, 10),
        "burnout_score": (0, 10), "mental_health_index": (0, 10), "dropout_risk": (0, 10),
    }
    invalid_rows = []
    for column, (lower, upper) in domain_rules.items():
        invalid_rows.append({"column": column, "invalid_count": int((~df[column].between(lower, upper)).sum())})
    invalid_report = pd.DataFrame(invalid_rows)
    display(invalid_report)
    assert invalid_report["invalid_count"].sum() == 0
    '''),
    md(r'''
    ## Visualization and interpretation

    The boxplots show that a few observations are far from the central 50%, especially for
    burnout-related measures. They are still plausible and may represent exactly the students the
    system is intended to identify. Removing them would weaken the already tiny High-risk class.
    '''),
    code(r'''
    plot_columns = [c for c in numeric_columns if c not in ["age", "academic_year"]]
    fig, axes = plt.subplots(4, 4, figsize=(16, 13))
    axes = axes.flatten()
    for ax, column in zip(axes, plot_columns):
        sns.boxplot(x=df[column], ax=ax, color="#6baed6")
        ax.set_title(column.replace("_", " "))
    for ax in axes[len(plot_columns):]:
        ax.axis("off")
    fig.suptitle("Stage 2 - IQR outlier review", fontsize=16, y=1.01)
    fig.tight_layout()
    fig.savefig(EDA / "stage2_outlier_boxplots.png", dpi=150, bbox_inches="tight")
    plt.show()
    '''),
    code(r'''
    reviewed_path = OUTPUTS / "student_burnout_outlier_reviewed.csv"
    df.to_csv(reviewed_path, index=False)
    flagged_total = int(outlier_summary["iqr_flagged_rows"].sum())
    log = f"""# Stage 2 - Outlier Treatment Decisions

- Method: 1.5 x IQR flagging plus real-world domain validation.
- Total column-level IQR flags: {flagged_total} (one row can be flagged in multiple columns).
- Impossible-domain values: 0.
- Rows removed: 0.
- Values capped: 0.
- Reason: flagged observations remain plausible and rare burnout cases are important to retain.
"""
    (LOGS / "stage2_outlier_decisions.md").write_text(log, encoding="utf-8")
    assert len(pd.read_csv(reviewed_path)) == 2000
    print("Saved unchanged reviewed data:", reviewed_path)
    '''),
    md(r'''
    ## Viva summary

    - **Why use IQR?** It is a simple distribution-based way to identify observations for review.
    - **Why not delete them?** IQR does not prove a value is incorrect, and all values remain in
      plausible domains.
    - **Risk of deletion:** removing rare severe cases could bias the system toward Low risk.
    ''')
]


# ---------------------------------------------------------------------------
# Stage 3
# ---------------------------------------------------------------------------
stage3 = [
    md(r'''
    # IT25101235 - Feature Engineering and Feature Selection

    **Stage:** 3 of 7  
    **Input:** `results/outputs/student_burnout_outlier_reviewed.csv`

    ## Purpose

    Select a small, understandable predictor set while removing target leakage, duplicate grouped
    variables, strongly redundant measurements, identifiers, and outcome-like proxies.
    '''),
    code(common_setup),
    code(r'''
    df = pd.read_csv(OUTPUTS / "student_burnout_outlier_reviewed.csv")
    print("Input shape:", df.shape)
    '''),
    md(r'''
    ## Leakage and derived-variable evidence
    '''),
    code(r'''
    risk_from_score = pd.cut(
        df["burnout_score"], [-np.inf, 3, 6, np.inf],
        labels=["Low", "Medium", "High"], right=False
    ).astype(str)
    exact_risk_matches = int((risk_from_score == df["risk_level"]).sum())
    print(f"risk_level reproduced from burnout_score: {exact_risk_matches}/{len(df)} rows")

    numeric_corr = df.select_dtypes(include=np.number).drop(columns=["row_id"], errors="ignore").corr()
    strongest = (
        numeric_corr.where(np.triu(np.ones(numeric_corr.shape), k=1).astype(bool))
        .stack().abs().sort_values(ascending=False).head(12)
    )
    display(strongest.rename("absolute_correlation").to_frame())
    '''),
    code(r'''
    fig, ax = plt.subplots(figsize=(13, 10))
    sns.heatmap(numeric_corr, cmap="coolwarm", center=0, vmin=-1, vmax=1, ax=ax)
    ax.set_title("Numerical feature correlation matrix")
    fig.tight_layout()
    fig.savefig(EDA / "stage3_feature_correlation_heatmap.png", dpi=150)
    plt.show()
    print("Interpretation: composite and duplicated measurements create very strong correlations; they are excluded rather than counted twice.")
    '''),
    md(r'''
    ## Final feature decisions

    The same 15 raw predictors are used for regression and classification for a fair, understandable
    comparison. Each task removes its own target and the other target.
    '''),
    code(r'''
    selected_predictors = [
        "age", "gender", "academic_year", "study_hours_per_day", "exam_pressure",
        "academic_performance", "stress_level", "anxiety_score", "depression_score",
        "sleep_hours", "physical_activity", "social_support", "screen_time",
        "financial_stress", "family_expectation"
    ]
    excluded_reasons = {
        "row_id": "Identifier; used only to preserve row membership.",
        "internet_usage": "Strongly redundant with screen_time; keep one easier user input.",
        "mental_health_index": "Composite measure strongly built from mental-health predictors.",
        "dropout_risk": "Outcome/proxy-like variable; conservative exclusion.",
        "stress_group": "Overlapping grouped stress representation; keep the more detailed continuous stress_level for parsimony.",
        "support_group": "Derived from social_support and loses detail.",
        "age_group": "Derived from age and has a misleading '<20' boundary label.",
        "burnout_score": "Regression target and direct source of classification target.",
        "risk_level": "Classification target; exactly derived from burnout_score.",
    }
    rows = []
    for column in df.columns:
        include = column in selected_predictors
        rows.append({
            "column": column,
            "classification_predictor": include,
            "regression_predictor": include,
            "decision": "retain" if include else "exclude",
            "reason": "Direct, interpretable predictor." if include else excluded_reasons[column],
        })
    decisions = pd.DataFrame(rows)
    decisions.to_csv(OUTPUTS / "feature_decisions.csv", index=False)
    (OUTPUTS / "feature_sets.json").write_text(json.dumps({
        "classification_predictors": selected_predictors,
        "classification_target": "risk_level",
        "regression_predictors": selected_predictors,
        "regression_target": "burnout_score"
    }, indent=2), encoding="utf-8")
    display(decisions)
    assert len(selected_predictors) == 15
    '''),
    md(r'''
    ## Why PCA is not used in the main pipeline

    PCA is useful when many correlated numerical variables need compression. This dataset has only
    15 selected raw predictors, each has an understandable meaning, and removing derived fields
    already reduces redundancy. PCA would make the viva and feature interpretation harder. It may
    later be tested only as an optional KNN/SVM variation, not as a required preprocessing step.
    '''),
    code(r'''
    target_corr = numeric_corr["burnout_score"].drop("burnout_score").sort_values(key=abs, ascending=False)
    display(target_corr.rename("correlation_with_burnout_score").to_frame())

    log = """# Stage 3 - Feature Selection Decisions

- Retained 15 direct, interpretable predictors for both tasks.
- Excluded `burnout_score` from classification because it exactly determines `risk_level`.
- Excluded `risk_level` from regression.
- Excluded grouped columns to avoid repeated concepts; support_group and age_group are exact, while stress_group overlaps with stress_level but is not an exact threshold copy.
- Excluded `mental_health_index`, `dropout_risk`, and `internet_usage` conservatively.
- PCA is not used in the main pipeline because interpretability is more valuable here.
"""
    (LOGS / "stage3_feature_selection.md").write_text(log, encoding="utf-8")
    print("Saved feature decisions and feature sets.")
    '''),
    md(r'''
    ## Viva summary

    - **Main leakage:** `burnout_score` exactly generates `risk_level`.
    - **Why remove grouped fields?** They repeat the same information at lower precision.
    - **Why no PCA?** The selected data are already small and interpretable; PCA is not necessary
      merely because it is available.
    ''')
]


# ---------------------------------------------------------------------------
# Stage 4
# ---------------------------------------------------------------------------
stage4 = [
    md(r'''
    # IT25101463 - Encoding and Realistic Input Precision

    **Stage:** 4 of 7  
    **Inputs:** reviewed data and approved feature decisions

    ## Purpose

    Encode the nominal gender field and create a realistic-input view. Only predictors that a user
    enters are rounded. Targets remain unchanged.
    '''),
    code(common_setup),
    code(r'''
    from sklearn.preprocessing import OneHotEncoder

    df = pd.read_csv(OUTPUTS / "student_burnout_outlier_reviewed.csv")
    feature_sets = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))
    predictors = feature_sets["classification_predictors"]
    target_columns = ["burnout_score", "risk_level"]
    base_columns = ["row_id"] + predictors + target_columns
    full_precision = df[base_columns].copy()
    print("Selected view:", full_precision.shape)
    '''),
    md(r'''
    ## Rounding rules

    These rules represent a simple future form: half-hour steps for time, whole-number 0-10
    ratings, and one decimal place for academic performance. The rules are fixed before modelling.
    '''),
    code(r'''
    rounding_rules = {
        "study_hours_per_day": 0.5,
        "exam_pressure": 1.0,
        "academic_performance": 0.1,
        "stress_level": 1.0,
        "anxiety_score": 1.0,
        "depression_score": 1.0,
        "sleep_hours": 0.5,
        "physical_activity": 0.5,
        "social_support": 1.0,
        "screen_time": 0.5,
        "financial_stress": 1.0,
        "family_expectation": 1.0,
    }

    realistic = full_precision.copy()
    for column, step in rounding_rules.items():
        realistic[column] = (realistic[column] / step).round() * step

    assert realistic["row_id"].equals(full_precision["row_id"])
    assert realistic["risk_level"].equals(full_precision["risk_level"])
    assert np.allclose(realistic["burnout_score"], full_precision["burnout_score"])

    rounding_table = pd.DataFrame([
        {"column": c, "step": s, "reason": "Matches intended form input resolution"}
        for c, s in rounding_rules.items()
    ])
    rounding_table.to_csv(OUTPUTS / "rounding_decisions.csv", index=False)
    display(rounding_table)
    '''),
    code(r'''
    comparison = []
    for column in predictors:
        if column == "gender":
            continue
        comparison.append({
            "column": column,
            "changed_rows": int((full_precision[column] != realistic[column]).sum()),
            "full_unique": int(full_precision[column].nunique()),
            "realistic_unique": int(realistic[column].nunique()),
        })
    precision_comparison = pd.DataFrame(comparison)
    display(precision_comparison)
    '''),
    md(r'''
    ## Encoding demonstration

    Gender is nominal, so one-hot encoding avoids inventing an order. The reference encoded files
    are useful for inspection. Final model cross-validation will fit its encoder inside each fold.
    '''),
    code(r'''
    numeric_predictors = [c for c in predictors if c != "gender"]
    encoder = OneHotEncoder(
        categories=[["Female", "Male", "Other"]],
        handle_unknown="ignore", sparse_output=False
    )
    encoded_gender = encoder.fit_transform(full_precision[["gender"]])
    gender_columns = encoder.get_feature_names_out(["gender"]).tolist()

    def encoded_reference(frame):
        gender = encoder.transform(frame[["gender"]])
        encoded = pd.DataFrame(gender, columns=gender_columns, index=frame.index)
        return pd.concat([
            frame[["row_id"] + numeric_predictors].reset_index(drop=True),
            encoded.reset_index(drop=True),
            frame[target_columns].reset_index(drop=True)
        ], axis=1)

    encoded_full = encoded_reference(full_precision)
    encoded_realistic = encoded_reference(realistic)
    assert encoded_full.shape == (2000, 20)
    assert encoded_realistic.columns.tolist() == encoded_full.columns.tolist()
    display(encoded_realistic.head())
    '''),
    md(r'''
    ## Visualization and interpretation

    Rounding intentionally reduces the number of possible input values. It should not be described
    as cleaning an error; it is a deployment-input experiment.
    '''),
    code(r'''
    plot_columns = ["study_hours_per_day", "exam_pressure", "academic_performance", "stress_level"]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, column in zip(axes.flatten(), plot_columns):
        sns.histplot(full_precision[column], bins=25, stat="density", alpha=0.35, label="Full", ax=ax)
        sns.histplot(realistic[column], bins=25, stat="density", alpha=0.35, label="Realistic", ax=ax)
        ax.set_title(column.replace("_", " "))
        ax.legend()
    fig.suptitle("Full precision versus realistic user-input precision", fontsize=15)
    fig.tight_layout()
    fig.savefig(EDA / "stage4_precision_comparison.png", dpi=150)
    plt.show()
    '''),
    code(r'''
    full_precision.to_csv(OUTPUTS / "student_burnout_features_full_precision.csv", index=False)
    realistic.to_csv(OUTPUTS / "student_burnout_features_realistic_precision.csv", index=False)
    encoded_full.to_csv(OUTPUTS / "student_burnout_encoded_full_reference.csv", index=False)
    encoded_realistic.to_csv(OUTPUTS / "student_burnout_encoded_realistic_reference.csv", index=False)

    log = """# Stage 4 - Encoding and Precision Decisions

- Gender: fixed one-hot columns Female, Male, Other.
- Main deployment condition: realistic predictors for training and testing.
- Academic reference: full predictors for training and testing.
- Robustness condition: train on full predictors and test on realistic predictors.
- Targets are unchanged; `burnout_score` is not rounded.
- Final CV pipelines must fit encoding inside each fold.
"""
    (LOGS / "stage4_encoding_and_precision.md").write_text(log, encoding="utf-8")
    print("Saved full and realistic feature views plus reference encodings.")
    '''),
    md(r'''
    ## Viva summary

    - **Why one-hot encode gender?** It has no meaningful numerical order.
    - **Why round predictors?** To match values a future user can realistically enter.
    - **Why not round burnout_score?** It is the regression output, not an input supplied by the user.
    ''')
]


# ---------------------------------------------------------------------------
# Stage 5
# ---------------------------------------------------------------------------
stage5 = [
    md(r'''
    # IT25101414 - Master Split and Feature Scaling

    **Stage:** 5 of 7

    ## Purpose

    Create one traceable 80/20 split shared by every precision condition, demonstrate training-only
    scaling, and save clearly labelled reference outputs. Model tuning must still fit its
    preprocessor inside each cross-validation fold.
    '''),
    code(common_setup),
    code(r'''
    from sklearn.model_selection import train_test_split
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    full = pd.read_csv(OUTPUTS / "student_burnout_features_full_precision.csv")
    realistic = pd.read_csv(OUTPUTS / "student_burnout_features_realistic_precision.csv")
    assert full["row_id"].equals(realistic["row_id"])
    assert full["risk_level"].equals(realistic["risk_level"])

    train_ids, test_ids = train_test_split(
        full["row_id"], test_size=0.20, random_state=RANDOM_STATE,
        stratify=full["risk_level"]
    )
    train_ids, test_ids = set(train_ids), set(test_ids)
    assignments = pd.DataFrame({
        "row_id": full["row_id"],
        "split": ["train" if rid in train_ids else "test" for rid in full["row_id"]]
    })
    assignments.to_csv(OUTPUTS / "split_assignments.csv", index=False)
    print(assignments["split"].value_counts())
    '''),
    code(r'''
    def split_frame(frame):
        train = frame[frame["row_id"].isin(train_ids)].copy().reset_index(drop=True)
        test = frame[frame["row_id"].isin(test_ids)].copy().reset_index(drop=True)
        return train, test

    full_train, full_test = split_frame(full)
    realistic_train, realistic_test = split_frame(realistic)

    for label, frame in {
        "train_full_precision": full_train, "test_full_precision": full_test,
        "train_realistic_precision": realistic_train, "test_realistic_precision": realistic_test,
    }.items():
        frame.to_csv(OUTPUTS / f"{label}.csv", index=False)

    print("Training class counts:", full_train["risk_level"].value_counts().to_dict())
    print("Test class counts:", full_test["risk_level"].value_counts().to_dict())
    assert len(full_train) == 1600 and len(full_test) == 400
    assert set(full_train["row_id"]).isdisjoint(full_test["row_id"])
    '''),
    md(r'''
    ## Training-only encoding and scaling demonstration

    The two reference preprocessors below are fitted on their respective 1,600-row training sets,
    never on the test set. These CSVs are for checking and demonstration. Model notebooks must
    rebuild the same preprocessor inside GridSearchCV so that each validation fold remains unseen.
    '''),
    code(r'''
    predictors = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))["classification_predictors"]
    numeric = [c for c in predictors if c != "gender"]
    categorical = ["gender"]

    def make_preprocessor():
        return ColumnTransformer([
            ("numeric", StandardScaler(), numeric),
            ("gender", OneHotEncoder(categories=[["Female", "Male", "Other"]], handle_unknown="ignore", sparse_output=False), categorical),
        ], verbose_feature_names_out=False)

    pre_full = make_preprocessor()
    pre_realistic = make_preprocessor()
    X_train_full = pre_full.fit_transform(full_train[predictors])
    X_test_full = pre_full.transform(full_test[predictors])
    X_train_realistic = pre_realistic.fit_transform(realistic_train[predictors])
    X_test_realistic = pre_realistic.transform(realistic_test[predictors])
    X_test_mismatch = pre_full.transform(realistic_test[predictors])

    feature_names = pre_full.get_feature_names_out().tolist()
    assert len(feature_names) == 17
    for name, values, ids in [
        ("X_train_full_reference_scaled", X_train_full, full_train["row_id"]),
        ("X_test_full_reference_scaled", X_test_full, full_test["row_id"]),
        ("X_train_realistic_reference_scaled", X_train_realistic, realistic_train["row_id"]),
        ("X_test_realistic_reference_scaled", X_test_realistic, realistic_test["row_id"]),
        ("X_test_realistic_with_full_scaler", X_test_mismatch, realistic_test["row_id"]),
    ]:
        out = pd.DataFrame(values, columns=feature_names)
        out.insert(0, "row_id", ids.reset_index(drop=True))
        out.to_csv(OUTPUTS / f"{name}.csv", index=False)

    for split_name, frame in [("train", full_train), ("test", full_test)]:
        frame[["row_id", "risk_level"]].to_csv(OUTPUTS / f"y_{split_name}_classification.csv", index=False)
        frame[["row_id", "burnout_score"]].to_csv(OUTPUTS / f"y_{split_name}_regression.csv", index=False)
    print("Encoded/scaled feature count:", len(feature_names))
    print(feature_names)
    '''),
    md(r'''
    ## Visualization and interpretation

    StandardScaler centres training numerical features near zero with comparable spread. It does
    not make a feature normally distributed. Binary one-hot columns are not standardized.
    '''),
    code(r'''
    selected = ["study_hours_per_day", "academic_performance", "stress_level", "screen_time"]
    fig, axes = plt.subplots(2, 4, figsize=(16, 7))
    for i, column in enumerate(selected):
        sns.histplot(full_train[column], bins=25, ax=axes[0, i], color="#3182bd")
        axes[0, i].set_title(f"Before: {column}")
        scaled_index = feature_names.index(column)
        sns.histplot(X_train_full[:, scaled_index], bins=25, ax=axes[1, i], color="#31a354")
        axes[1, i].set_title(f"After: {column}")
    fig.suptitle("Training-only scaling demonstration", fontsize=15)
    fig.tight_layout()
    fig.savefig(EDA / "stage5_scaling_before_after.png", dpi=150)
    plt.show()
    '''),
    code(r'''
    log = f"""# Stage 5 - Split and Scaling Decisions

- Split: 80% training ({len(full_train)} rows), 20% test ({len(full_test)} rows).
- Random state: {RANDOM_STATE}.
- Stratification target: risk_level.
- Same row IDs used for full, realistic, and mismatch precision experiments.
- Training classes: {full_train['risk_level'].value_counts().to_dict()}.
- Test classes: {full_test['risk_level'].value_counts().to_dict()}.
- Reference scaler is fitted on training data only.
- Model GridSearchCV must fit a fresh scaler inside every CV fold.
"""
    (LOGS / "stage5_split_and_scaling.md").write_text(log, encoding="utf-8")
    print("Saved split assignments and reference scaled outputs.")
    '''),
    md(r'''
    ## Viva summary

    - **Why stratify?** To preserve the rare High-risk class in both train and test sets.
    - **Why use identical row IDs?** Precision conditions can then be compared fairly.
    - **Why is a pre-scaled training CSV not enough for GridSearchCV?** Its validation folds have
      already influenced the scaler; the model pipeline must refit scaling within each fold.
    ''')
]


# ---------------------------------------------------------------------------
# Stage 6
# ---------------------------------------------------------------------------
stage6 = [
    md(r'''
    # IT25100689 - Class Imbalance and SMOTE

    **Stage:** 6 of 7

    ## Purpose

    Demonstrate class balancing on training data only and document why SMOTE must be inside each
    model's cross-validation pipeline. The saved balanced files are demonstrations, not inputs for
    GridSearchCV.
    '''),
    code(common_setup),
    code(r'''
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from imblearn.over_sampling import SMOTE

    full_train = pd.read_csv(OUTPUTS / "train_full_precision.csv")
    realistic_train = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
    full_test = pd.read_csv(OUTPUTS / "test_full_precision.csv")
    predictors = json.loads((OUTPUTS / "feature_sets.json").read_text(encoding="utf-8"))["classification_predictors"]
    numeric = [c for c in predictors if c != "gender"]

    class_mapping = {"Low": 0, "Medium": 1, "High": 2}
    print("Training distribution:", full_train["risk_level"].value_counts().to_dict())
    print("Untouched test distribution:", full_test["risk_level"].value_counts().to_dict())
    '''),
    code(r'''
    def make_preprocessor():
        return ColumnTransformer([
            ("numeric", StandardScaler(), numeric),
            ("gender", OneHotEncoder(categories=[["Female", "Male", "Other"]], handle_unknown="ignore", sparse_output=False), ["gender"]),
        ], verbose_feature_names_out=False)

    demonstration_outputs = {}
    for label, train in [("full", full_train), ("realistic", realistic_train)]:
        preprocessor = make_preprocessor()
        X = preprocessor.fit_transform(train[predictors])
        y = train["risk_level"].map(class_mapping)
        smote = SMOTE(random_state=RANDOM_STATE, k_neighbors=5)
        X_balanced, y_balanced = smote.fit_resample(X, y)
        feature_names = preprocessor.get_feature_names_out().tolist()
        X_out = pd.DataFrame(X_balanced, columns=feature_names)
        y_out = pd.DataFrame({"risk_level": y_balanced})
        X_out.to_csv(OUTPUTS / f"X_train_smote_{label}_demonstration.csv", index=False)
        y_out.to_csv(OUTPUTS / f"y_train_smote_{label}_demonstration.csv", index=False)
        demonstration_outputs[label] = (y, y_balanced)
        print(label, "before", y.value_counts().sort_index().to_dict(),
              "after", y_balanced.value_counts().sort_index().to_dict())
    '''),
    md(r'''
    ## Visualization and interpretation

    Full SMOTE creates equal class counts, but the 1,223 High-risk rows are based on only 19 real
    High-risk observations. This can help a model notice the class, but it can also encourage
    overfitting. Therefore, every model must compare no-SMOTE and fold-safe SMOTE using CV.
    '''),
    code(r'''
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    label_names = ["Low", "Medium", "High"]
    for ax, label in zip(axes, ["full", "realistic"]):
        before, after = demonstration_outputs[label]
        before_counts = before.value_counts().reindex([0, 1, 2])
        after_counts = after.value_counts().reindex([0, 1, 2])
        positions = np.arange(3)
        ax.bar(positions - 0.18, before_counts, width=0.36, label="Before", color="#9ecae1")
        ax.bar(positions + 0.18, after_counts, width=0.36, label="After SMOTE", color="#3182bd")
        ax.set_xticks(positions, label_names)
        ax.set_title(f"{label.title()} precision")
        ax.set_ylabel("Training rows")
        ax.legend()
    fig.suptitle("SMOTE demonstration on training data only", fontsize=15)
    fig.tight_layout()
    fig.savefig(EDA / "stage6_smote_class_distribution.png", dpi=150)
    plt.show()
    '''),
    code(r'''
    decisions = pd.DataFrame([
        {"experiment": "No SMOTE", "purpose": "Shows natural class-imbalance behaviour", "cv_rule": "No sampler"},
        {"experiment": "SMOTE", "purpose": "Tests whether minority recall improves", "cv_rule": "SMOTE inside each CV training fold"},
    ])
    decisions.to_csv(OUTPUTS / "balancing_decisions.csv", index=False)
    display(decisions)

    log = f"""# Stage 6 - Class Balancing Decisions

- Original training distribution: {full_train['risk_level'].value_counts().to_dict()}.
- Test distribution remains untouched: {full_test['risk_level'].value_counts().to_dict()}.
- SMOTE demonstration uses random_state={RANDOM_STATE}, k_neighbors=5.
- Final model notebooks must compare no-SMOTE with SMOTE.
- SMOTE must be a step inside imblearn Pipeline used by GridSearchCV.
- Demonstration CSVs must not be cross-validated directly.
- Limitation: only 19 genuine High-risk training cases exist.
"""
    (LOGS / "stage6_balancing_decisions.md").write_text(log, encoding="utf-8")
    print("Saved SMOTE demonstration outputs and decisions.")
    '''),
    md(r'''
    ## Viva summary

    - **Why SMOTE?** It synthesizes minority examples so the classifier sees more than the majority.
    - **Why can it overfit?** The High class has only 19 genuine training rows.
    - **Why inside CV?** Validation data must not influence synthetic training observations.
    - **Why compare no SMOTE?** Balancing is useful only if validation and minority-class results improve.
    ''')
]


# ---------------------------------------------------------------------------
# Stage 7
# ---------------------------------------------------------------------------
stage7 = [
    md(r'''
    # Group Pipeline - Integrated Preprocessing

    **Stage:** 7 of 7  
    **Scope:** Integrate and verify Stages 1-6 without training a predictive model.

    ## Pipeline

    Raw data -> validation -> stable row IDs -> outlier review -> feature selection -> realistic
    predictor precision -> shared split -> fold-safe preprocessing templates -> optional fold-safe
    SMOTE during model training.
    '''),
    code(common_setup),
    code(r'''
    from sklearn.model_selection import train_test_split
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from sklearn.pipeline import Pipeline as SkPipeline
    from imblearn.pipeline import Pipeline as ImbPipeline
    from imblearn.over_sampling import SMOTE

    raw_path = DATA_RAW / "student_burnout_sample_2000.csv"
    raw = pd.read_csv(raw_path)
    integrated = raw.copy()
    integrated.insert(0, "row_id", [f"SB{i:04d}" for i in range(1, len(integrated) + 1)])
    assert raw.shape == (2000, 23)
    assert raw.isna().sum().sum() == 0
    assert raw.duplicated().sum() == 0
    print("Validation complete:", raw.shape)
    '''),
    code(r'''
    selected_predictors = [
        "age", "gender", "academic_year", "study_hours_per_day", "exam_pressure",
        "academic_performance", "stress_level", "anxiety_score", "depression_score",
        "sleep_hours", "physical_activity", "social_support", "screen_time",
        "financial_stress", "family_expectation"
    ]
    rounding_rules = {
        "study_hours_per_day": 0.5, "exam_pressure": 1.0, "academic_performance": 0.1,
        "stress_level": 1.0, "anxiety_score": 1.0, "depression_score": 1.0,
        "sleep_hours": 0.5, "physical_activity": 0.5, "social_support": 1.0,
        "screen_time": 0.5, "financial_stress": 1.0, "family_expectation": 1.0,
    }
    columns = ["row_id"] + selected_predictors + ["burnout_score", "risk_level"]
    full = integrated[columns].copy()
    realistic = full.copy()
    for column, step in rounding_rules.items():
        realistic[column] = (realistic[column] / step).round() * step

    assert np.allclose(full["burnout_score"], realistic["burnout_score"])
    assert full["risk_level"].equals(realistic["risk_level"])
    '''),
    code(r'''
    train_ids, test_ids = train_test_split(
        full["row_id"], test_size=0.2, random_state=RANDOM_STATE,
        stratify=full["risk_level"]
    )
    calculated = pd.DataFrame({
        "row_id": full["row_id"],
        "split": np.where(full["row_id"].isin(set(train_ids)), "train", "test")
    })
    saved = pd.read_csv(OUTPUTS / "split_assignments.csv")
    assert calculated.equals(saved)

    saved_full = pd.read_csv(OUTPUTS / "student_burnout_features_full_precision.csv")
    saved_realistic = pd.read_csv(OUTPUTS / "student_burnout_features_realistic_precision.csv")
    pd.testing.assert_frame_equal(full, saved_full)
    pd.testing.assert_frame_equal(realistic, saved_realistic)
    print("Integrated outputs exactly reproduce Stages 4 and 5.")
    '''),
    md(r'''
    ## Fold-safe model templates

    These templates are not fitted here. In Stage 8, each member adds their estimator as the final
    step and gives the complete pipeline to GridSearchCV. The scaler, encoder, and SMOTE will then
    be learned using only each CV training fold.
    '''),
    code(r'''
    numeric = [c for c in selected_predictors if c != "gender"]

    def build_preprocessor():
        return ColumnTransformer([
            ("numeric", StandardScaler(), numeric),
            ("gender", OneHotEncoder(categories=[["Female", "Male", "Other"]], handle_unknown="ignore", sparse_output=False), ["gender"]),
        ], verbose_feature_names_out=False)

    regression_template = SkPipeline([
        ("preprocess", build_preprocessor()),
        # ("model", selected_regressor) is added in Stage 8
    ])
    classification_no_smote_template = SkPipeline([
        ("preprocess", build_preprocessor()),
        # ("model", selected_classifier) is added in Stage 8
    ])
    classification_smote_template = ImbPipeline([
        ("preprocess", build_preprocessor()),
        ("smote", SMOTE(random_state=RANDOM_STATE, k_neighbors=5)),
        # ("model", selected_classifier) is added in Stage 8
    ])
    print(regression_template)
    print(classification_smote_template)
    '''),
    md(r'''
    ## Integrated validation table
    '''),
    code(r'''
    train_full = pd.read_csv(OUTPUTS / "train_full_precision.csv")
    test_full = pd.read_csv(OUTPUTS / "test_full_precision.csv")
    train_realistic = pd.read_csv(OUTPUTS / "train_realistic_precision.csv")
    test_realistic = pd.read_csv(OUTPUTS / "test_realistic_precision.csv")

    checks = [
        ("raw rows", len(raw) == 2000, len(raw)),
        ("raw columns", raw.shape[1] == 23, raw.shape[1]),
        ("missing cells", raw.isna().sum().sum() == 0, int(raw.isna().sum().sum())),
        ("duplicate rows", raw.duplicated().sum() == 0, int(raw.duplicated().sum())),
        ("selected predictors", len(selected_predictors) == 15, len(selected_predictors)),
        ("train rows", len(train_full) == 1600, len(train_full)),
        ("test rows", len(test_full) == 400, len(test_full)),
        ("same train row IDs", train_full["row_id"].equals(train_realistic["row_id"]), "checked"),
        ("same test row IDs", test_full["row_id"].equals(test_realistic["row_id"]), "checked"),
        ("unchanged regression target", np.allclose(full["burnout_score"], realistic["burnout_score"]), "checked"),
        ("unchanged classification target", full["risk_level"].equals(realistic["risk_level"]), "checked"),
        ("train/test disjoint", set(train_full["row_id"]).isdisjoint(test_full["row_id"]), "checked"),
    ]
    validation = pd.DataFrame(checks, columns=["check", "passed", "observed"])
    validation.to_csv(OUTPUTS / "group_pipeline_validation.csv", index=False)
    display(validation)
    assert validation["passed"].all()
    '''),
    code(r'''
    raw_sha256 = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    manifest = {
        "raw_file": str(raw_path.relative_to(ROOT)),
        "raw_sha256": raw_sha256,
        "rows": len(raw),
        "raw_columns": raw.shape[1],
        "selected_predictors": selected_predictors,
        "rounding_rules": rounding_rules,
        "classification_target": "risk_level",
        "regression_target": "burnout_score",
        "split": {"train": 1600, "test": 400, "random_state": RANDOM_STATE, "stratify": "risk_level"},
        "precision_experiments": {
            "A": "full train -> full test (academic reference)",
            "B": "realistic train -> realistic test (deployment candidate)",
            "C": "full train -> realistic test (mismatch robustness)"
        },
        "model_cv_rule": "fit encoding, scaling, and optional SMOTE inside each CV training fold",
        "status": "preprocessing complete; no predictive model trained"
    }
    (OUTPUTS / "preprocessing_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    schema = pd.DataFrame({
        "feature": selected_predictors,
        "type": ["categorical" if c == "gender" else "numeric" for c in selected_predictors],
        "realistic_step": ["category" if c == "gender" else rounding_rules.get(c, "already integer") for c in selected_predictors],
    })
    schema.to_csv(OUTPUTS / "model_input_schema.csv", index=False)
    display(schema)
    '''),
    code(r'''
    fig, ax = plt.subplots(figsize=(14, 3.3))
    ax.axis("off")
    steps = ["Raw data", "Validate", "Review outliers", "Select features", "Apply precision", "Shared split", "CV-safe pipeline"]
    xs = np.linspace(0.06, 0.94, len(steps))
    for i, (x, label) in enumerate(zip(xs, steps)):
        ax.text(x, 0.5, label, ha="center", va="center", fontsize=10,
                bbox=dict(boxstyle="round,pad=0.45", facecolor="#deebf7", edgecolor="#3182bd"))
        if i < len(steps) - 1:
            ax.annotate("", xy=(xs[i+1]-0.065, 0.5), xytext=(x+0.065, 0.5),
                        arrowprops=dict(arrowstyle="->", color="#555555", lw=1.5))
    ax.set_title("Integrated preprocessing workflow", fontsize=15, pad=25)
    fig.tight_layout()
    fig.savefig(EDA / "stage7_integrated_pipeline.png", dpi=160, bbox_inches="tight")
    plt.show()
    '''),
    code(r'''
    summary = f"""# Stages 1-7 - Integrated Preprocessing Summary

- Raw dataset hash: `{raw_sha256}`
- Raw rows/columns: {raw.shape}
- Rows removed: 0
- Selected predictors: {len(selected_predictors)} raw predictors
- Train/test rows: {len(train_full)}/{len(test_full)}
- Classification training distribution: {train_full['risk_level'].value_counts().to_dict()}
- Classification test distribution: {test_full['risk_level'].value_counts().to_dict()}
- Deployment precision: realistic predictor rounding; targets unchanged
- Validation status: all {len(validation)} checks passed
- Predictive models trained: none (Stage 8 has not started)
"""
    (LOGS / "stage7_group_pipeline_summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    '''),
    md(r'''
    ## Final interpretation before modelling

    - All 2,000 rows are retained because no values were proven invalid.
    - The two targets require strict separation because risk level is generated from burnout score.
    - Realistic rounding is a deployment experiment, not an outlier-treatment method.
    - The main real-world comparison is realistic training to realistic testing.
    - High-risk evaluation will remain uncertain because only five High-risk students are in the
      final test set.
    - Stage 8 must use the fold-safe templates and must not tune decisions on the final test set.
    ''')
]


notebook_map = {
    "IT25100604_Data_Cleaning.ipynb": stage1,
    "IT25100885_Outlier_Removal.ipynb": stage2,
    "IT25101235_Feature_Engineering.ipynb": stage3,
    "IT25101463_Encoding.ipynb": stage4,
    "IT25101414_Scaling.ipynb": stage5,
    "IT25100689_Class_Balancing.ipynb": stage6,
    "group_pipeline.ipynb": stage7,
}


for filename, cells in notebook_map.items():
    write_notebook(NOTEBOOKS / filename, cells)
    print("Wrote", filename)


for filename in notebook_map:
    path = NOTEBOOKS / filename
    nb = nbf.read(path, as_version=4)
    client = NotebookClient(
        nb,
        timeout=600,
        kernel_name="python3",
        resources={"metadata": {"path": str(ROOT)}},
        allow_errors=False,
    )
    print("Executing", filename)
    client.execute()
    nbf.write(nb, path)
    print("Completed", filename)


print("All Stage 1-7 notebooks generated and executed successfully.")
