# Archive

These files are kept for history only. Nothing in the main project depends on them.

## `progress_review_submission/`

The **Progress Review I** submission (folder name `2026-Y2-S1-MET-02_Progress_Review`, October 2026): the first version of the
six preprocessing notebooks, the group pipeline, and their outputs. Folder paths inside these
notebooks follow the old layout and have not been updated. The current versions live in
`notebooks/01_preprocessing/`.

## `build_scripts/`

Python scripts that were used to generate, execute and audit the notebooks and Word reports.
They are **written for the old folder layout** (`results/outputs`, `results/saved_models`,
`report/_thesis_qa`, …), and some read a Word template from a local Windows path. Running them
now would fail or overwrite the current notebooks, so treat them as read-only reference.
`report_template_structure.txt` is a style dump of the university Word template used by the
report builders.

The one step still needed for reproduction was moved to
[`scripts/build_baseline_comparison_tables.py`](../scripts/build_baseline_comparison_tables.py).
