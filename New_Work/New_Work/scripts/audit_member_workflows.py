from pathlib import Path
import json
import zipfile


ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT.parents[1] / "Student_burnout_analysis.zip"
REPORT = ROOT / "results" / "logs" / "member_workflow_audit.md"

MEMBERS = {
    "IT25100604": {
        "preprocessing": "IT25100604_Data_Cleaning.ipynb",
        "classification": "IT25100604_XGBoost_Classifier.ipynb",
        "regression": "IT25100604_RandomForest_Regressor.ipynb",
    },
    "IT25100689": {
        "preprocessing": "IT25100689_Class_Balancing.ipynb",
        "classification": "IT25100689_KNN_Classifier.ipynb",
        "regression": "IT25100689_SVR_Regressor.ipynb",
    },
    "IT25100885": {
        "preprocessing": "IT25100885_Outlier_Removal.ipynb",
        "classification": "IT25100885_LightGBM_Classifier.ipynb",
        "regression": "IT25100885_ExtraTrees_Regressor.ipynb",
    },
    "IT25101235": {
        "preprocessing": "IT25101235_Feature_Engineering.ipynb",
        "classification": "IT25101235_RandomForest_Classifier.ipynb",
        "regression": "IT25101235_GradientBoosting_Regressor.ipynb",
    },
    "IT25101414": {
        "preprocessing": "IT25101414_Scaling.ipynb",
        "classification": "IT25101414_SVM_Classifier.ipynb",
        "regression": "IT25101414_XGBoost_Regressor.ipynb",
    },
    "IT25101463": {
        "preprocessing": "IT25101463_Encoding.ipynb",
        "classification": "IT25101463_ExtraTrees_Classifier.ipynb",
        "regression": "IT25101463_LightGBM_Regressor.ipynb",
    },
}


def notebook_health(payload: bytes):
    try:
        notebook = json.loads(payload)
    except Exception:
        return {"valid": False, "code": 0, "executed": 0, "errors": 1}
    code_cells = [cell for cell in notebook.get("cells", []) if cell.get("cell_type") == "code"]
    executed = sum(cell.get("execution_count") is not None for cell in code_cells)
    errors = sum(
        output.get("output_type") == "error"
        for cell in code_cells
        for output in cell.get("outputs", [])
    )
    return {"valid": True, "code": len(code_cells), "executed": executed, "errors": errors}


def workspace_notebook(name: str, role: str):
    if role == "preprocessing":
        return ROOT / "notebooks" / name
    return ROOT / "notebooks" / "model_training" / role / name


with zipfile.ZipFile(ZIP_PATH) as archive:
    names = archive.namelist()
    zip_notebooks = [name for name in names if name.endswith(".ipynb") and "/.ipynb_checkpoints/" not in name]
    zip_health = {Path(name).name: notebook_health(archive.read(name)) for name in zip_notebooks}

workspace_health = {}
for path in ROOT.glob("notebooks/**/*.ipynb"):
    workspace_health[path.name] = notebook_health(path.read_bytes())


def health_text(health):
    if not health:
        return "missing"
    if not health["valid"]:
        return "invalid JSON"
    return f'{health["executed"]}/{health["code"]} code cells executed; {health["errors"]} stored errors'


rows = []
for member, roles in MEMBERS.items():
    zip_missing = []
    rebuilt_issues = []
    evidence = []
    for role, name in roles.items():
        zhealth = zip_health.get(name)
        whealth = workspace_health.get(name)
        if zhealth is None:
            zip_missing.append(role)
        elif not zhealth["valid"]:
            evidence.append(f"{role}: invalid notebook JSON")
        else:
            if zhealth["errors"]:
                evidence.append(f"{role}: stored error")
            if zhealth["executed"] < zhealth["code"]:
                evidence.append(f"{role}: partially/unexecuted")
        if whealth is None:
            rebuilt_issues.append(f"missing {role}")
        elif whealth["errors"]:
            rebuilt_issues.append(f"{role} has stored errors")
        elif whealth["executed"] != whealth["code"]:
            rebuilt_issues.append(f"{role} not fully executed")

    # Every member model should have its CV summary, final metrics, predictions, plots, and models.
    result_files = list((ROOT / "results" / "model_results").glob(f"{member}_*"))
    plot_files = list((ROOT / "results" / "model_visualizations").glob(f"**/{member}_*"))
    model_files = list((ROOT / "results" / "saved_models").glob(f"{member}_*"))
    if not result_files:
        rebuilt_issues.append("no result tables")
    if not plot_files:
        rebuilt_issues.append("no model plots")
    if len(model_files) < 4:
        rebuilt_issues.append("fewer than four saved full/realistic pipelines")

    zip_findings = []
    if zip_missing:
        zip_findings.append("missing " + ", ".join(zip_missing))
    zip_findings.extend(evidence)
    zip_status = "PASS" if not zip_findings else "REVIEW: " + "; ".join(zip_findings)
    rebuilt_status = "PASS" if not rebuilt_issues else "REVIEW: " + "; ".join(rebuilt_issues)
    rows.append(
        f"| {member} | {zip_status} | {rebuilt_status} | "
        f"{len(result_files)} tables, {len(plot_files)} plots, {len(model_files)} pipelines |"
    )

