"""Add clear, reproducible EDA cells to the six preprocessing notebooks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
TAG = "enhanced-eda"


def cell_id(notebook_name: str, position: int) -> str:
    return hashlib.sha1(f"{notebook_name}:{TAG}:{position}".encode()).hexdigest()[:8]


def markdown_cell(notebook_name: str, position: int, source: str) -> dict:
    return {
        "cell_type": "markdown",
        "id": cell_id(notebook_name, position),
        "metadata": {"tags": [TAG]},
        "source": source.splitlines(keepends=True),
    }


def code_cell(notebook_name: str, position: int, source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": cell_id(notebook_name, position),
        "metadata": {"tags": [TAG]},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


ADDITIONS = {
    "IT25100604_Data_Cleaning.ipynb": [
        ("markdown", "## Enhanced EDA: distributions and relationships\n\n"
         "These figures make the raw feature shapes and their relationships with the continuous "
         "burnout target easier to interpret. Median lines reduce the risk of reading a skewed "
         "distribution only from its mean, while Spearman correlations capture monotonic patterns.\n"),
        ("code", """distribution_features = [
    "study_hours_per_day", "exam_pressure", "academic_performance",
    "stress_level", "anxiety_score", "depression_score", "sleep_hours",
    "physical_activity", "social_support", "screen_time",
    "financial_stress", "family_expectation",
]

fig, axes = plt.subplots(3, 4, figsize=(16, 11))
for ax, column in zip(axes.flat, distribution_features):
    sns.histplot(df[column], bins=24, kde=True, color="#2A6F97", ax=ax)
    median = df[column].median()
    ax.axvline(median, color="#D1495B", linestyle="--", linewidth=1.8,
               label=f"Median = {median:.1f}")
    ax.set_title(column.replace("_", " ").title())
    ax.set_ylabel("Students")
    ax.legend(fontsize=8)
fig.suptitle("Stage 1 - Key numerical feature distributions", fontsize=16, y=1.01)
fig.tight_layout()
fig.savefig(EDA / "stage1_numeric_distributions.png", dpi=160, bbox_inches="tight")
plt.show()

relationship_features = [
    "stress_level", "anxiety_score", "depression_score",
    "sleep_hours", "study_hours_per_day", "academic_performance",
]
fig, axes = plt.subplots(2, 3, figsize=(15, 9))
for ax, column in zip(axes.flat, relationship_features):
    rho = df[[column, "burnout_score"]].corr(method="spearman").iloc[0, 1]
    sns.regplot(
        data=df, x=column, y="burnout_score", ci=None, ax=ax,
        scatter_kws={"alpha": 0.22, "s": 18, "color": "#457B9D"},
        line_kws={"color": "#E63946", "linewidth": 2},
    )
    ax.set_title(f"{column.replace('_', ' ').title()} (Spearman rho={rho:.2f})")
fig.suptitle("Stage 1 - Key predictors versus burnout score", fontsize=16, y=1.01)
fig.tight_layout()
fig.savefig(EDA / "stage1_predictor_burnout_relationships.png", dpi=160, bbox_inches="tight")
plt.show()
"""),
    ],
    "IT25100885_Outlier_Removal.ipynb": [
        ("markdown", "## Enhanced EDA: outlier severity and IQR boundaries\n\n"
         "The first chart ranks variables by the number of IQR flags. The second shows the actual "
         "distribution and IQR limits for the six most-flagged variables, making it clear whether "
         "flagged observations are impossible values or plausible distribution tails.\n"),
        ("code", """ranked_flags = outlier_summary.sort_values("iqr_flagged_rows", ascending=True)
fig, ax = plt.subplots(figsize=(10, 7))
colors = ["#A8DADC" if value == 0 else "#E76F51" for value in ranked_flags["iqr_flagged_rows"]]
bars = ax.barh(ranked_flags["column"].str.replace("_", " "),
               ranked_flags["iqr_flagged_rows"], color=colors)
ax.bar_label(bars, padding=3, fontsize=8)
ax.set(title="Stage 2 - IQR flags by numerical feature",
       xlabel="Rows outside 1.5 x IQR", ylabel="")
ax.set_xlim(0, max(1, ranked_flags["iqr_flagged_rows"].max() * 1.15))
fig.tight_layout()
fig.savefig(EDA / "stage2_outlier_flag_counts.png", dpi=160, bbox_inches="tight")
plt.show()

