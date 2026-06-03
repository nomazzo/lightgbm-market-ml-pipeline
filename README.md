# LightGBM Market ML Pipeline Sample

## 概要

このリポジトリは、市場データを対象にした LightGBM 機械学習パイプラインの公開用サンプルです。

実運用で使っていた市場分析・戦略検証コードをそのまま公開するのではなく、特徴量生成、ラベル作成、時系列split、学習、評価、レポート出力の流れを、小さく確認できる形に再構成しています。

公開版では、実データ、実売買シグナル、本番モデル、privateな閾値やパラメータは含めていません。synthetic OHLCV または小さなサンプルCSVを使って、MLパイプラインの設計意図を確認できるようにしています。

案件向けには、市場データ収集後の前処理、特徴量生成、検証用データセット作成、LightGBM による学習・評価、レポート化までを一貫して扱えることを示すためのリポジトリです。

## 主な内容

- OHLCV データの読み込み
- synthetic OHLCV データ生成
- returns / volatility / momentum / moving average gap などの特徴量生成
- lag feature の生成
- future return / direction label の作成
- chronological split と gap による時系列検証
- LightGBM classifier による学習
- LightGBM 未インストール環境向けの offline demo fallback
- accuracy / precision / recall / F1 / AUC の評価
- feature importance 出力
- JSON / Markdown レポート生成
- Unit tests

## 技術スタック

- Python
- pandas
- numpy
- scikit-learn
- LightGBM
- PyYAML
- unittest

## Skills

- 市場データのML用データセット化
- リークを避けたラベル作成
- rolling window / lag feature の設計
- 時系列データ向けの chronological split
- LightGBM の学習・評価パイプライン構築
- feature importance を使った特徴量確認
- feature selection と wide feature set の整理
- walk-forward 検証を前提にしたパイプライン設計
- market regime や期間別の性能確認を見据えた評価設計
- Notebook中心の検証コードをCLI / module構成へ整理
- 実データや本番戦略を含めない公開用リポジトリ設計

## 実運用版で扱っていた領域

公開版では synthetic OHLCV と小さな特徴量セットに絞っていますが、実際の検証コードではより広い市場データMLの工程を扱っていました。

- OANDA / Bybit / Binance などの市場データを使った分析用データセット作成
- OHLCV、テクニカル指標、lag、volatility、momentum、時間帯特徴量の生成
- Binance Depth / 板情報など、より細かい市場データをもとにした特徴量設計
- 複数instrument、複数時間軸、複数horizonを前提にした学習データ作成
- LightGBM による分類 / 回帰モデルの学習、early stopping、custom metric 評価
- feature importance、相関、欠損率、重要度安定性を見た feature selection
- walk-forward validation、期間別holdout、market regime別の評価
- signal threshold 別の集計、手数料やspreadを意識した検証用レポート
- Notebookで試した検証を、再実行しやすいCLI / module構成へ整理する作業

このリポジトリには上記の本番データ、privateな特徴量、最適化済みパラメータ、実売買シグナルは含めていません。代わりに、`features.py`、`labels.py`、`split.py`、`train.py`、`evaluate.py` という形で、案件でも重要になる境界と検証の考え方を読み取れるようにしています。

## 対応しやすい案件

- 取引所APIやCSVから取得した市場データの前処理
- OHLCV / 板情報 / 約定データを使った特徴量設計
- LightGBM を使った分類・回帰モデルの検証
- リークを避けた時系列split / walk-forward検証の設計
- 既存Notebookの整理、CLI化、再現可能なパイプライン化
- feature importance や検証結果のレポート作成
- 研究コードを公開・共有しやすい形へ切り出す作業

## Architecture

