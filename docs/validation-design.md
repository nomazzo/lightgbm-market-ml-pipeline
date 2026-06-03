# Validation Design

このドキュメントは、市場データをLightGBMで検証する際のsplit方針と、リークを避けるための考え方をまとめたものです。

## 基本方針

市場データは時系列データなので、公開用サンプルではrandom splitをデフォルトにしていません。

代わりに、`src/lightgbm_market_ml/split.py` の `chronological_split()` で、以下の順番に分割します。

```text
train -> gap -> validation -> gap -> test
```

デフォルト設定:

```text
train_ratio: 0.6
val_ratio: 0.2
gap: 3
```

## なぜgapを置くか

ラベルは `horizon` 本先の価格を参照します。

trainとvalidation、validationとtestが完全に隣接していると、rolling featureやfuture labelの作り方によっては、境界付近で検証が甘く見えることがあります。

公開版では、シンプルな安全策としてsplit間に `gap` を置いています。

## Pipeline Order

CLIでは以下の順番で処理します。

1. OHLCVを読み込む、またはsynthetic dataを生成
2. 過去・現在のデータから特徴量を生成
3. `horizon` 本先の将来リターンからラベルを作成
4. `NaN` を除外
5. 時系列順に train / validation / test へ分割
6. trainで学習し、validationでearly stopping
7. testで最終評価
8. JSON / Markdown report を出力

## Metrics

公開版では、分類指標を中心に出力します。

| Metric | Description |
| --- | --- |
| `accuracy` | 正解率 |
| `precision` | positive予測の精度 |
| `recall` | positiveラベルの捕捉率 |
| `f1` | precision / recall のバランス |
| `auc` | probability ranking の確認 |
| `positive_rate` | long方向と判定した比率 |
| `avg_future_return_when_long` | long判定時の平均将来リターン |

`avg_future_return_when_long` は実運用成績ではありません。サンプルデータに対する簡易チェックです。

## 実運用版での拡張

実運用版では、以下のような検証設計を扱っていました。

- walk-forward validation
- 銘柄別 / 期間別のholdout
- 手数料やspreadを考慮した評価
- signal threshold別の集計
- feature importance のfold間安定性確認
- market regime 別の性能確認
- 学習期間と検証期間をずらした再学習テスト

この公開版では、まず「リークを避けた時系列split」を読みやすく示すことを優先しています。
