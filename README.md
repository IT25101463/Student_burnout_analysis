# Student Burnout Analysis

Group machine-learning project for **IT2011 Artificial Intelligence and Machine Learning**
(SLIIT, Year 2 Semester 1, 2026) that
predicts student burnout from 15 lifestyle, academic and wellbeing signals.

Two related tasks are solved on the same data:

| Task | Target | Type |
|---|---|---|
| Burnout score prediction | `burnout_score` (0–10) | Regression |
| Risk-level screening | `risk_level` (Low / Medium / High) | Classification |

`risk_level` is derived from `burnout_score`, so neither target is ever used as a predictor for
the other task.

> This is an educational screening demonstration, not a medical or diagnostic tool.

---

## Results at a glance

All numbers use the **realistic-input** condition: predictors are rounded the way a real user
would type them (whole-number ratings, half-hour time values). The final test set holds 400 rows.

**Classification — macro F1 (higher is better)**

| Model | Member | 5-fold CV | Test |
|---|---|---|---|
| **Extra Trees** (selected) | Rasheed A A A (IT25101463) | 0.631 | **0.623** |
| XGBoost | Dharshan S (IT25100604) | 0.635 | 0.549 |
| Random Forest | Marickar A A A (IT25101235) | 0.609 | 0.500 |
| SVM | Nivetha R (IT25101414) | 0.604 | 0.603 |
| LightGBM | Rithika R K (IT25100885) | 0.587 | 0.563 |
| KNN | Jeniviya G A (IT25100689) | 0.574 | 0.502 |
| Logistic Regression (group baseline) | — | 0.655 | 0.572 |
| Dummy (most frequent) | — | 0.289 | 0.289 |

**Regression — RMSE (lower is better)**

| Model | Member | 5-fold CV | Test | Test R² |
|---|---|---|---|---|
| **Gradient Boosting** (selected) | Marickar A A A (IT25101235) | 0.915 | **0.934** | 0.667 |
| XGBoost | Nivetha R (IT25101414) | 0.914 | 0.938 | 0.664 |
| LightGBM | Rasheed A A A (IT25101463) | 0.917 | 0.938 | 0.664 |
| Random Forest | Dharshan S (IT25100604) | 0.944 | 0.955 | 0.652 |
| SVR | Jeniviya G A (IT25100689) | 0.959 | 0.960 | 0.648 |
| Extra Trees | Rithika R K (IT25100885) | 0.959 | 0.984 | 0.630 |
| Linear Regression (group baseline) | — | 0.928 | 0.942 | 0.661 |
| Dummy (mean) | — | 1.654 | 1.619 | 0.000 |

Why these two were picked: see [`results/logs/stage9_group_comparison_summary.md`](results/logs/stage9_group_comparison_summary.md).
Full tables: [`results/model_results/stage9_classification_with_baselines.csv`](results/model_results/stage9_classification_with_baselines.csv)
and [`results/model_results/stage9_regression_with_baselines.csv`](results/model_results/stage9_regression_with_baselines.csv).

> **Note on the web app:** the prediction app in [`app/`](app/) currently serves the
> **Logistic Regression** baseline for classification, not Extra Trees. Logistic Regression has
> the best CV macro F1 but is a group reference baseline, not one of the six assigned models.
> See [`app/README.md`](app/README.md).

**Main limitation:** only 24 of the 2,000 students are High risk (19 in training, 5 in test), so
any claim about the High-risk class is uncertain.

---

## Team and contributions

Every member owns one preprocessing step, one classifier and one regressor.

| Member | Student ID | Preprocessing step | Classifier | Regressor |
|---|---|---|---|---|
| Dharshan S | IT25100604 | 1. Data cleaning | XGBoost | Random Forest |
| Rithika R K | IT25100885 | 2. Outlier review | LightGBM | Extra Trees |
| Marickar A A A | IT25101235 | 3. Feature engineering / selection | Random Forest | **Gradient Boosting** ✓ |
| Rasheed A A A | IT25101463 | 4. Encoding & input precision | **Extra Trees** ✓ | LightGBM |
| Nivetha R | IT25101414 | 5. Train/test split & scaling | SVM | XGBoost |
| Jeniviya G A | IT25100689 | 6. Class balancing (SMOTE) | KNN | SVR |

Shared work: integrated group pipeline, supplementary EDA, Linear/Logistic baselines, Stage 9
comparison, final report. Details in [`docs/team.md`](docs/team.md).

---

## Repository map

