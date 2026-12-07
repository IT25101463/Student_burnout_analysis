> **Historical notes.** This file was written when the backend and frontend shared one
> `deployment/` folder. They now live in `app/backend/` and `app/frontend/`; see
> [`README.md`](README.md) for current run instructions.

# Student Burnout Predictor deployment

This folder contains a React user interface and FastAPI prediction service connected to the final
Student Burnout Analysis pipelines.

## Models used

| Task | Model | Saved pipeline |
|---|---|---|
| Risk classification | Logistic Regression | `models/logistic_classification_realistic.joblib` |
| Burnout-score regression | Gradient Boosting | `models/gradient_boosting_regression_realistic.joblib` |

Logistic Regression was selected as the strongest overall classifier after including the README
baseline in the realistic-input cross-validation comparison. Gradient Boosting remained the most
defensible regressor because it combined competitive CV RMSE with a smaller overfitting gap.

## What was changed from `deployment.zip`

- Replaced the older Extra Trees classifier with the selected Logistic Regression classifier.
- Bundled clean copies of the two realistic-input model pipelines under `models/`.
- Corrected model paths so the API does not depend on a particular parent project directory.
- Added server-side validation for all 15 predictors and the three accepted gender categories.
- Added server-side realistic-input quantization, even if a caller bypasses the browser controls.
- Kept one-hot encoding and standardization inside the saved training-fitted pipelines.
- Returned probabilities in the consistent order Low, Medium, High.
- Added preprocessing and model metadata to health and prediction responses.
- Improved frontend display text and readable validation errors.
- Excluded `.venv`, `node_modules`, build output and Python cache files from version control.
- Added an API smoke test.

The original ZIP included `.venv`, `node_modules`, and compiled `dist` files. They were deliberately
not copied into this clean deployment folder. Recreate dependencies using the commands below.

## How preprocessing works

The UI sends one row containing the 15 raw user-entered predictors. The API processes it as follows:

```text
React form
   -> FastAPI range/category validation
   -> realistic input rounding
   -> saved pipeline OneHotEncoder for gender
   -> saved pipeline StandardScaler fitted on training rows
   -> trained model
   -> risk probabilities and predicted burnout score
```

The API does **not** calculate new scaling statistics from the user input. Calling `fit` at
deployment time would be incorrect and would make predictions inconsistent with training. The
saved pipelines already contain the means, standard deviations, gender categories, and trained
estimators learned from training data only.

Realistic precision rules applied before the pipelines:

- age and academic year: integers;
- study, sleep, physical-activity and screen hours: nearest 0.5 hour;
- survey ratings: nearest whole number;
- academic performance: nearest 0.1 point;
- targets are never supplied by the user or used as predictors.

## Project structure

```text
deployment/
|-- models/
|   |-- logistic_classification_realistic.joblib
|   `-- gradient_boosting_regression_realistic.joblib
|-- src/
|   |-- App.jsx
|   |-- api.js
|   |-- main.jsx
|   |-- model.js
|   `-- styles.css
|-- server.py
|-- test_server.py
|-- requirements.txt
|-- package.json
`-- .env.example
```

## 1. Start the prediction API

Use Python 3.11 or 3.12. From PowerShell:

```powershell
cd deployment
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn server:app --reload --port 8000
```

Useful endpoints:

- API health: `http://localhost:8000/health`
- Interactive API documentation: `http://localhost:8000/docs`

## 2. Start the React UI

In a second terminal:

```powershell
cd deployment
npm install
npm run dev
```

Open `http://localhost:5173`.

The default API address is `http://localhost:8000`. To change it, copy `.env.example` to `.env`
and update `VITE_API_BASE_URL`.

## Testing

After installing the Python requirements:

```powershell
python -m unittest -v test_server.py
```

To verify the frontend production build:

```powershell
npm run build
```

## API request example

`POST /predict`

```json
{
  "age": 21,
  "gender": "Female",
  "academic_year": 2,
  "study_hours_per_day": 4.5,
  "exam_pressure": 5,
  "academic_performance": 72.0,
  "stress_level": 5,
  "anxiety_score": 3,
  "depression_score": 2,
  "sleep_hours": 7,
  "physical_activity": 1.5,
  "social_support": 6,
  "screen_time": 5,
  "financial_stress": 4,
  "family_expectation": 5
}
```

The response contains `risk_level`, `burnout_score`, Low/Medium/High probabilities, model names,
and preprocessing information.

## Important limitations

- This is an educational screening demonstration, not a medical diagnosis.
- The complete dataset contains only 24 High-risk students, including only five in the final test
  set. High-risk probabilities are therefore uncertain.
- The risk classifier and score regressor are separate models. Their outputs can occasionally look
  slightly inconsistent and should not be treated as clinical truth.
- The UI's “highest reported pressure signals” are descriptive summaries of entered values, not
  model explanations or causal findings.
- Do not store sensitive student responses without informed consent, security controls, and an
  approved data-retention policy.
