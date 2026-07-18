# PBIP 構築ガイド(ループ L7)

Gold 層 CSV(data/gold/)を唯一のソースとして PBIP プロジェクトを構築する。

## 手順

1. Power BI Desktop で新規作成 → 「Power BI プロジェクトとして保存」(PBIP 有効化は設定 > プレビュー機能)
2. フォルダーコネクタで `data/gold/` を指定し 4 CSV を Import(**DirectQuery 不可のソースなので Import 一択**)
3. リレーションシップ:
   - fact[era_key] → dim_era[era_key](多対1・単方向)
   - fact[designation_key] → dim_designation[designation_key]
   - fact[pref_name] → dim_prefecture[pref_name]
4. 列プロパティ:
   - latitude/longitude → データカテゴリ「緯度」「経度」・集計「集計しない」
   - image_url → データカテゴリ「画像 URL」
   - dim_era[era_name] → 「列で並べ替え」= sort_order(dim_designation も同様)

## 基本メジャー(TMDL に追記)

```
measure 件数 = COUNTROWS(fact_cultural_property)
measure 国宝件数 = CALCULATE([件数], dim_designation[designation_name] = "国宝")
measure 国宝比率 = DIVIDE([国宝件数], [件数])
```

※ Red: 期待値はフィクスチャ 3 件(国宝 2・重文 0・その他 1)で手動検証してから実データに進む。

## ページ構成案

1. **マップ**: バブル=指定区分で色分け + 時代スライサー + 都道府県別棒グラフ
2. **分解ツリー**: 件数 → 指定区分 → 地方 → 都道府県 → 時代
3. **詳細テーブル**: 画像 URL 列(天守写真)付き一覧

## ループ対象としての扱い

TMDL ファイル(definition/ 配下)の変更もループに乗せる。
Red = 「このスライサー操作でこの値になるはず」という期待値を LOOP_LEDGER の notes に先に書く。
Green = Power BI Desktop 上で目視検証。セマンティックモデルの自動テストは今スコープでは持たない。
