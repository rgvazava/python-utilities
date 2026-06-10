import unittest

from romantic_weather_app import build_forecast, comfort_score, demo_weather


class LoveForecastTests(unittest.TestCase):
    def test_demo_forecast_is_stable_and_personalized(self):
        first = build_forecast(demo_weather("Portland", "imperial"), "Luna")
        second = build_forecast(demo_weather("Portland", "imperial"), "Luna")

        self.assertEqual(first, second)
        self.assertIn("Love Forecast for Luna", first)
        self.assertIn("Pocket surprise", first)
        self.assertIn("68.9°F", first)
        self.assertIn("Wind: 5.6 mph", first)

    def test_metric_demo_uses_metric_labels(self):
        forecast = build_forecast(demo_weather("Portland", "metric"), "my love")

        self.assertIn("21.0°C", forecast)
        self.assertIn("Wind: 9.0 km/h", forecast)

    def test_comfort_score_stays_in_expected_range(self):
        score = comfort_score(demo_weather("Portland", "imperial"))

        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)


if __name__ == "__main__":
    unittest.main()
