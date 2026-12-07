# Prediction app

A FastAPI backend serves two trained pipelines; a React (Vite) frontend collects the 15 inputs
and shows the predicted risk level, burnout score and class probabilities.

```text
app/
├── backend/
│   ├── server.py            FastAPI app: /health and /predict
│   ├── test_server.py       API smoke tests
│   ├── requirements.txt
│   └── models/
│       ├── logistic_classification_realistic.joblib       (= results/saved_models/baseline_logistic_classification_realistic.joblib)
│       └── gradient_boosting_regression_realistic.joblib  (= results/saved_models/IT25101235_GradientBoosting_regression_realistic.joblib)
├── frontend/
│   ├── index.html
│   ├── package.json, package-lock.json, vite.config.js
│   ├── .env.example         VITE_API_BASE_URL=http://localhost:8000
│   └── src/                 App.jsx, api.js, model.js, main.jsx, styles.css
└── DEPLOYMENT_NOTES.md      original notes on how the deployment was prepared
```

The two model files are byte-for-byte copies of files in the `results/saved_models/` folder. They
are duplicated here so the backend can be deployed on its own.

## Which models the app uses

| Task | Model in the app | Model selected in the Stage 9 comparison |
|---|---|---|
| Risk level | Logistic Regression (group baseline) | Extra Trees (IT25101463) |
| Burnout score | Gradient Boosting (IT25101235) | Gradient Boosting (IT25101235) |

The classifier differs from the Stage 9 recommendation. Logistic Regression has the highest
realistic-input CV macro F1 (0.655 vs 0.631) but a lower test macro F1 (0.572 vs 0.623). To serve
Extra Trees instead, copy `results/saved_models/IT25101463_ExtraTrees_classification_realistic.joblib` into
`backend/models/` and change `CLASSIFIER_PATH` and the model names in `server.py` and
`test_server.py`.

## Run locally

Backend (Python 3.11+), from `app/backend`:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

- Health check: http://localhost:8000/health
- Interactive API docs: http://localhost:8000/docs
- Tests: `python -m unittest -v test_server.py`

Frontend (Node 20.19+ or 22+), from `app/frontend` in a second terminal:

```bash
npm install
npm run dev          # http://localhost:5173
npm run build        # production build into dist/
```

To point the UI at a different API, copy `.env.example` to `.env` and change
`VITE_API_BASE_URL`.

## How a prediction is processed

```text
React form
  → FastAPI range and category validation (15 predictors)
  → realistic input rounding (same rules as training)
  → saved pipeline: OneHotEncoder(gender) + StandardScaler fitted on training rows only
  → model
  → risk level, Low/Medium/High probabilities, burnout score clipped to 0–10
```

Before hosting, note that `server.py` only allows browser requests (CORS) from
`localhost:5173`. Add the hosted frontend's address to `allow_origins`.

## Limitations

- Educational screening demonstration only, not a medical diagnosis.
- Only 24 High-risk students in the whole dataset (5 in the test set), so High-risk
  probabilities are uncertain.
- The classifier and regressor are separate models and can occasionally disagree.
- Do not store real student responses without consent, security controls and a retention policy.
