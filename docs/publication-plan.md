# 公開方針

このリポジトリは、実売買戦略を公開するためのものではなく、市場データを対象にした LightGBM 機械学習パイプラインの公開用サンプルとして構成したものである。

市場時系列データに対して、特徴量生成、ラベル作成、リークを避けた検証設計、LightGBM学習、特徴量選択、バックテストを意識した評価、レポート出力までを一連のパイプラインとして扱う。

## 資料として見せたいこと

このリポジトリでは以下が伝わることを重視している。

- 市場データをML用のきれいなデータセットへ変換できる
- 時系列データで、未来情報の混入を避けた検証設計ができる
- LightGBMの学習、early stopping、metrics、feature importanceを再利用可能なパイプラインとして整理できる
- テクニカル指標、lag feature、volatility、momentum、時間帯特徴量、target horizon labelを扱える
- Notebook中心の検証コードを、保守しやすいCLI / module構成へ整理できる
- privateな戦略ロジック、APIキー、実売買コード、非公開データを安全に分離できる

※このリポジトリは「利益が出るシグナル」を公開するものではなく、市場データMLの検証を再現可能に進めるための、エンジニアリングサンプルとして位置づけている。

## GitHub公開用の構成

```text
lightgbm-market-ml-pipeline/
  README.md
  pyproject.toml
  .gitignore
  src/lightgbm_market_ml/
    __init__.py
    cli.py
    config.py
    data.py
    features.py
    labels.py
    split.py
    train.py
    evaluate.py
    report.py
  examples/
    pipeline.example.yaml
    sample_ohlcv.csv
  docs/
    publication-plan.md
    feature-schema.md
    validation-design.md
    sample-output.md
  tests/
    test_features.py
    test_labels.py
    test_split.py
    test_train.py
```

## GitHub公開用に切り出す対象

| 公開ファイル | 目的 |
| --- | --- |
| `src/lightgbm_market_ml/data.py` | 小さなサンプルOHLCV CSVの読み込み、またはoffline demo用synthetic OHLCVの生成 |
| `src/lightgbm_market_ml/features.py` | returns、rolling volatility、momentum、moving-average gap、Bollinger風gap、range feature、lag feature、calendar featureの生成 |
| `src/lightgbm_market_ml/labels.py` | 明示的なhorizonを持つfuture return / future direction labelの作成 |
| `src/lightgbm_market_ml/split.py` | chronological train / validation / test split と、必要に応じたwalk-forward splitの土台 |
| `src/lightgbm_market_ml/train.py` | early stoppingとmetricsを持つLightGBM classifier / regressorの学習 |
| `src/lightgbm_market_ml/evaluate.py` | accuracy、precision、recall、F1、AUC、threshold別hit rate、簡易return集計 |
| `src/lightgbm_market_ml/report.py` | metrics、feature importance、split期間、configを含むJSON / Markdown summaryの出力 |
| `src/lightgbm_market_ml/cli.py` | sample dataからreportまでを1コマンドで実行するoffline pipeline |
| `examples/pipeline.example.yaml` | symbol、horizon、split ratio、LightGBM params、output dirなどの公開用パラメータ |
| `examples/sample_ohlcv.csv` | 小さなdummy dataset。実データは含めない |
| `docs/feature-schema.md` | 生成列とlabel horizonの説明 |
| `docs/validation-design.md` | 時系列split、リーク対策、random KFoldをデフォルトにしない理由の説明 |
| `docs/sample-output.md` | dummy report outputとsample metricsの例 |

## GitHub公開版として残すもの

- LightGBMの学習フロー
- OHLCV / 市場データ由来の特徴量生成パターン
- lag feature と rolling window feature
- next 1 / 3 / 5 bars など、明示的なlabel horizon
- chronological split と walk-forward evaluation の考え方
- feature importanceの出力
- JSON / Markdown report生成
- CLIで再現できるoffline demo
- feature alignment、label shifting、split boundaryの単体テスト
- 小さなdummy data または synthetic data generator

## 削除・除外するもの

以下は公開リポジトリへコピーしない。

- `.env`、`.cfg`、API credential、broker credential、access token、private key、account ID、wallet address、exchange account setting
- 生の市場データ、生成済みデータセット
  - `data/`
  - `out/`
  - `output/`
  - `logs/`
  - `reports/`
  - `*.csv`
  - `*.csv.gz`
  - `*.parquet`
  - `*.zip`
- model artifact
  - `models/`
  - `*.pkl`
  - `*.pickle`
  - `*.joblib`
  - `*.pb`
  - LightGBM model text dump
- privateなresearch outputを含む古いnotebookやexperiment folder
- OANDA / SAXO / Bybit / Binance / Hyperliquid のlive API download / order code
- production strategy threshold、entry / exit rule、symbol watchlist、optimized parameter
- 実backtest result CSV、PnL curve、private performance screenshot、trade history
- binary options scraping code や private service automation
- `node_modules/`、cache、virtual environment、generated build artifact

## GitHub公開版と実運用版との差

GitHub公開版で扱うもの:

- offline sample pipeline
- synthetic または小さなdummy OHLCV data
- genericなLightGBM training
- 公開して問題ないtechnical feature
- time-series validation example
- feature importance と metrics report
- label shift と split boundary を確認するtest

GitHub公開版で扱わないもの:

- live trading signal generation
- broker / exchange authentication
- private historical dataset
- production model file
- production alpha logic
- PnL最適化済みthresholdやhidden strategy parameter
- credentialやprivate data pathを含む可能性のある古いnotebook