top_flagged = (
    outlier_summary.sort_values("iqr_flagged_rows", ascending=False)
    .head(6)["column"].tolist()
)
fig, axes = plt.subplots(2, 3, figsize=(15, 8.5))
for ax, column in zip(axes.flat, top_flagged):
    row = outlier_summary.set_index("column").loc[column]
    sns.histplot(df[column], bins=28, kde=True, color="#457B9D", ax=ax)
    ax.axvline(row["lower_bound"], color="#E63946", linestyle="--", linewidth=1.7)
    ax.axvline(row["upper_bound"], color="#E63946", linestyle="--", linewidth=1.7,
               label="1.5 x IQR limits")
    ax.set_title(f"{column.replace('_', ' ').title()} - {int(row['iqr_flagged_rows'])} flags")
    ax.set_ylabel("Students")
    ax.legend(fontsize=8)
fig.suptitle("Stage 2 - Distributions with IQR review boundaries", fontsize=16, y=1.01)
fig.tight_layout()
fig.savefig(EDA / "stage2_iqr_boundary_distributions.png", dpi=160, bbox_inches="tight")
plt.show()
"""),
    ],
    "IT25101235_Feature_Engineering.ipynb": [
        ("markdown", "## Enhanced EDA: focused feature-selection evidence\n\n"
         "The full correlation matrix contains targets and derived variables. These two focused "
         "views show only retained predictors: their individual relationship with burnout and "
         "their remaining pairwise redundancy.\n"),
        ("code", """selected_numeric = [c for c in selected_predictors if c != "gender"]
selected_target_corr = (
    df[selected_numeric + ["burnout_score"]]
    .corr(method="spearman")["burnout_score"]
    .drop("burnout_score")
    .sort_values()
)

fig, ax = plt.subplots(figsize=(10, 7))
colors = ["#2A9D8F" if value >= 0 else "#E76F51" for value in selected_target_corr]
bars = ax.barh(selected_target_corr.index.str.replace("_", " "), selected_target_corr, color=colors)
ax.axvline(0, color="black", linewidth=0.8)
for bar, value in zip(bars, selected_target_corr):
    offset = 0.015 if value >= 0 else -0.015
    ax.text(value + offset, bar.get_y() + bar.get_height() / 2, f"{value:.2f}",
            va="center", ha="left" if value >= 0 else "right", fontsize=8)
ax.set(title="Stage 3 - Retained predictors versus burnout score",
       xlabel="Spearman correlation", ylabel="")
ax.set_xlim(-1, 1)
fig.tight_layout()
fig.savefig(EDA / "stage3_target_correlation_ranking.png", dpi=160, bbox_inches="tight")
plt.show()

