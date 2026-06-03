from __future__ import annotations

from dataclasses import asdict
from typing import Any

import pandas as pd

from .config import LightGBMParams


def _clean_xy(df: pd.DataFrame, feature_cols: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    # rollingやshiftで生じたNaN/infは、モデルへ渡す直前にまとめて除外する。
    use = df[feature_cols + ["y"]].replace([float("inf"), float("-inf")], pd.NA).dropna()
    if use.empty:
        raise ValueError("no usable rows after dropping NA values")
    return use[feature_cols].astype("float32"), use["y"].astype(int)


def train_classifier(
    train_df: pd.DataFrame,
    validation_df: pd.DataFrame,
    feature_cols: list[str],
    params: LightGBMParams,
) -> tuple[Any, dict[str, Any]]:
    x_train, y_train = _clean_xy(train_df, feature_cols)
    x_val, y_val = _clean_xy(validation_df, feature_cols)

    try:
        import lightgbm as lgb
        from lightgbm import LGBMClassifier

        # 実案件で使う想定の本線。validationでearly stoppingし、testは最後まで触らない。
        model = LGBMClassifier(**asdict(params), n_jobs=-1)
        model.fit(
            x_train,
            y_train,
            eval_set=[(x_val, y_val)],
            eval_metric="binary_logloss",
            callbacks=[lgb.early_stopping(30, verbose=False)],
        )
        meta = {
            "model_type": "lightgbm.LGBMClassifier",
            "best_iteration": int(getattr(model, "best_iteration_", 0) or 0),
        }
        return model, meta
    except ModuleNotFoundError:
        from sklearn.ensemble import HistGradientBoostingClassifier

        # README確認用のfallback。公開サンプルをLightGBM未導入環境でも一通り動かすために置く。
        model = HistGradientBoostingClassifier(
            learning_rate=params.learning_rate,
            max_iter=params.n_estimators,
            random_state=params.random_state,
        )
        model.fit(x_train, y_train)
        meta = {
            "model_type": "sklearn.HistGradientBoostingClassifier",
            "note": "lightgbm is not installed; sklearn fallback was used for the offline demo",
        }
        return model, meta


def feature_importance(model: Any, feature_cols: list[str]) -> list[dict[str, float | str]]:
    # LightGBMならimportanceを出し、fallback modelではレポート形だけを維持する。
    if hasattr(model, "feature_importances_"):
        values = list(getattr(model, "feature_importances_"))
    elif hasattr(model, "booster_"):
        values = list(model.booster_.feature_importance(importance_type="gain"))
    else:
        values = [0.0 for _ in feature_cols]

    rows = [
        {"feature": feature, "importance": float(value)}
        for feature, value in zip(feature_cols, values)
    ]
    return sorted(rows, key=lambda row: row["importance"], reverse=True)
