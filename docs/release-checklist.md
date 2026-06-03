# Release Checklist

公開前に確認する項目です。

## Repository Scope

- [ ] このリポジトリはLightGBM市場データMLパイプラインの公開サンプルであり、実売買戦略リポジトリではない
- [ ] READMEで、実データ・本番モデル・private parameterを含めないことを明記している
- [ ] `docs/publication-plan.md` に公開範囲と除外範囲を残している
- [ ] `docs/feature-schema.md` で特徴量とラベルの意味を説明している
- [ ] `docs/validation-design.md` で時系列splitとリーク対策を説明している
- [ ] `docs/sample-output.md` の数値が本番成績に見えないようにしている

## Secrets

- [ ] `.env` をコミットしていない
- [ ] `.cfg` をコミットしていない
- [ ] APIキー、secret key、private key、tokenを含めていない
- [ ] OANDA / SAXO / Bybit / Binance / Hyperliquid の本番設定を含めていない
- [ ] account ID、wallet address、broker credentialを含めていない

## Data

- [ ] 実市場データのCSV / Parquetを含めていない
- [ ] `data/`、`out/`、`output/`、`reports/`、`logs/` がignoreされている
- [ ] `examples/sample_ohlcv.csv` は小さなdummyデータのみである
- [ ] 実運用ログや取引履歴を含めていない

## Models

- [ ] `.pkl`、`.pickle`、`.joblib`、`.pb` を含めていない
- [ ] 学習済みLightGBMモデルを含めていない
- [ ] privateなfeature listやimportance artifactを含めていない
- [ ] PnL最適化済みthresholdやstrategy parameterを含めていない

## Code

- [ ] live order / broker execution code を含めていない
- [ ] Web scrapingやprivate service automationを含めていない
- [ ] Notebookの丸ごとコピーではなく、公開用moduleに再構成している
- [ ] TA-Libなど導入が重い依存をデフォルト必須にしていない
- [ ] LightGBM未インストール環境でもdemo fallbackの説明がある

## Verification

- [ ] `python -m compileall -q src tests`
- [ ] `python -m unittest discover -s tests`
- [ ] `python -m lightgbm_market_ml.cli --n-rows 240 --output-dir reports/smoke`
- [ ] `git status --short` で `reports/` や `__pycache__/` が出ていない
- [ ] secret-like string scanで想定外のヒットがない