selected_corr = df[selected_numeric].corr(method="spearman")
mask = np.triu(np.ones_like(selected_corr, dtype=bool))
fig, ax = plt.subplots(figsize=(12, 9))
sns.heatmap(selected_corr, mask=mask, cmap="vlag", center=0, vmin=-1, vmax=1,
            square=True, linewidths=0.4, cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title("Stage 3 - Correlation among retained numerical predictors")
fig.tight_layout()
fig.savefig(EDA / "stage3_selected_feature_correlations.png", dpi=160, bbox_inches="tight")
plt.show()
"""),
    ],
    "IT25101463_Encoding.ipynb": [
        ("markdown", "## Enhanced EDA: rounding impact and encoding validation\n\n"
         "These charts quantify how realistic input precision changes each numerical feature and "
         "confirm that one-hot encoding preserves the original gender-category counts.\n"),
        ("code", """rounding_impact = []
for column, step in rounding_rules.items():
    delta = (full_precision[column] - realistic[column]).abs()
    rounding_impact.append({
        "column": column,
        "changed_percent": 100 * delta.gt(0).mean(),
        "mean_absolute_change": delta.mean(),
        "rounding_step": step,
    })
rounding_impact = pd.DataFrame(rounding_impact).sort_values("changed_percent")

fig, axes = plt.subplots(1, 2, figsize=(15, 7), sharey=True)
axes[0].barh(rounding_impact["column"].str.replace("_", " "),
             rounding_impact["changed_percent"], color="#457B9D")
axes[0].set(title="Rows changed by realistic precision", xlabel="Changed rows (%)", ylabel="")
axes[0].set_xlim(0, 105)
axes[1].barh(rounding_impact["column"].str.replace("_", " "),
             rounding_impact["mean_absolute_change"], color="#F4A261")
axes[1].set(title="Average magnitude of rounding", xlabel="Mean absolute change", ylabel="")
fig.suptitle("Stage 4 - Impact of realistic input precision", fontsize=16, y=1.01)
fig.tight_layout()
fig.savefig(EDA / "stage4_rounding_impact.png", dpi=160, bbox_inches="tight")
plt.show()

original_gender = full_precision["gender"].value_counts().reindex(["Female", "Male", "Other"])
encoded_gender_counts = encoded_full[gender_columns].sum().astype(int)
encoded_gender_counts.index = encoded_gender_counts.index.str.replace("gender_", "", regex=False)
encoding_check = pd.DataFrame({"Original categories": original_gender,
                               "One-hot totals": encoded_gender_counts})
ax = encoding_check.plot(kind="bar", figsize=(8, 5), color=["#457B9D", "#2A9D8F"])
for container in ax.containers:
    ax.bar_label(container, padding=3)
ax.set(title="Stage 4 - One-hot encoding preserves category counts",
       xlabel="Gender", ylabel="Students")
ax.tick_params(axis="x", rotation=0)
ax.legend(frameon=False)
ax.figure.tight_layout()
ax.figure.savefig(EDA / "stage4_gender_encoding_validation.png", dpi=160, bbox_inches="tight")
plt.show()
"""),
    ],
    "IT25101414_Scaling.ipynb": [
        ("markdown", "## Enhanced EDA: scale comparability and standardized spread\n\n"
         "The range comparison shows why scale-sensitive models need standardization. The boxplots "
         "then confirm that features share a comparable scale while retaining their distribution shapes.\n"),
        ("code", """from pathlib import Path

eda_candidates = [Path("results/eda_visualizations"), Path("../results/eda_visualizations")]
EDA_ENHANCED = next((path for path in eda_candidates if path.parent.exists()), eda_candidates[0])
EDA_ENHANCED.mkdir(parents=True, exist_ok=True)

scale_comparison = pd.DataFrame({
    "range_before": df_original[numeric_cols].max() - df_original[numeric_cols].min(),
    "std_before": df_original[numeric_cols].std(ddof=0),
    "std_after": df_original_scaled[numeric_cols].std(ddof=0),
}).sort_values("range_before")

fig, axes = plt.subplots(1, 2, figsize=(15, 7), sharey=True)
axes[0].barh(scale_comparison.index.str.replace("_", " "),
             scale_comparison["range_before"], color="#457B9D")
axes[0].set_xscale("log")
axes[0].set(title="Original feature ranges", xlabel="Range (log scale)", ylabel="")
axes[1].barh(scale_comparison.index.str.replace("_", " "),
             scale_comparison["std_after"], color="#F4A261")
axes[1].axvline(1, color="#2A9D8F", linestyle="--", label="Target std = 1")
axes[1].set(title="Standard deviation after scaling", xlabel="Standard deviation", ylabel="")
axes[1].set_xlim(0, 1.15)
axes[1].legend(frameon=False)
fig.suptitle("Stage 5 - StandardScaler makes feature scales comparable", fontsize=16, y=1.01)
fig.tight_layout()
fig.savefig(EDA_ENHANCED / "stage5_scale_comparability.png", dpi=160, bbox_inches="tight")
plt.show()

scaled_long = (
    df_original_scaled[numeric_cols]
    .melt(var_name="feature", value_name="standardized_value")
)
fig, ax = plt.subplots(figsize=(12, 8))
sns.boxplot(data=scaled_long, y="feature", x="standardized_value",
            color="#90CAF9", fliersize=2, linewidth=1, ax=ax)
ax.axvline(0, color="#E63946", linestyle="--", linewidth=1.4)
ax.set(title="Stage 5 - Standardized feature distributions",
       xlabel="Standardized value (z-score)", ylabel="")
ax.set_yticklabels([label.get_text().replace("_", " ") for label in ax.get_yticklabels()])
fig.tight_layout()
fig.savefig(EDA_ENHANCED / "stage5_standardized_boxplots.png", dpi=160, bbox_inches="tight")
plt.show()
"""),
    ],
    "IT25100689_Class_Balancing.ipynb": [
        ("markdown", "## Enhanced EDA: class shares and SMOTE feature space\n\n"
         "The percentage chart separates the untouched test set from the resampled training set. "
         "The PCA view is only a two-dimensional diagnostic; it helps visualize where synthetic "
         "minority samples are added and is not used as a model input.\n"),
        ("code", """from sklearn.decomposition import PCA

class_order = ["Low", "Medium", "High"]
before_labels = full_train["risk_level"]
after_labels = demonstration_outputs["full"][1].map({0: "Low", 1: "Medium", 2: "High"})
test_labels = full_test["risk_level"]
share_table = pd.DataFrame({
    "Training - before SMOTE": before_labels.value_counts(normalize=True).reindex(class_order),
    "Training - after SMOTE": after_labels.value_counts(normalize=True).reindex(class_order),
    "Test - untouched": test_labels.value_counts(normalize=True).reindex(class_order),
}).T.fillna(0) * 100

fig, ax = plt.subplots(figsize=(10, 5.5))
left = np.zeros(len(share_table))
palette = {"Low": "#457B9D", "Medium": "#F4A261", "High": "#E63946"}
for label in class_order:
    values = share_table[label].to_numpy()
    bars = ax.barh(share_table.index, values, left=left, label=label, color=palette[label])
    for bar, value in zip(bars, values):
        if value >= 4:
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_y() + bar.get_height() / 2,
                    f"{value:.1f}%", ha="center", va="center", color="white", fontsize=9)
        elif value > 0:
            ax.text(101, bar.get_y() + bar.get_height() / 2,
                    f"{label}: {value:.1f}%", ha="left", va="center",
                    color=palette[label], fontsize=8, fontweight="bold")
    left += values
