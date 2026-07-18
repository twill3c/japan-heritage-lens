# AGENTS.md — shiro-lens

> **本ファイルはツール非依存の Single Source of Truth である。**
> Claude Code / Codex / Cursor 等いずれのエージェントも、作業開始前に必ず本ファイルを読むこと。
> CLAUDE.md は本ファイルへのポインタに過ぎない。

## 1. プロジェクト概要

**shiro-lens** は、Wikidata SPARQL エンドポイントから日本の城・国宝・重要文化財データを取得し、
Medallion Architecture(Bronze→Silver→Gold)で加工したうえで、
Power BI(PBIP 形式)のスタースキーマに供給するデータパイプラインである。

- **データソース**: https://query.wikidata.org/sparql
- **成果物**: Gold 層 CSV(Fact 1 + Dim 3)+ PBIP プロジェクト
- **参照ドキュメント**: SPEC.md(何を作るか)/ IMPLEMENTATION_GUIDE.md(どう作るか)/ TEST_SPEC.md(どう検証するか)

## 2. ループ・プロトコル(7 ステージ)

すべての作業単位は以下のループで実行する。ステージの省略・順序変更は禁止。

| # | ステージ | 内容 | 完了条件 |
|---|---------|------|---------|
| 1 | **Read** | AGENTS.md / SPEC.md / 対象コード / LOOP_LEDGER.md を読む | 現状と目標のギャップを言語化できる |
| 2 | **Plan** | 変更範囲・影響ファイル・テスト方針を宣言する | ユーザーまたはレビュアーが承認可能な粒度 |
| 3 | **Red** | 失敗するテストを先に書く(`pytest` が FAIL) | TEST_SPEC.md の該当ケースがテストコード化されている |
| 4 | **Green** | 最小実装でテストを通す(`pytest` が PASS) | Red で書いたテストがすべて緑 |
| 5 | **Refactor** | 重複除去・命名改善・型注釈整備 | テスト緑を維持したまま完了 |
| 6 | **Record** | docs/LOOP_LEDGER.md にループ実行記録を追記 | ledger エントリの必須項目がすべて埋まっている |
| 7 | **Ship** | git commit(Conventional Commits)+ 必要なら PR | CI(ci.yml)が緑 |

### Record の必須項目(LOOP_LEDGER.md 参照)

`loop_id / date / stage_reached / files_changed / tests_added / tests_passed / notes`

## 3. アーキテクチャ規約

### Medallion 層の責務

| 層 | パス | 形式 | 責務 |
|----|------|------|------|
| Bronze | `data/bronze/` | JSON | SPARQL レスポンス原本。**一切加工しない** |
| Silver | `data/silver/` | Parquet | 型付け・WKT分解・多値集約・精度フラグ付与 |
| Gold | `data/gold/` | CSV | スタースキーマ(Fact/Dim)。Power BI が読む唯一の層 |

### スタースキーマ(Gold 層)

- `fact_cultural_property.csv` — qid, name, latitude, longitude, inception_year, pref_name, designation_key, era_key, image_url
- `dim_prefecture.csv` — pref_name, region(都道府県は `pref_name` を自然キーとして結合する。サロゲートキーは持たない)
- `dim_designation.csv` — designation_key, 指定区分名, 表示順
- `dim_era.csv` — era_key, 時代名, 開始年, 終了年, 表示順(`data/reference/era_master.csv` から生成)

### 不変条件(すべてのループで維持)

1. Bronze は追記のみ。取得日時をファイル名に含める(`castles_20260718.json`)
2. 時代判定は **半開区間** `start_year <= year < end_year` で行う
3. 建造年が世紀精度・不明の場合は `era_key = 0`(時代不詳)に逃がす
4. QID 単位の一意性を Gold の Fact で保証する(多値による行爆発は Silver で解消)
5. すべての DataFrame 受け渡し境界に pandera スキーマ検証を置く

## 4. ハーネス(エージェント実行環境の制約)

- **言語/ランタイム**: Python 3.11+, 依存は `pyproject.toml` で管理(`pip install -e ".[dev]"`)
- **テスト**: `pytest -x -q` を Green 判定の唯一のコマンドとする
- **ネットワーク**: SPARQL 実取得はループ内では行わない。テストはフィクスチャ(`tests/fixtures/`)で完結させる。実取得は `python -m shiro_lens.pipeline fetch` を人間が明示実行する
- **Power BI 側**: PBIP(TMDL)の編集は `pbip/README.md` の手順に従う。セマンティックモデルの変更もループ対象(Red = DAX 期待値のテストデータ検証)
- **禁止事項**: Bronze の書き換え / テストなしの transform 変更 / era_master.csv のハードコード複製

## 5. コミット規約

Conventional Commits(`feat:` `fix:` `test:` `refactor:` `docs:` `chore:`)。
1 ループ = 1 コミットを原則とし、コミットメッセージ末尾に `loop_id` を記す。

## 6. エスカレーション基準

以下の場合はループを中断しユーザーに確認を求める:

- SPARQL クエリの QID が想定と異なる結果を返す(件数ゼロ・桁違い)
- Wikidata 側のスキーマ変更が疑われる
- SPEC.md と TEST_SPEC.md に矛盾を発見した
- Gold 層のスキーマ変更が必要になった(Power BI 側への破壊的変更)
