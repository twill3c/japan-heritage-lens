# TEST_SPEC.md — shiro-lens テスト仕様

## 方針

- すべてネットワーク非依存。SPARQL レスポンスは `tests/fixtures/*.json` を使用
- Red ステージでは本仕様のケース ID をテスト関数の docstring に記載する

## テストケース

### T-WKT: parse_wkt_point

| ID | 入力 | 期待値 |
|----|------|--------|
| T-WKT-01 | `"Point(139.75 35.68)"` | `(139.75, 35.68)` |
| T-WKT-02 | `""` / `None` | `(None, None)` |
| T-WKT-03 | `"POINT(139.75 35.68)"`(大文字) | `(139.75, 35.68)` |
| T-WKT-04 | `"Point(abc def)"` | `(None, None)` |

### T-ERA: assign_era

| ID | 入力 (time, precision) | 期待 era_key |
|----|------------------------|-------------|
| T-ERA-01 | 1603-01-01, 9 | 7(江戸)※境界年は新時代側 |
| T-ERA-02 | 1602-01-01, 9 | 6(安土桃山) |
| T-ERA-03 | 592-01-01, 9 | 1(飛鳥) |
| T-ERA-04 | 1601-01-01, 7(世紀精度) | 0(時代不詳) |
| T-ERA-05 | None | 0 |
| T-ERA-06 | 1868-01-01, 9 | 8(明治以降) |
| T-ERA-07 | 2100-01-01, 9 | 8 |

### T-DUP: dedupe_by_qid

| ID | 状況 | 期待 |
|----|------|------|
| T-DUP-01 | 同一 QID が designation 国宝/重文の 2 行 | 1 行・designation=国宝 |
| T-DUP-02 | 同一 QID で pref が null / 東京都 | 1 行・pref=東京都 |
| T-DUP-03 | 重複なし 3 QID | 3 行のまま |

### T-SCH: schemas(pandera)

| ID | 状況 | 期待 |
|----|------|------|
| T-SCH-01 | Fact に QID 重複 | SchemaError |
| T-SCH-02 | 緯度 91.0 | SchemaError |
| T-SCH-03 | era_key が dim_era に存在しない値 | SchemaError |
| T-SCH-04 | 正常データ | 通過 |

### T-E2E: pipeline

| ID | 状況 | 期待 |
|----|------|------|
| T-E2E-01 | フィクスチャ JSON を入力に transform 実行 | Gold 4 ファイル生成・pandera 通過 |