ax.set(title="Stage 6 - Class shares before and after SMOTE",
       xlabel="Share of rows (%)", ylabel="", xlim=(0, 112))
ax.legend(title="Risk level", ncol=3, frameon=False, loc="lower center",
          bbox_to_anchor=(0.5, -0.28))
fig.tight_layout()
fig.savefig(EDA / "stage6_class_share_comparison.png", dpi=160, bbox_inches="tight")
plt.show()

preprocessor_vis = make_preprocessor()
X_before = preprocessor_vis.fit_transform(full_train[predictors])
y_before = full_train["risk_level"].map(class_mapping)
X_after, y_after = SMOTE(random_state=RANDOM_STATE, k_neighbors=5).fit_resample(X_before, y_before)
pca = PCA(n_components=2, random_state=RANDOM_STATE).fit(X_after)
coordinates = {
    "Before SMOTE": (pca.transform(X_before), y_before.to_numpy()),
    "After SMOTE": (pca.transform(X_after), np.asarray(y_after)),
}

fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), sharex=True, sharey=True)
for ax, (title, (points, labels)) in zip(axes, coordinates.items()):
    for class_id, class_name in enumerate(class_order):
        mask = labels == class_id
        ax.scatter(points[mask, 0], points[mask, 1], s=14, alpha=0.38,
                   color=palette[class_name], label=class_name, edgecolors="none")
    ax.set(title=title, xlabel="Principal component 1", ylabel="Principal component 2")
    ax.legend(frameon=False, markerscale=1.6)
fig.suptitle("Stage 6 - Two-dimensional view of SMOTE resampling", fontsize=16, y=1.01)
fig.tight_layout()
fig.savefig(EDA / "stage6_smote_pca_projection.png", dpi=160, bbox_inches="tight")
plt.show()
"""),
    ],
}


def find_insert_index(cells: list[dict]) -> int:
    for index in range(len(cells) - 1, -1, -1):
        source = "".join(cells[index].get("source", []))
        if cells[index].get("cell_type") == "markdown" and (
            "Viva summary" in source or "Summary - Scaling" in source
        ):
            return index
    return len(cells)


def update_notebook(name: str, additions: list[tuple[str, str]]) -> None:
    path = NOTEBOOKS / name
    notebook = json.loads(path.read_text(encoding="utf-8"))
    notebook["cells"] = [
        cell for cell in notebook["cells"]
        if TAG not in cell.get("metadata", {}).get("tags", [])
    ]
    insert_at = find_insert_index(notebook["cells"])
    new_cells = []
    for position, (kind, source) in enumerate(additions):
        builder = markdown_cell if kind == "markdown" else code_cell
        new_cells.append(builder(name, position, source))
    notebook["cells"][insert_at:insert_at] = new_cells
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Updated {name}: added {len(new_cells)} enhanced EDA cells")


if __name__ == "__main__":
    for notebook_name, cells in ADDITIONS.items():
        update_notebook(notebook_name, cells)