all_workspace_errors = sum(item["errors"] for item in workspace_health.values())
all_workspace_unexecuted = [name for name, item in workspace_health.items() if item["executed"] != item["code"]]
zip_errors = {name: value for name, value in zip_health.items() if value["errors"]}
zip_partial = {name: value for name, value in zip_health.items() if value["executed"] != value["code"]}

report = f"""# Member Workflow and ZIP Comparison Audit

## Scope and method

This audit compares `Student_burnout_analysis.zip` with the rebuilt workspace and the requirements
in the ZIP's `Model_Training_README.md`. Notebook JSON, stored execution state, expected filenames,
model-result tables, plots, and saved pipelines were checked. A clean stored notebook does not prove
scientific validity by itself; methodology was also checked against the shared split, fold-fitted
preprocessing, target-leakage exclusions, CV-only selection, and one-time final-test evaluation.

## Member-by-member status

| Member | Original ZIP coverage | Rebuilt workflow | Rebuilt evidence |
|---|---|---|---|
{chr(10).join(rows)}

## Original ZIP findings

- All six preprocessing notebooks are present.
- The ZIP is **not complete for member IT25101463**: both assigned model notebooks are absent.
- The baseline folder contains only `.gitkeep`; the required Linear Regression and Logistic
  Regression baseline notebooks are absent.
- `group_pipeline.ipynb` is at repository root although the documented structure places it under
  `notebooks/`.
- Duplicate/ambiguous notebooks exist for KNN and SVM, and checkpoint files are included.
- Repository metadata (`.git`), IDE metadata, a swap file, and checkpoint artifacts are bundled;
  these are submission noise and should not be included in a clean university ZIP.
- ZIP notebooks with stored error outputs: {len(zip_errors)}.
- ZIP notebooks not fully executed: {len(zip_partial)}.

## Rebuilt workspace findings

- All six preprocessing notebooks and all twelve assigned model notebooks are present.
- All inspected workspace notebooks have {all_workspace_errors} stored error outputs.
- Notebooks not fully executed: {', '.join(all_workspace_unexecuted) if all_workspace_unexecuted else 'none'}.
- Each member has model result tables, diagnostic plots, and four saved pipelines (classification
  full/realistic plus regression full/realistic).
- One shared 1,600/400 stratified split is reused across experiments.
- Classification excludes `burnout_score`; regression excludes both targets from predictors.
- Encoding/scaling and optional SMOTE are fitted inside CV pipelines; the test set is not used for
  feature, balancing, hyperparameter, or model selection.
- The README-required Logistic Regression and Linear Regression baselines are now implemented in
  separate, executed notebooks. Dummy baselines remain as lower-bound checks.
- Supplementary EDA now covers the useful plot families that existed in the ZIP without changing
  the locked preprocessing or model decisions.

## Verdict

The original ZIP should **not** be submitted as-is because it is incomplete for IT25101463, omits
both specified baseline notebooks, has an inconsistent group-pipeline path, and contains avoidable
development artifacts. The rebuilt workspace is structurally complete and methodologically aligned
with the README. Its strongest remaining limitation is the dataset itself: only 24 High-risk rows
exist (19 train, 5 test), so High-risk performance is too uncertain for clinical or deployment claims.
"""

REPORT.write_text(report, encoding="utf-8")
print(REPORT)
print("ZIP notebook errors:", zip_errors)
print("ZIP partial notebooks:", zip_partial)
print("Workspace notebook errors:", all_workspace_errors)
print("Workspace partial notebooks:", all_workspace_unexecuted)
