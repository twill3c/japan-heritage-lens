# shiro-lens

Wikidata SPARQL から日本の城・国宝・重要文化財を取得し、
Medallion Architecture(Bronze→Silver→Gold)経由で Power BI(PBIP)の
スタースキーマに供給するデータパイプライン。

**開発方法論**: AGENTS.md 中心のループ・ネイティブ開発(7 ステージ: Read→Plan→Red→Green→Refactor→Record→Ship)

## セットアップ

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -x -q          # まず全テストが緑であることを確認
```

## 実行

```bash
# 1. SPARQL 実取得(人間が明示実行。事前に query.wikidata.org で件数を素振りすること)
python -m shiro_lens.pipeline fetch

# 2. Bronze → Silver → Gold(pandera 検証込み)
python -m shiro_lens.pipeline transform

# Power BI: data/gold/*.csv を Web/フォルダーコネクタで Import
```

## ドキュメントマップ

| ファイル | 役割 |
|---------|------|
| AGENTS.md | Single Source of Truth(ループ規約・不変条件・ハーネス) |
| SPEC.md | 機能要件・データ定義 |
| IMPLEMENTATION_GUIDE.md | モジュール設計・ループ分割 |
| TEST_SPEC.md | テストケース定義(ID 付き) |
| docs/LOOP_LEDGER.md | ループ実行台帳 |
| pbip/README.md | Power BI(PBIP)構築手順 |
