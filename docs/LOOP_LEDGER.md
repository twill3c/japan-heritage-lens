# LOOP_LEDGER — shiro-lens ループ実行台帳

各ループの Record ステージで本ファイル末尾に追記する。1 ループ = 1 エントリ。

## エントリ形式(JSONL 互換)

```json
{"loop_id": "L1", "date": "YYYY-MM-DD", "stage_reached": "Ship", "files_changed": [], "tests_added": [], "tests_passed": true, "notes": ""}
```

## 台帳

```jsonl
{"loop_id": "L0", "date": "2026-07-18", "stage_reached": "Ship", "files_changed": ["(scaffold一式)"], "tests_added": ["T-WKT-01..04", "T-ERA-01..07", "T-DUP-01..03", "T-SCH-01..04", "T-E2E-01", "F-02"], "tests_passed": true, "notes": "初期スキャフォールド生成。L1-L4相当のRed/Greenを含む。QID実在確認(エスカレーション基準)は未実施のため、fetch実行前にWikidata Query Serviceで素振りすること。"}
{"loop_id": "L1", "date": "2026-07-18", "stage_reached": "Ship", "files_changed": ["src/shiro_lens/transform.py", "src/shiro_lens/schemas.py", "tests/test_transform.py", "tests/test_schemas.py"], "tests_added": ["F-03(警告ログ2件)"], "tests_passed": true, "notes": "F-03残件のWKT分解不能時の警告ログをTDDで実装。Refactor: ruff未使用import除去 / pandera.pandas import移行(FutureWarning解消) / VALID_ERA_KEYSをera_master.csv由来に変更(不変条件3)。AGENTS.mdのスタースキーマ定義(pref_key/designation名義)と実装(pref_name結合)の不一致を検出、エスカレーション基準に該当するためユーザー確認待ち。"}
{"loop_id": "L2", "date": "2026-07-18", "stage_reached": "Ship", "files_changed": ["AGENTS.md"], "tests_added": [], "tests_passed": true, "notes": "L1で検出したスキーマ不一致をユーザー判断(選択肢1)により解消。AGENTS.md §3のfact/dim_prefecture列定義を実装準拠(pref_name自然キー結合・サロゲートキーなし)に修正。docs変更のみのためRed/Greenは対象外、既存23テスト緑・ruffクリーンを維持。"}
{"loop_id": "L3", "date": "2026-07-18", "stage_reached": "Ship", "files_changed": ["SPEC.md", "queries/castles.rq", "queries/designated_properties.rq", "src/shiro_lens/transform.py", "tests/test_transform.py"], "tests_added": ["T-WKT-05(NaN入力)"], "tests_passed": true, "notes": "QID素振りでエスカレーション基準に該当(Q1244922=フィルダム/Q1362223=人物/Q13402772=不明、件数16・ゼロ)。ユーザー承認のうえ城=Q92026・城跡=Q66361052(スコープ拡張)・国宝=Q1139795・重文=Q1188622に修正(検証件数: 2029/121/817/1352、jaラベル一致確認済み)。ユーザー明示指示によりfetch実行、transform初回実行でcoord NaN(float)によるTypeErrorを検出しTDDで修正。Gold生成成功: fact 3599行(QIDユニーク)、国宝817/重文683/その他2099、dim_prefecture 47県。pref_name欠損1347行・era_key=0が2681行はWikidata側データ品質由来(P131*未解決・建造年欠損)。"}
{"loop_id": "L7", "date": "2026-07-20", "stage_reached": "Red", "files_changed": ["pbip/(初回コミット)", ".gitignore"], "tests_added": [], "tests_passed": null, "notes": "PBIP初回保存(Import・リレーションシップ3本をDesktopで構築済み)をコミット。TMDL直接編集で追加: メジャー3本(件数/国宝件数/国宝比率)、latitude/longitude=集計なし+緯度経度カテゴリ、image_url=ImageUrlカテゴリ、era_name/designation_name=sort_order並べ替え、QuoteStyle.None→Csv(将来のカンマ入り名称対策)。Red期待値(Desktop目視でGreen化すること): カード[件数]=3,599 / [国宝件数]=817 / [国宝比率]=22.7% / 時代スライサーが飛鳥→昭和以降→時代不詳の順 / 指定区分が国宝→重要文化財→指定なしの順。"}
```