```text
lightgbm-market-ml-pipeline/
├── pyproject.toml
├── README.md
├── src/
│   └── lightgbm_market_ml/
│       ├── cli.py
│       ├── config.py
│       ├── data.py
│       ├── features.py
│       ├── labels.py
│       ├── split.py
│       ├── train.py
│       ├── evaluate.py
│       └── report.py
├── examples/
│   ├── pipeline.example.yaml
│   └── sample_ohlcv.csv
├── docs/
│   ├── publication-plan.md
│   ├── feature-schema.md
│   ├── validation-design.md
│   ├── sample-output.md
│   └── release-checklist.md
└── tests/
```

責務の分け方:

- `data.py`: OHLCV CSV の読み込みと synthetic data 生成
- `features.py`: rolling feature、lag feature、calendar feature の生成
- `labels.py`: future return と direction label の作成
- `split.py`: 時系列順の train / validation / test 分割
- `train.py`: LightGBM 学習と feature importance 取得
- `evaluate.py`: 分類指標と簡易return指標の計算
- `report.py`: JSON / Markdown レポート出力
- `cli.py`: offline demo のエントリポイント

補足ドキュメント:

- [docs/publication-plan.md](docs/publication-plan.md): 公開前の切り出し方針
- [docs/feature-schema.md](docs/feature-schema.md): 入力データ、特徴量、ラベルの説明
- [docs/validation-design.md](docs/validation-design.md): 時系列splitとリーク対策
- [docs/sample-output.md](docs/sample-output.md): CLIとレポート出力例
- [docs/release-checklist.md](docs/release-checklist.md): 公開前チェックリスト

## Setup

```bash
git clone <repository-url>
cd lightgbm-market-ml-pipeline
python -m pip install -e .
```

offline demo:

```bash
market-ml-pipeline --config examples/pipeline.example.yaml
```

モジュールとして実行する場合:

```bash
python -m lightgbm_market_ml.cli --n-rows 600 --output-dir reports/demo
```

このリポジトリは LightGBM を使う前提ですが、直接ソースから動作確認する場合に LightGBM が未インストールであれば、offline demo 用に scikit-learn の fallback model を使います。実案件・実検証では `pip install -e .` で LightGBM を含めて実行する想定です。

## Test

```bash
python -m unittest discover -s tests
```

出力例は [docs/sample-output.md](docs/sample-output.md) にまとめています。

公開前の確認項目は [docs/release-checklist.md](docs/release-checklist.md) にまとめています。

## 公開用サンプルとして除外しているもの

このリポジトリには、以下を含めていません。

- 取引所 / broker の API キー
- 秘密鍵
- `.env` の実値
- OANDA / SAXO / Bybit / Binance / Hyperliquid の本番設定
- 実売買の注文処理
- 本番の取引戦略
- private な特徴量セット名
- private な閾値やパラメータ
- 非公開の市場データ
- 生成済み CSV / Parquet / gzip データ
- 学習済みモデル
- 実運用ログ
- 収益情報
- 取引履歴

## 関連リポジトリ

- [mobile-app-portfolio](https://github.com/nomazzo/mobile-app-portfolio): 全体のアプリポートフォリオ説明
- [market-data-recorder-aws](https://github.com/nomazzo/market-data-recorder-aws): public WebSocket 市場データレコーダー
- [trading-bot-framework-sample](https://github.com/nomazzo/trading-bot-framework-sample): 取引Botのアーキテクチャと mock 実行環境
- [hyperliquid-mm-simulator](https://github.com/nomazzo/hyperliquid-mm-simulator): Hyperliquid を題材にしたマーケットメイクシミュレーター
- [defi-lp-bot-simulator](https://github.com/nomazzo/defi-lp-bot-simulator): DeFi LP ポジション管理のシミュレーター

## Public Demo Notes

このプロジェクトは公開用ポートフォリオです。市場データを機械学習用データセットへ変換し、リークを避けて検証するための設計を確認しやすい形にしています。

本番の売買シグナル、実データ、学習済みモデル、private parameter には接続していません。生成される `reports/` や `artifacts/` 配下のファイルは `.gitignore` で除外しています。
