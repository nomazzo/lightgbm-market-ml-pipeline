import unittest

from lightgbm_market_ml.data import generate_synthetic_ohlcv
from lightgbm_market_ml.labels import add_direction_label


class LabelTests(unittest.TestCase):
    def test_future_return_uses_requested_horizon(self):
        df = generate_synthetic_ohlcv(20)
        labeled = add_direction_label(df, horizon=3)
        expected = df.loc[3, "close"] / df.loc[0, "close"] - 1.0
        self.assertAlmostEqual(labeled.loc[0, "future_return"], expected)
        self.assertTrue(labeled.tail(3)["y"].isna().all())


if __name__ == "__main__":
    unittest.main()
