import unittest

from lightgbm_market_ml.data import generate_synthetic_ohlcv
from lightgbm_market_ml.split import chronological_split


class SplitTests(unittest.TestCase):
    def test_chronological_split_respects_gap(self):
        df = generate_synthetic_ohlcv(100)
        split = chronological_split(df, train_ratio=0.6, val_ratio=0.2, gap=3)
        self.assertEqual(len(split.train), 60)
        self.assertEqual(split.validation.index[0], 63)
        self.assertEqual(split.test.index[0], 86)


if __name__ == "__main__":
    unittest.main()
