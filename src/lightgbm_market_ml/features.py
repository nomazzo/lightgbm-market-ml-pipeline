from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd


BASE_COLUMNS = {"datetime", "open", "high", "low", "close", "volume"}


def build_features(
    df: pd.DataFrame,
    *,
    lags: Iterable[int] = (1, 2, 3, 5),
    windows: Iterable[int] = (5, 10, 20),
) -> pd.DataFrame:
    out = df.copy()
    close = out["close"].astype(float)
    high = out["high"].astype(float)
    low = out["low"].astype(float)
    open_ = out["open"].astype(float)
    volume = out["volume"].astype(float)

    # まずはOHLCVだけから作れる、レビューしやすい基本特徴量に絞る。
    out["return_1"] = np.log(close / close.shift(1))
    out["range_pct"] = (high - low) / close
    out["oc_return"] = np.log(close / open_)
    out["volume_change"] = np.log(volume / volume.shift(1))

    # 時間帯や曜日は、市場データでは効きやすい一方で未来情報を使わない安全な特徴量。
    dt = pd.to_datetime(out["datetime"], utc=True)
    out["hour"] = dt.dt.hour
    out["day_of_week"] = dt.dt.dayofweek

    for window in windows:
        w = int(window)
        ma = close.rolling(w).mean()
        std = close.rolling(w).std()
        # rolling特徴量は現在までの足だけを使う。未来方向のshiftはlabels.py側に閉じ込める。
        out[f"volatility_{w}"] = out["return_1"].rolling(w).std()
        out[f"momentum_{w}"] = close / close.shift(w) - 1.0
        out[f"ma_gap_{w}"] = close / ma - 1.0
        out[f"bb_z_{w}"] = (close - ma) / std.replace(0.0, np.nan)
        out[f"volume_z_{w}"] = (volume - volume.rolling(w).mean()) / volume.rolling(w).std().replace(0.0, np.nan)

    lag_sources = [
        "return_1",
        "range_pct",
        "oc_return",
        "volume_change",
    ]
    for window in windows:
        lag_sources.extend([f"volatility_{int(window)}", f"momentum_{int(window)}", f"ma_gap_{int(window)}"])

    # lag featureを明示的に作って、モデルが直近の変化を見られるようにする。
    for col in lag_sources:
        if col not in out.columns:
            continue
        for lag in lags:
            out[f"{col}_lag_{int(lag)}"] = out[col].shift(int(lag))

    return out


def feature_columns(df: pd.DataFrame, *, label_cols: Iterable[str] = ("y", "future_return")) -> list[str]:
    excluded = BASE_COLUMNS | set(label_cols)
    cols: list[str] = []
    for col in df.columns:
        # labelや生OHLCVを混ぜず、数値化済みの説明変数だけを学習に渡す。
        if col in excluded:
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            cols.append(col)
    return cols
