import unittest

from lightgbm_market_ml.config import LightGBMParams
from lightgbm_market_ml.data import generate_synthetic_ohlcv
from lightgbm_market_ml.features import build_features, feature_columns
from lightgbm_market_ml.labels import add_direction_label
from lightgbm_market_ml.split import chronological_split
from lightgbm_market_ml.train import train_classifier


class TrainTests(unittest.TestCase):
    def test_train_classifier_returns_model_meta(self):
        df = add_direction_label(build_features(generate_synthetic_ohlcv(180)), horizon=3)
        df = df.dropna().reset_index(drop=True)
        split = chronological_split(df, train_ratio=0.6, val_ratio=0.2, gap=3)
        cols = feature_columns(df)
        model, meta = train_classifier(
            split.train,
            split.validation,
            cols,
            LightGBMParams(n_estimators=20),
        )
        self.assertTrue(hasattr(model, "predict"))
        self.assertIn("model_type", meta)


if __name__ == "__main__":
    unittest.main()
