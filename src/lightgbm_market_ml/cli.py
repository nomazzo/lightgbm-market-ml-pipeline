from __future__ import annotations

import argparse
from dataclasses import asdict, replace

from .config import load_config
from .data import generate_synthetic_ohlcv, load_ohlcv_csv
from .evaluate import evaluate_classifier
from .features import build_features, feature_columns
from .labels import add_direction_label
from .report import write_report
from .split import chronological_split
from .train import feature_importance, train_classifier


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a public-safe market-data ML pipeline demo.")
    parser.add_argument("--config", default=None, help="Path to YAML config.")
    parser.add_argument("--input-csv", default=None, help="Optional OHLCV CSV. If omitted, synthetic data is generated.")
    parser.add_argument("--output-dir", default=None, help="Output directory for reports.")
    parser.add_argument("--n-rows", type=int, default=None, help="Synthetic row count.")
    parser.add_argument("--horizon", type=int, default=None, help="Future-return label horizon.")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)
    if args.input_csv is not None:
        cfg = replace(cfg, input_csv=args.input_csv)
    if args.output_dir is not None:
        cfg = replace(cfg, output_dir=args.output_dir)
    if args.n_rows is not None:
        cfg = replace(cfg, n_rows=args.n_rows)
    if args.horizon is not None:
        cfg = replace(cfg, horizon=args.horizon)

    # 入力CSVがなければsynthetic dataで完結する。公開版は秘密データなしで動くことを優先する。
    if cfg.input_csv:
        raw = load_ohlcv_csv(cfg.input_csv)
    else:
        raw = generate_synthetic_ohlcv(cfg.n_rows, seed=cfg.lightgbm.random_state)

    # 未来を参照する処理はlabel作成後に閉じ、split前に欠損を落として境界をわかりやすくする。
    df = build_features(raw, lags=cfg.lags, windows=cfg.windows)
    df = add_direction_label(df, horizon=cfg.horizon, threshold=cfg.threshold)
    df = df.dropna().reset_index(drop=True)

    splits = chronological_split(df, train_ratio=cfg.train_ratio, val_ratio=cfg.val_ratio, gap=cfg.gap)
    cols = feature_columns(df)
    model, train_meta = train_classifier(splits.train, splits.validation, cols, cfg.lightgbm)
    metrics = evaluate_classifier(model, splits.test, cols)
    importance = feature_importance(model, cols)

    json_path, md_path = write_report(
        cfg.output_dir,
        config=asdict(cfg),
        train_meta=train_meta,
        metrics=metrics,
        importance=importance,
    )

    print(f"model={train_meta.get('model_type')}")
    print(f"test_f1={metrics.get('f1'):.4f}")
    print(f"report_json={json_path}")
    print(f"report_md={md_path}")


if __name__ == "__main__":
    main()