```text
student-burnout-analysis/
├── README.md
├── requirements.txt
├── data/
│   └── raw/                          original dataset (never modified)
├── notebooks/
│   ├── IT25100604_Data_Cleaning.ipynb        ┐
│   ├── IT25100885_Outlier_Removal.ipynb      │
│   ├── IT25101235_Feature_Engineering.ipynb  │ one preprocessing step per member
│   ├── IT25101463_Encoding.ipynb             │ (run in this order)
│   ├── IT25101414_Scaling.ipynb              │
│   ├── IT25100689_Class_Balancing.ipynb      ┘
│   ├── group_pipeline.ipynb                  integrated group pipeline
│   ├── Supplementary_EDA_Visualizations.ipynb
│   ├── model_training/
│   │   ├── classification/           six member classifiers
│   │   ├── regression/               six member regressors
│   │   └── baselines/                Logistic and Linear Regression reference models
│   └── Stage9_Group_Model_Comparison.ipynb   cross-member comparison and final selection
├── results/
│   ├── outputs/                      cleaned, encoded, split and scaled datasets
│   ├── eda_visualizations/           preprocessing and EDA plots
│   ├── logs/                         written justification for every stage
│   ├── model_results/                CV summaries, tuning grids, test metrics, predictions, comparisons
│   ├── model_visualizations/         confusion matrices, learning curves, comparison charts
│   └── saved_models/                 trained pipelines (.joblib), full- and realistic-input versions
├── reports/
│   ├── final_report/                 submitted report (2026-Y2-S1-MTR-02), .docx and .pdf
│   └── thesis/                       extended thesis-style write-up, .docx and .pdf
├── app/
│   ├── backend/                      FastAPI prediction API + the two deployed model files
│   └── frontend/                     React (Vite) user interface
├── docs/                             methodology, deployment guide, work plan, team details, assignment brief
├── render.yaml                       Render configuration for the free API deployment
├── scripts/                          helper script for the extended comparison tables
└── archive/                          Progress Review I submission and old build scripts
```

`data/raw/`, the `IT…_Technique.ipynb` notebook names, `group_pipeline.ipynb` and
`results/eda_visualizations`, `results/logs`, `results/outputs` follow the repository layout
required in the module's Progress Review I brief
([`docs/assignment_brief/3_progress_review.txt`](docs/assignment_brief/3_progress_review.txt)).
They also match the file names used in the reports.

### Where to start reading

1. [`docs/methodology.md`](docs/methodology.md) — the full pipeline and every key decision on one page.
2. [`notebooks/group_pipeline.ipynb`](notebooks/group_pipeline.ipynb) — how the six preprocessing steps join together.
3. [`notebooks/Stage9_Group_Model_Comparison.ipynb`](notebooks/Stage9_Group_Model_Comparison.ipynb) — how the final models were chosen.
4. [`reports/final_report/2026-Y2-S1-MTR-02.pdf`](reports/final_report/2026-Y2-S1-MTR-02.pdf) — the submitted report.

---

## Pipeline in one picture

```text
raw CSV (2,000 rows, data/raw)
  → 01 data cleaning & validation          (all 2,000 rows kept)
  → 02 IQR outlier review                  (flagged, not deleted)
  → 03 leakage-safe feature selection      (15 direct predictors)
  → 04 encoding + realistic input rounding (full-precision and realistic views)
  → 05 stratified 80/20 split + scaling    (1,600 train / 400 test, random_state=42)
  → 06 class balancing study (SMOTE)       (applied only inside CV folds)
  → 07 integrated group pipeline + validation checks
  → 12 member models, 5-fold CV on training rows only
  → Stage 9 comparison against baselines   → Extra Trees (classification), Gradient Boosting (regression)
```

Rules the whole project follows:

- The test set is never used to choose features, rounding rules, balancing or hyperparameters.
- Encoding, scaling and SMOTE are fitted **inside** each cross-validation fold.
- Every model uses the same row split.
- Only predictors are rounded; targets are never rounded.

---

## How to run

### 1. Notebooks

Python 3.11–3.13.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt jupyterlab
jupyter lab
```

Notebooks find the repository root by themselves, so you can open them from any folder. To
reproduce everything, run them in this order:

1. the six `notebooks/IT…` preprocessing notebooks in the order shown in the map, then
   `notebooks/group_pipeline.ipynb`
2. all notebooks in `notebooks/model_training/classification/`, `regression/` and `baselines/`
3. `notebooks/Stage9_Group_Model_Comparison.ipynb`
4. `python scripts/build_baseline_comparison_tables.py`
5. `notebooks/Supplementary_EDA_Visualizations.ipynb`

All outputs (datasets, models, metrics, figures, logs) are already included, so you only need
to rerun if you change something. The outputs stored inside the notebooks are from the original
runs on a team member's Windows machine, so some printed paths show that machine's folders.

Every notebook was re-executed from top to bottom in this layout (Python 3.13, pinned versions
from `requirements.txt`) with no errors. Ten of the twelve member models, both baselines and the
final selection (Extra Trees, Gradient Boosting) reproduced exactly. The two **XGBoost** notebooks
(IT25100604 classifier, IT25101414 regressor) gave slightly different scores on rerun because
XGBoost results can vary across operating systems and CPUs. The included result files are the
original ones used in the report.

### 2. Prediction app

To put it online for free (Vercel + Render), follow [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

To run it locally, see [`app/README.md`](app/README.md). Short version:

```bash
# terminal 1 — API on http://localhost:8000
cd app/backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8000

# terminal 2 — UI on http://localhost:5173
cd app/frontend
npm install
npm run dev
```

---

## Dataset

`data/raw/student_burnout_sample_2000.csv`: 2,000 students. Column meanings are in
[`results/outputs/data_dictionary.csv`](results/outputs/data_dictionary.csv).
Class distribution of `risk_level`: Low 1,529 · Medium 447 · High 24.

The dataset appears to be educational or synthetic and is not evidence of clinical validity.
