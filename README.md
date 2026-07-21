# japan-heritage-lens

Wikidata SPARQL から日本の城・城跡・国宝・重要文化財(建造物)を取得し、
Medallion Architecture(Bronze→Silver→Gold)経由で Power BI(PBIP)の
スタースキーマに供給し、「地図 × 時代 × 指定区分」の三軸分析を可能にするプロジェクト。

(コードネーム: **shiro-lens** — パッケージ名・PBIP 名は歴史的経緯によりこの名を用いる)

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

# Power BI: pbip/shiro-lens.pbip を Power BI Desktop で開く(data/gold/*.csv を Import)
# 初回はパラメーター DataGoldPath(ホーム > データの変換 > パラメーターの編集)を
# 自環境の data/gold の絶対パスに変更してから「最新の情報に更新」する
```

## Power BI 設計書の再生成

PBIP(セマンティックモデル/レポート)を変更したら設計書を再生成する:

```powershell
$env:PYTHONPATH = "tools\pbip_doc\src"
python -m pbip_doc pbip -o docs/DESIGN_PBIP.md
```

`tools/pbip_doc/` は PBIP(TMDL + PBIR)から Markdown 設計書を生成する汎用ツール(本体非依存)。

## ドキュメントマップ

| ファイル | 役割 |
|---------|------|
| AGENTS.md | Single Source of Truth(ループ規約・不変条件・ハーネス) |
| SPEC.md | 機能要件・データ定義 |
| IMPLEMENTATION_GUIDE.md | モジュール設計・ループ分割 |
| TEST_SPEC.md | テストケース定義(ID 付き) |
| docs/LOOP_LEDGER.md | ループ実行台帳 |
| docs/DESIGN_PBIP.md | Power BI 層の設計書(一部自動生成) |
| pbip/README.md | Power BI(PBIP)構築手順 |
| tools/pbip_doc/README.md | 設計書生成ツールの使い方 |

## ライセンスとデータについて

- コード・ドキュメント: [MIT License](LICENSE)
- 取得データは [Wikidata](https://www.wikidata.org/)(CC0)由来。リポジトリにデータ実体は含まない(`data/bronze|silver|gold` は .gitignore 済み)
- 画像は Wikimedia Commons の **URL 参照のみ** で、画像ファイル自体は含まない。各画像のライセンスは Commons の該当ページに従う
