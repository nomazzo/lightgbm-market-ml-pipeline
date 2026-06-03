from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class LightGBMParams:
    objective: str = "binary"
    learning_rate: float = 0.05
    num_leaves: int = 31
    n_estimators: int = 200
    min_child_samples: int = 20
    subsample: float = 0.9
    colsample_bytree: float = 0.9
    random_state: int = 42


@dataclass(frozen=True)
class PipelineConfig:
    symbol: str = "BTCUSDT_SAMPLE"
    input_csv: str | None = None
    output_dir: str = "reports"
    n_rows: int = 600
    horizon: int = 3
    threshold: float = 0.0
    train_ratio: float = 0.6
    val_ratio: float = 0.2
    gap: int = 3
    lags: tuple[int, ...] = (1, 2, 3, 5)
    windows: tuple[int, ...] = (5, 10, 20)
    lightgbm: LightGBMParams = field(default_factory=LightGBMParams)


def load_config(path: str | Path | None) -> PipelineConfig:
    if path is None:
        return PipelineConfig()

    import yaml

    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    lgbm_raw: dict[str, Any] = raw.pop("lightgbm", {}) or {}
    return PipelineConfig(
        **raw,
        lightgbm=LightGBMParams(**lgbm_raw),
    )
