from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class SplitFrames:
    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame


def chronological_split(
    df: pd.DataFrame,
    *,
    train_ratio: float = 0.6,
    val_ratio: float = 0.2,
    gap: int = 0,
) -> SplitFrames:
    if not 0.0 < train_ratio < 1.0:
        raise ValueError("train_ratio must be between 0 and 1")
    if not 0.0 < val_ratio < 1.0:
        raise ValueError("val_ratio must be between 0 and 1")
    if train_ratio + val_ratio >= 1.0:
        raise ValueError("train_ratio + val_ratio must be less than 1")
    if gap < 0:
        raise ValueError("gap must be zero or positive")

    n = len(df)
    train_end = int(n * train_ratio)
    # ラベルhorizonやrolling特徴量の境界影響を避けるため、split間にgapを置けるようにする。
    val_start = train_end + gap
    val_end = val_start + int(n * val_ratio)
    test_start = val_end + gap

    if train_end <= 0 or val_start >= n or test_start >= n:
        raise ValueError("not enough rows for requested split")

    return SplitFrames(
        train=df.iloc[:train_end].copy(),
        validation=df.iloc[val_start:val_end].copy(),
        test=df.iloc[test_start:].copy(),
    )
