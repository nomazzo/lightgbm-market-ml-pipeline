# Feature Schema

このドキュメントは、公開用サンプルで生成する特徴量とラベルの概要です。

このリポジトリでは、実運用版で使っていたprivateな特徴量セットや最適化済みパラメータは含めていません。代わりに、OHLCVから作れる基本的な特徴量を使い、市場データMLパイプラインの流れを確認できるようにしています。

## Input Schema

`examples/sample_ohlcv.csv` または任意のCSVは、以下の列を持つ想定です。

```text
datetime, open, high, low, close, volume
```

| Column | Description |
| --- | --- |
| `datetime` | UTCの時刻。CSV読み込み時にtimezone-aware datetimeへ変換します。 |
| `open` | 足の始値 |
| `high` | 足の高値 |
| `low` | 足の安値 |
| `close` | 足の終値 |
| `volume` | 出来高 |

## Generated Features

`src/lightgbm_market_ml/features.py` で、以下のような特徴量を生成します。

| Feature | Description |
| --- | --- |
| `return_1` | 1本前からの対数リターン |
| `range_pct` | `high - low` を `close` で割った足内レンジ |
| `oc_return` | `open` から `close` までの対数リターン |
| `volume_change` | 1本前からの出来高変化 |
| `hour` | UTC時刻のhour |
| `day_of_week` | 曜日 |
| `volatility_N` | `return_1` のrolling標準偏差 |
| `momentum_N` | `N` 本前からの価格変化率 |
| `ma_gap_N` | rolling moving average からの乖離 |
| `bb_z_N` | rolling mean / std を使った簡易z-score |
| `volume_z_N` | 出来高のrolling z-score |
| `*_lag_K` | 特徴量を `K` 本遅らせたlag feature |

デフォルトでは、以下のwindowとlagを使います。

```text
windows: 5, 10, 20
lags: 1, 2, 3, 5
```

## Label Columns

`src/lightgbm_market_ml/labels.py` で、将来リターンと方向ラベルを作成します。

| Column | Description |
| --- | --- |
| `future_return` | `horizon` 本先の `close` を使った将来リターン |
| `y` | `future_return > threshold` なら `1`、それ以外は `0` |

デフォルト設定:

```text
horizon: 3
threshold: 0.0
```

## Leakage Note

特徴量は現在または過去のOHLCVから作成し、ラベルだけが未来の価格を参照します。

`future_return` と `y` は `feature_columns()` で特徴量から除外しています。最後の `horizon` 行は未来価格がないため `NaN` になり、学習前に除外されます。

## 実運用版との差分

実運用版では、より多くのテクニカル指標、銘柄横断特徴量、時間帯別特徴量、Depth / 板情報由来の特徴量、feature selection、walk-forward検証などを扱っていました。

この公開版では、レビューしやすさと安全性を優先して、OHLCVベースの小さな特徴量セットに絞っています。
