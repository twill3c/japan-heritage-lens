# IMPLEMENTATION_GUIDE.md — shiro-lens 実装ガイド

## モジュール構成

```
src/shiro_lens/
├── __init__.py
├── fetch.py      # SPARQL 取得 → Bronze 保存(ネットワーク境界を隔離)
├── transform.py  # 純関数群: WKT分解 / 時代判定 / 重複集約(テストの主戦場)
├── schemas.py    # pandera スキーマ(Silver / Gold の契約)
└── pipeline.py   # CLI エントリポイント(fetch / transform / all)
```

## 実装順序(ループ単位の推奨分割)

| Loop | 対象 | Red で書くテスト |
|------|------|-----------------|
| L1 | `transform.parse_wkt_point` | 正常系 / 空文字 / 不正形式 |
| L2 | `transform.assign_era` | 境界年 592/710/1603/1868 / 世紀精度 / null |
| L3 | `transform.dedupe_by_qid` | 多値行爆発の集約 / 代表値選択規則 |
| L4 | `schemas.py` Gold 契約 | ユニーク制約違反 / 範囲外緯度経度で reject |
| L5 | `fetch.py` + Bronze 保存 | レスポンス JSON フィクスチャの保存規則 |
| L6 | `pipeline.py` 結線 | フィクスチャ入力で Gold 4 ファイルが揃う E2E |
| L7 | PBIP 構築 | pbip/README.md 参照(DAX 期待値の手動検証) |

## 設計上の要点

### parse_wkt_point

`"Point(139.75 35.68)"` → `(139.75, 35.68)`。順序は **lon, lat**(WKT 準拠)。
Power BI 側は lat/lon 列で受けるため、Gold 出力時に列名で明示する。
分解不能時は `(None, None)` を返し例外は投げない(F-03)。

### assign_era

- 入力: Wikidata の時刻文字列(例 `"1603-01-01T00:00:00Z"`)と precision(9=年, 7=世紀)
- precision < 9 は era_key=0(F-05)
- era_master.csv を読み、半開区間で判定。ハードコード禁止(AGENTS.md 不変条件)

### dedupe_by_qid

P131* / P1435 の多値で行が爆発する。集約規則:

- designation: 国宝 > 重文 > その他 の優先度で 1 値選択
- prefecture: 最初に解決された都道府県(複数県跨ぎは稀。notes に記録)
- その他列: 非 null 優先で first

### fetch

- `requests.get` に `headers={"User-Agent": "shiro-lens/0.1 (contact: ...)"}`, `timeout=60`
- `params={"query": ..., "format": "json"}`
- Bronze 保存: `data/bronze/{name}_{YYYYMMDD}.json`、同名存在時は `_2`, `_3` 連番

## Power Query 側(参考: PBIP 構築時)

Gold CSV を読むだけの構成とし、M 言語での加工は最小化する。
加工ロジックを Python 側に寄せることで、テスト可能性をパイプラインに集中させる。
