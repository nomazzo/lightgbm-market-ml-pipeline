from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score


def predict_probability(model: Any, x: pd.DataFrame) -> np.ndarray:
    if hasattr(model, "predict_proba"):
        return model.predict_proba(x)[:, 1]
    # fallback modelなどで確率が取れない場合も、評価フロー自体は止めない。
    pred = model.predict(x)
    return np.asarray(pred, dtype=float)


def evaluate_classifier(model: Any, df: pd.DataFrame, feature_cols: list[str], *, threshold: float = 0.5) -> dict[str, float]:
    use = df[feature_cols + ["y", "future_return"]].replace([float("inf"), float("-inf")], pd.NA).dropna()
    if use.empty:
        raise ValueError("no usable rows for evaluation")

    x = use[feature_cols].astype("float32")
    y_true = use["y"].astype(int)
    proba = predict_probability(model, x)
    y_pred = (proba >= threshold).astype(int)

    # ここでのreturn系指標はサンプル確認用。本番成績や売買シグナルの主張には使わない。
    metrics = {
        "rows": float(len(use)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "positive_rate": float(y_pred.mean()),
        "avg_future_return_when_long": float(use.loc[y_pred == 1, "future_return"].mean()) if y_pred.sum() else 0.0,
    }
    if len(set(y_true)) == 2:
        metrics["auc"] = float(roc_auc_score(y_true, proba))
    return metrics
