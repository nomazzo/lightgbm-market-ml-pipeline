from __future__ import annotations

import numpy as np
import pandas as pd


def add_direction_label(df: pd.DataFrame, *, horizon: int = 3, threshold: float = 0.0) -> pd.DataFrame:
    if horizon <= 0:
        raise ValueError("horizon must be positive")

    out = df.copy()
    # 未来価格を参照する処理はここだけに集約し、特徴量生成側へ漏らさない。
    future_return = out["close"].shift(-horizon) / out["close"] - 1.0
    out["future_return"] = future_return
    out["y"] = np.where(future_return > threshold, 1.0, 0.0)
    # 最後のhorizon本は答えが作れないため、学習前に落とせるようNaNにしておく。
    out.loc[future_return.isna(), "y"] = np.nan
    return out
