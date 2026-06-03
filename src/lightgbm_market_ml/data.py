from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = ("datetime", "open", "high", "low", "close", "volume")


def load_ohlcv_csv(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing required columns: {missing}")
    df = df.copy()
    # 時系列splitで順序が崩れないよう、読み込み時点でUTC時刻へ正規化しておく。
    df["datetime"] = pd.to_datetime(df["datetime"], utc=True)
    return df.sort_values("datetime").reset_index(drop=True)


def generate_synthetic_ohlcv(n_rows: int = 600, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dt = pd.date_range("2024-01-01", periods=n_rows, freq="min", tz="UTC")

    # 公開版では実データを含めないため、価格系列だけをそれらしく生成する。
    drift = 0.00002
    noise = rng.normal(0.0, 0.0015, n_rows)
    close = 100.0 * np.exp(np.cumsum(drift + noise))
    open_ = np.r_[close[0], close[:-1]]
    spread = np.abs(rng.normal(0.0008, 0.0003, n_rows))
    high = np.maximum(open_, close) * (1.0 + spread)
    low = np.minimum(open_, close) * (1.0 - spread)
    volume = rng.lognormal(mean=8.0, sigma=0.4, size=n_rows)

    return pd.DataFrame(
        {
            "datetime": dt,
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
        }
    )
