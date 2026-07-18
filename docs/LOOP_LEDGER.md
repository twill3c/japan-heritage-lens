# LOOP_LEDGER — shiro-lens ループ実行台帳

各ループの Record ステージで本ファイル末尾に追記する。1 ループ = 1 エントリ。

## エントリ形式(JSONL 互換)

```json
{"loop_id": "L1", "date": "YYYY-MM-DD", "stage_reached": "Ship", "files_changed": [], "tests_added": [], "tests_passed": true, "notes": ""}
```

## 台帳

```jsonl
{"loop_id": "L0", "date": "2026-07-18", "stage_reached": "Ship", "files_changed": ["(scaffold一式)"], "tests_added": ["T-WKT-01..04", "T-ERA-01..07", "T-DUP-01..03", "T-SCH-01..04", "T-E2E-01", "F-02"], "tests_passed": true, "notes": "初期スキャフォールド生成。L1-L4相当のRed/Greenを含む。QID実在確認(エスカレーション基準)は未実施のため、fetch実行前にWikidata Query Serviceで素振りすること。"}
```
