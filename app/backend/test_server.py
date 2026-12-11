import importlib
import math
import os
import unittest

try:
    import httpx  # noqa: F401  (needed by FastAPI TestClient)
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False

from server import FEATURE_ORDER, StudentSignals, health, make_prediction, realistic_inputs


VALID_INPUT = {
    "age": 21,
    "gender": "Female",
    "academic_year": 2,
    "study_hours_per_day": 4.6,
    "exam_pressure": 5.2,
    "academic_performance": 72.04,
    "stress_level": 5.1,
    "anxiety_score": 3.2,
    "depression_score": 2.1,
    "sleep_hours": 6.8,
    "physical_activity": 1.6,
    "social_support": 6.2,
    "screen_time": 5.1,
    "financial_stress": 4.2,
    "family_expectation": 5.1,
}


class PredictionApiTests(unittest.TestCase):
    def setUp(self):
        self.signals = StudentSignals(**VALID_INPUT)

    def test_health_reports_models_and_pipeline_preprocessing(self):
        response = health()
        self.assertEqual(response["status"], "ready")
        self.assertEqual(response["models"]["classification"], "Logistic Regression")
        self.assertEqual(response["models"]["regression"], "Gradient Boosting")
        self.assertEqual(response["preprocessing"]["classifier_pipeline_steps"], ["preprocess", "model"])

    def test_realistic_precision_is_applied_in_feature_order(self):
        normalized = realistic_inputs(self.signals)
        self.assertEqual(list(normalized), FEATURE_ORDER)
        self.assertEqual(normalized["study_hours_per_day"], 4.5)
        self.assertEqual(normalized["exam_pressure"], 5.0)
        self.assertEqual(normalized["academic_performance"], 72.0)
        self.assertEqual(normalized["sleep_hours"], 7.0)

    def test_prediction_has_valid_outputs(self):
        response = make_prediction(self.signals)
        self.assertIn(response["risk_level"], {"Low", "Medium", "High"})
        self.assertGreaterEqual(response["burnout_score"], 0.0)
        self.assertLessEqual(response["burnout_score"], 10.0)
        self.assertEqual(list(response["probabilities"]), ["Low", "Medium", "High"])
        self.assertTrue(math.isclose(sum(response["probabilities"].values()), 1.0, abs_tol=0.001))
        self.assertTrue(response["preprocessing"]["rounding_applied"])


@unittest.skipUnless(HAS_HTTPX, "install requirements-dev.txt to run HTTP tests")
class HttpTests(unittest.TestCase):
    def make_client(self, **env):
        import server
        old = {key: os.environ.get(key) for key in env}
        os.environ.update(env)
        try:
            module = importlib.reload(server)
        finally:
            for key, value in old.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
        from fastapi.testclient import TestClient
        return TestClient(module.app)

    def test_root_and_predict_over_http(self):
        client = self.make_client()
        self.assertEqual(client.get("/").json()["status"], "running")
        response = client.post("/predict", json=VALID_INPUT)
        self.assertEqual(response.status_code, 200)
        self.assertIn(response.json()["risk_level"], {"Low", "Medium", "High"})

    def test_invalid_input_is_rejected(self):
        client = self.make_client()
        self.assertEqual(client.post("/predict", json={**VALID_INPUT, "age": 99}).status_code, 422)

    def test_cors_allows_configured_origin_only(self):
        client = self.make_client(ALLOWED_ORIGINS="https://burnout-demo.vercel.app")
        allowed = client.options("/predict", headers={
            "Origin": "https://burnout-demo.vercel.app", "Access-Control-Request-Method": "POST"})
        blocked = client.options("/predict", headers={
            "Origin": "https://evil.example.com", "Access-Control-Request-Method": "POST"})
        self.assertEqual(allowed.headers.get("access-control-allow-origin"), "https://burnout-demo.vercel.app")
        self.assertIsNone(blocked.headers.get("access-control-allow-origin"))

    def test_rate_limit_returns_429(self):
        client = self.make_client(RATE_LIMIT_PER_MINUTE="3")
        codes = [client.post("/predict", json=VALID_INPUT).status_code for _ in range(4)]
        self.assertEqual(codes, [200, 200, 200, 429])


if __name__ == "__main__":
    unittest.main()
