"""FastAPI bridge between the React UI and the trained scikit-learn pipelines."""

from pathlib import Path
from typing import Literal
import os

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field


APP_ROOT = Path(__file__).resolve().parent
MODEL_DIR = Path(os.getenv("BURNOUT_MODEL_DIR", APP_ROOT / "models"))
CLASSIFIER_PATH = MODEL_DIR / "logistic_classification_realistic.joblib"
REGRESSOR_PATH = MODEL_DIR / "gradient_boosting_regression_realistic.joblib"

for model_path in (CLASSIFIER_PATH, REGRESSOR_PATH):
    if not model_path.exists():
        raise RuntimeError(f"Required model file is missing: {model_path}")

# These joblib objects are complete pipelines. Their preprocessing steps contain the
# OneHotEncoder and StandardScaler fitted on the training rows only.
CLASSIFIER = joblib.load(CLASSIFIER_PATH)
REGRESSOR = joblib.load(REGRESSOR_PATH)

FEATURE_ORDER = [
    "age",
    "gender",
    "academic_year",
    "study_hours_per_day",
    "exam_pressure",
    "academic_performance",
    "stress_level",
    "anxiety_score",
    "depression_score",
    "sleep_hours",
    "physical_activity",
    "social_support",
    "screen_time",
    "financial_stress",
    "family_expectation",
]

HALF_HOUR_FIELDS = {
    "study_hours_per_day",
    "sleep_hours",
    "physical_activity",
    "screen_time",
}
INTEGER_RATING_FIELDS = {
    "exam_pressure",
    "stress_level",
    "anxiety_score",
    "depression_score",
    "social_support",
    "financial_stress",
    "family_expectation",
}


class StudentSignals(BaseModel):
    model_config = ConfigDict(extra="forbid")

    age: int = Field(ge=17, le=29)
    gender: Literal["Female", "Male", "Other"]
    academic_year: int = Field(ge=1, le=4)
    study_hours_per_day: float = Field(ge=0, le=11.5)
    exam_pressure: float = Field(ge=1, le=10)
    academic_performance: float = Field(ge=50, le=90)
    stress_level: float = Field(ge=0, le=10)
    anxiety_score: float = Field(ge=0, le=8)
    depression_score: float = Field(ge=0, le=7)
    sleep_hours: float = Field(ge=3, le=10)
    physical_activity: float = Field(ge=0, le=7)
    social_support: float = Field(ge=0, le=10)
    screen_time: float = Field(ge=1, le=11.5)
    financial_stress: float = Field(ge=0, le=10)
    family_expectation: float = Field(ge=0, le=10)


def quantize(value: float, step: float) -> float:
    """Round to a model-approved input resolution, avoiding binary-float noise."""

    decimals = 1 if step in {0.1, 0.5} else 0
    return round(round(float(value) / step) * step, decimals)


def realistic_inputs(signals: StudentSignals) -> dict:
    """Apply the same user-input precision rules used for realistic model training."""

    values = signals.model_dump()
    for field in HALF_HOUR_FIELDS:
        values[field] = quantize(values[field], 0.5)
    for field in INTEGER_RATING_FIELDS:
        values[field] = quantize(values[field], 1.0)
    values["academic_performance"] = quantize(values["academic_performance"], 0.1)
    return {feature: values[feature] for feature in FEATURE_ORDER}


def pipeline_steps(model) -> list[str]:
    return list(model.named_steps) if hasattr(model, "named_steps") else []


app = FastAPI(title="Burnout Lens Prediction API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health():
    return {
        "status": "ready",
        "models": {
            "classification": "Logistic Regression",
            "regression": "Gradient Boosting",
        },
        "preprocessing": {
            "realistic_input_rounding": True,
            "classifier_pipeline_steps": pipeline_steps(CLASSIFIER),
            "regressor_pipeline_steps": pipeline_steps(REGRESSOR),
        },
    }


@app.post("/predict")
def make_prediction(signals: StudentSignals):
    normalized = realistic_inputs(signals)
    frame = pd.DataFrame([normalized], columns=FEATURE_ORDER)

    # predict()/predict_proba() invoke each fitted pipeline's encoder and scaler
    # before the estimator. The API never fits preprocessing on user data.
    risk = str(CLASSIFIER.predict(frame)[0])
    raw_score = float(REGRESSOR.predict(frame)[0])
    score = max(0.0, min(10.0, raw_score))

    raw_probabilities = dict(zip(CLASSIFIER.classes_, CLASSIFIER.predict_proba(frame)[0]))
    probabilities = {
        label: round(float(raw_probabilities.get(label, 0.0)), 4)
        for label in ("Low", "Medium", "High")
    }

    return {
        "risk_level": risk,
        "burnout_score": round(score, 2),
        "probabilities": probabilities,
        "models": {
            "classification": "Logistic Regression",
            "regression": "Gradient Boosting",
        },
        "preprocessing": {
            "input_precision": "realistic",
            "rounding_applied": True,
            "encoding_and_scaling": "inside saved training-fitted pipelines",
        },
        "normalized_inputs": normalized,
        "disclaimer": "Educational screening estimate only; not a medical diagnosis.",
    }
