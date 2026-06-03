import unittest

from lightgbm_market_ml.data import generate_synthetic_ohlcv
from lightgbm_market_ml.features import build_features, feature_columns
from lightgbm_market_ml.labels import add_direction_label


class FeatureTests(unittest.TestCase):
    def test_build_features_adds_lagged_columns(self):
        df = generate_synthetic_ohlcv(80)
        featured = build_features(df, lags=(1, 3), windows=(5,))
        self.assertIn("return_1_lag_1", featured.columns)
        self.assertIn("momentum_5_lag_3", featured.columns)

    def test_feature_columns_excludes_labels_and_ohlcv(self):
        df = add_direction_label(build_features(generate_synthetic_ohlcv(80)), horizon=3)
        cols = feature_columns(df)
        self.assertNotIn("close", cols)
        self.assertNotIn("y", cols)
        self.assertIn("return_1", cols)


if __name__ == "__main__":
    unittest.main()
