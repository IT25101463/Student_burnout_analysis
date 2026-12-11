# Prediction app

A FastAPI backend serves two trained pipelines; a React (Vite) frontend collects the 15 inputs
and shows the predicted risk level, burnout score and class probabilities.

```text
app/
├── backend/
│   ├── server.py            FastAPI app: /health and /predict
│   ├── test_server.py       API tests (predictions, validation, CORS, rate limit)
│   ├── requirements.txt
│   ├── requirements-dev.txt adds httpx for the HTTP tests
│   └── models/
│       ├── logistic_classification_realistic.joblib       (= results/saved_models/baseline_logistic_classification_realistic.joblib)
│       └── gradient_boosting_regression_realistic.joblib  (= results/saved_models/IT25101235_GradientBoosting_regression_realistic.joblib)
├── frontend/
│   ├── index.html
│   ├── package.json, package-lock.json, vite.config.js
│   ├── vercel.json          build settings for Vercel
│   ├── .env.example         VITE_API_BASE_URL=http://localhost:8000
│   ├── public/favicon.svg
│   └── src/
│       ├── App.jsx          page layout: hero, check-in, how it works, about
│       ├── model.js         the 15 questions, their ranges, steps and result wording
│       ├── api.js           calls to the API, including the wait for a sleeping server
│       ├── styles.css       dark theme, glass surfaces, animations, responsive rules
│       └── components/
│           ├── Nav.jsx          glass navigation bar with server status
│           ├── EnergyRing.jsx   15-segment ring: intro, progress and score gauge
│           ├── CheckIn.jsx      step-by-step form, review screen, submission
│           ├── Fields.jsx       slider and choice inputs
│           ├── Result.jsx       risk level, probabilities, support lines
│           └── Footer.jsx       educational-use and synthetic-data disclaimer
└── DEPLOYMENT_NOTES.md      original notes on how the deployment was prepared
```

## The interface

- **Dark theme** with a slowly drifting aurora background; the navigation bar and the
  check-in panel are frosted glass.
- **Step-by-step check-in:** five steps of three questions, then a review screen. Every
  question starts unanswered and **Continue** only moves on once all three are set; missing
  ones are highlighted. Sliders and choice buttons cannot leave the allowed range, and a typed
  value is snapped into range with a note, so the API never rejects a submission.
- **Energy ring:** one segment lights up per answered question; on the result screen it turns
  into the burnout score gauge. On phones a slim 15-segment strip at the top of the panel
  shows progress instead.
- **Result:** risk level, burnout score, the model's probability for each level, the answers
  that weighed most, and Sri Lankan helplines (1333, 1926), shown more prominently for medium
  and high risk.
- **Inter** variable font, bundled with the app (no Google Fonts request), smooth scrolling,
  keyboard focus styles. Animations switch off for people who set "reduce motion".
- The footer states the app is for education only, not for medical use, and that the models
  were trained on a synthetic dataset.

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
- Tests: `pip install -r requirements-dev.txt` then `python -m unittest -v test_server.py`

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

## Hosting

Free hosting setup: the frontend on Vercel and the API on Render. Step-by-step guide:
[`docs/DEPLOYMENT.md`](../docs/DEPLOYMENT.md).

The API reads these environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | comma-separated frontend addresses allowed to call the API (CORS) |
| `ALLOWED_ORIGIN_REGEX` | not set | optional pattern, e.g. for Vercel preview URLs |
| `RATE_LIMIT_PER_MINUTE` | `30` | predictions allowed per visitor IP per minute; `0` turns it off |
| `BURNOUT_MODEL_DIR` | `./models` | folder holding the two `.joblib` files |

The frontend reads `VITE_API_BASE_URL` at build time. If the API is asleep (free plan), the UI
shows "Waking up server…" and retries for up to 90 seconds.

## Limitations

- Educational screening demonstration only, not a medical diagnosis.
- Only 24 High-risk students in the whole dataset (5 in the test set), so High-risk
  probabilities are uncertain.
- The classifier and regressor are separate models and can occasionally disagree.
- Do not store real student responses without consent, security controls and a retention policy.
