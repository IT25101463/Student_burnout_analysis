import math
import unittest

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


if __name__ == "__main__":
    unittest.main()
