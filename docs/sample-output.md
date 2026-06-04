# サンプル出力

このドキュメントは、公開用サンプルの出力イメージで、実データや本番モデルの成績ではない。synthetic OHLCV を使った smoke test の例となっている。

## CLI

```bash
python -m lightgbm_market_ml.cli --n-rows 240 --output-dir reports/smoke
```

出力例:

```text
model=sklearn.HistGradientBoostingClassifier
test_f1=0.4444
report_json=reports/smoke/pipeline_report.json
report_md=reports/smoke/pipeline_report.md
```

`lightgbm` がインストールされている環境では、model type は `lightgbm.LGBMClassifier` になる。

## Markdownレポート

`reports/smoke/pipeline_report.md` の例:

```text
# Pipelineレポート

## Model

- type: `sklearn.HistGradientBoostingClassifier`
- best_iteration: ``

## Metrics

- rows: `37.0`
- accuracy: `0.5945945945945946`
- precision: `0.42857142857142855`
- recall: `0.46153846153846156`
- f1: `0.4444444444444444`
- positive_rate: `0.3783783783783784`
- avg_future_return_when_long: `0.0006786261122328575`
- auc: `0.5737179487179488`

## Feature Importance上位

- return_1: `0.0`
- range_pct: `0.0`
- oc_return: `0.0`
- volume_change: `0.0`
- hour: `0.0`
- day_of_week: `0.0`
- volatility_5: `0.0`
- momentum_5: `0.0`
- ma_gap_5: `0.0`
- bb_z_5: `0.0`
```

数値はsynthetic dataと環境により変わる。

## JSONレポート

`pipeline_report.json` には、以下の情報を含める。

- 実行config
- model type
- metrics
- feature importance top

出力先の `reports/` は `.gitignore` で除外。

## 注意点

このサンプル出力は、モデル性能を主張するためのものではない。