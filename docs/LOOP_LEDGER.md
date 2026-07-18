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
```
