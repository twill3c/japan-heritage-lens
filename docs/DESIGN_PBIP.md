# shiro-lens PBIP 設計書

## 1. 位置づけ

本書は shiro-lens の **Power BI 層(セマンティックモデル+レポート)** の設計記録である。

| 関心事 | 参照先 |
|---|---|
| スタースキーマの規約・Gold CSV の列定義(SSoT) | [AGENTS.md](../AGENTS.md) §3 |
| 何を作るか(仕様・データ定義) | [SPEC.md](../SPEC.md) |
| PBIP の構築手順・ループ運用 | [pbip/README.md](../pbip/README.md) |
| **PBIP に実際に何が設定されているか(本書)** | 下記の自動生成セクション |
| なぜそう設定したか(本書) | §「設計判断の記録」 |

マーカー区間(`pbip-doc:begin` 〜 `pbip-doc:end`)は `tools/pbip_doc/` により
pbip フォルダーから自動生成される。**区間内は手動編集禁止**。再生成手順は §「変更手順」を参照。

注意: PBIR/TMDL に記録されるのは既定値から変更した差分のみであり、
自動生成セクションは「明示設定の記録」であって見た目の完全仕様ではない。

<!-- pbip-doc:begin -->
<!-- この区間は pbip_doc により自動生成される。手動編集しないこと。手書きの記述はマーカー区間の外に書く。 -->

## セマンティックモデル: shiro-lens

### スタースキーマ図

```mermaid
erDiagram
    fact_cultural_property }o--|| dim_designation : "designation_key → designation_key"
    fact_cultural_property }o--|| dim_era : "era_key → era_key"
    fact_cultural_property }o--|| dim_prefecture : "pref_name → pref_name"
    dim_designation {
        int64 designation_key
        string designation_name
        int64 sort_order
    }
    dim_era {
        int64 era_key
        string era_name
        int64 start_year
        int64 end_year
        int64 sort_order
    }
    dim_prefecture {
        string pref_name
        string region
    }
    fact_cultural_property {
        string qid
        string name
        double latitude
        double longitude
        int64 inception_year
        string pref_name
        int64 era_key
        string image_url
        int64 designation_key
    }
```

### パラメーター / 共有式

| 名前 | 種別 | 型 | 値 / 式 |
|---|---|---|---|
| DataGoldPath | パラメーター | Text | `C:\_ClaudeCode\shiro-lens\data\gold` |

### テーブル定義

#### dim_designation

| 列名 | 型 | 書式 | 集計 | データカテゴリ | 並べ替え列 | 非表示 |
|---|---|---|---|---|---|---|
| designation_key | int64 | 0 | none |  |  |  |
| designation_name | string |  | none |  | sort_order |  |
| sort_order | int64 | 0 | none |  |  |  |

パーティション `dim_designation`(mode: import / 種別: m):

```
let
  ソース = Csv.Document(File.Contents(DataGoldPath & "\dim_designation.csv"), [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
  昇格されたヘッダー数 = Table.PromoteHeaders(ソース, [PromoteAllScalars = true]),
  変更された列タイプ = Table.TransformColumnTypes(昇格されたヘッダー数, {{"designation_key", Int64.Type}, {"designation_name", type text}, {"sort_order", Int64.Type}}, "ja")
in
  変更された列タイプ
```

#### dim_era

| 列名 | 型 | 書式 | 集計 | データカテゴリ | 並べ替え列 | 非表示 |
|---|---|---|---|---|---|---|
| era_key | int64 | 0 | none |  |  |  |
| era_name | string |  | none |  | sort_order |  |
| start_year | int64 | 0 | none |  |  |  |
| end_year | int64 | 0 | none |  |  |  |
| sort_order | int64 | 0 | none |  |  |  |

パーティション `dim_era`(mode: import / 種別: m):

```
let
  ソース = Csv.Document(File.Contents(DataGoldPath & "\dim_era.csv"), [Delimiter = ",", Columns = 5, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
  昇格されたヘッダー数 = Table.PromoteHeaders(ソース, [PromoteAllScalars = true]),
  変更された列タイプ = Table.TransformColumnTypes(昇格されたヘッダー数, {{"era_key", Int64.Type}, {"era_name", type text}, {"start_year", Int64.Type}, {"end_year", Int64.Type}, {"sort_order", Int64.Type}}, "ja")
in
  変更された列タイプ
```

#### dim_prefecture

| 列名 | 型 | 書式 | 集計 | データカテゴリ | 並べ替え列 | 非表示 |
|---|---|---|---|---|---|---|
| pref_name | string |  | none |  |  |  |
| region | string |  | none |  |  |  |

パーティション `dim_prefecture`(mode: import / 種別: m):

```
let
  ソース = Csv.Document(File.Contents(DataGoldPath & "\dim_prefecture.csv"), [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    昇格されたヘッダー数 = Table.PromoteHeaders(ソース, [PromoteAllScalars = true]),
    変更された型 = Table.TransformColumnTypes(昇格されたヘッダー数,{{"pref_name", type text}, {"region", type text}})
in
  変更された型
```

#### fact_cultural_property

| 列名 | 型 | 書式 | 集計 | データカテゴリ | 並べ替え列 | 非表示 |
|---|---|---|---|---|---|---|
| qid | string |  | none |  |  |  |
| name | string |  | none |  |  |  |
| latitude | double |  | none | Latitude |  |  |
| longitude | double |  | none | Longitude |  |  |
| inception_year | int64 | 0 | none |  |  |  |
| pref_name | string |  | none |  |  |  |
| era_key | int64 | 0 | none |  |  |  |
| image_url | string |  | none | ImageUrl |  |  |
| designation_key | int64 | 0 | none |  |  |  |

パーティション `fact_cultural_property`(mode: import / 種別: m):

```
let
  ソース = Csv.Document(File.Contents(DataGoldPath & "\fact_cultural_property.csv"), [Delimiter = ",", Columns = 9, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
  昇格されたヘッダー数 = Table.PromoteHeaders(ソース, [PromoteAllScalars = true]),
  変更された列タイプ = Table.TransformColumnTypes(昇格されたヘッダー数, {{"qid", type text}, {"name", type text}, {"latitude", type number}, {"longitude", type number}, {"inception_year", Int64.Type}, {"pref_name", type text}, {"era_key", Int64.Type}, {"image_url", type text}, {"designation_key", Int64.Type}}, "ja")
in
  変更された列タイプ
```

### メジャー

**[件数]**(fact_cultural_property)(書式: `#,0`)

```dax
COUNTROWS(fact_cultural_property)
```

**[国宝件数]**(fact_cultural_property)(書式: `#,0`)

```dax
CALCULATE([件数], KEEPFILTERS(dim_designation[designation_name] = "国宝"))
```

**[国宝比率]**(fact_cultural_property)(書式: `0.0%`)

```dax
DIVIDE([国宝件数], [件数])
```

### リレーションシップ

| From | To | カーディナリティ | フィルター方向 | 状態 |
|---|---|---|---|---|
| fact_cultural_property.designation_key | dim_designation.designation_key | 多対一 | 単方向 | アクティブ |
| fact_cultural_property.era_key | dim_era.era_key | 多対一 | 単方向 | アクティブ |
| fact_cultural_property.pref_name | dim_prefecture.pref_name | 多対一 | 単方向 | アクティブ |

※ TMDL で省略された属性は既定値(多対一・単方向・アクティブ)として解決している。

## レポート: shiro-lens

- テーマ: CY26SU05
- allowChangeFilterTypes: True
- defaultDrillFilterOtherVisuals: True
- exportDataMode: AllowSummarized
- useDefaultAggregateDisplayName: True
- useEnhancedTooltips: True
- useStylableVisualContainerHeader: True

### ページ: ページ 1

- サイズ: 1280 × 720 / 表示: FitToPage

#### ワイヤーフレーム

```text
+-----+ +-----------++-----------------------------------------+
| v1  | | v2        || v5                                      |
|     | +-----------++-----------------------------------------+
|     |             +------------------------------------------+
|     |             | v4                                       |
|     |             |                                          |
+-----+             |                                          |
                    |                                          |
+------+            |                                          |
| v3   |            |                                          |
|      |            |                                          |
|      |            |                                          |
|      |            |                                          |
|      |            |                                          |
+------+            |                                          |
                    +------------------------------------------+
```

#### ビジュアル一覧

| ラベル | 種別 | フィールド | ソート |
|---|---|---|---|
| v1 | スライサー(slicer) | dim_era.era_name | - |
| v2 | スライサー(slicer) | dim_designation.designation_name | - |
| v3 | スライサー(slicer) | dim_prefecture.region, dim_prefecture.pref_name | - |
| v4 | テーブル(新)(tableEx) | dim_prefecture.region, fact_cultural_property.pref_name, fact_cultural_property.name, dim_era.era_name, fact_cultural_property.inception_year, dim_designation.designation_name, fact_cultural_property.latitude, fact_cultural_property.longitude, fact_cultural_property.image_url | dim_prefecture.region Ascending |
| v5 | カード(新)(cardVisual) | fact_cultural_property.件数, fact_cultural_property.国宝件数, fact_cultural_property.国宝比率 | fact_cultural_property.件数 Descending |

#### フィルタ

| ビジュアル | 対象 | 種別 | 条件 |
|---|---|---|---|
| v1 | dim_era.era_name | Categorical | (条件なし) |
| v2 | dim_designation.designation_name | Categorical | (条件なし) |
| v3 | dim_prefecture.region | Categorical | (条件なし) |
| v3 | dim_prefecture.pref_name | Categorical | (条件なし) |
| v4 | fact_cultural_property.latitude | Advanced | (条件なし) |
| v4 | fact_cultural_property.longitude | Advanced | (条件なし) |
| v4 | fact_cultural_property.pref_name | Categorical | (条件なし) |
| v4 | fact_cultural_property.name | Categorical | (条件なし) |
| v4 | dim_prefecture.region | Categorical | (条件なし) |
| v4 | dim_designation.designation_name | Categorical | (条件なし) |
| v4 | dim_era.era_name | Categorical | (条件なし) |
| v4 | fact_cultural_property.image_url | Categorical | (条件なし) |
| v4 | fact_cultural_property.inception_year | Advanced | (条件なし) |
| v5 | fact_cultural_property.件数 | Advanced | (条件なし) |
| v5 | fact_cultural_property.国宝件数 | Advanced | (条件なし) |
| v5 | fact_cultural_property.国宝比率 | Advanced | (条件なし) |

#### 依存マトリクス

| フィールド | v1 | v2 | v3 | v4 | v5 |
|---|---|---|---|---|---|
| dim_designation.designation_name |  | ✓ |  | ✓ |  |
| dim_era.era_name | ✓ |  |  | ✓ |  |
| dim_prefecture.pref_name |  |  | ✓ |  |  |
| dim_prefecture.region |  |  | ✓ | ✓ |  |
| fact_cultural_property.image_url |  |  |  | ✓ |  |
| fact_cultural_property.inception_year |  |  |  | ✓ |  |
| fact_cultural_property.latitude |  |  |  | ✓ |  |
| fact_cultural_property.longitude |  |  |  | ✓ |  |
| fact_cultural_property.name |  |  |  | ✓ |  |
| fact_cultural_property.pref_name |  |  |  | ✓ |  |
| fact_cultural_property.件数 |  |  |  |  | ✓ |
| fact_cultural_property.国宝件数 |  |  |  |  | ✓ |
| fact_cultural_property.国宝比率 |  |  |  |  | ✓ |

### 付録: 明示プロパティ

既定値から変更されたプロパティのみ(JSON に書かれていない設定は Desktop 既定値)。

| ページ | ビジュアル | プロパティ | 値 |
|---|---|---|---|
| ページ 1 | v1 | `data.mode` | Basic |
| ページ 1 | v1 | `selection.selectAllCheckboxEnabled` | true |
| ページ 1 | v1 | `selection.singleSelect` | false |
| ページ 1 | v2 | `data.isInvertedSelectionMode` | true |
| ページ 1 | v2 | `data.mode` | Basic |
| ページ 1 | v2 | `selection.selectAllCheckboxEnabled` | true |
| ページ 1 | v2 | `selection.singleSelect` | false |
| ページ 1 | v3 | `data.mode` | Basic |
| ページ 1 | v3 | `selection.selectAllCheckboxEnabled` | true |
| ページ 1 | v3 | `selection.singleSelect` | false |
| ページ 1 | v4 | `columnWidth.value[fact_cultural_property.image_url]` | 533.881127883623 |
<!-- pbip-doc:end -->

## 設計判断の記録

自動生成セクションが「何が設定されているか」を示すのに対し、本節は「なぜそうしたか」を記録する。

1. **pref_name による自然キー結合(サロゲートキーなし)** — L1 でドキュメントと実装の不一致として検出し、L2 でユーザー判断により実装準拠(自然キー)に統一した。都道府県名は 47 件で安定・一意であり、サロゲートキーの管理コストに見合う利点がないため。
2. **era_name / designation_name の sort_order 並べ替え** — 既定の五十音順ではなく年代順・格(国宝→重文→その他)順で表示するため。時代の定義は `data/reference/era_master.csv` が SSoT であり、dim_era はそこから生成される(ハードコード複製の禁止は AGENTS.md 不変条件 3)。
3. **era_key = 0(時代不詳)を次元に持つ** — 建造年が欠損・世紀精度のレコードを、レポート上で「欠損」ではなく明示カテゴリとして集計・フィルタ可能にするため(SPEC F-05)。
4. **latitude / longitude は「集計しない」+緯度・経度カテゴリ** — 座標の合計・平均は無意味なため誤集計を防止し、マップ ビジュアルに座標として認識させるため。
5. **image_url は ImageUrl カテゴリ** — テーブル ビジュアルで URL 文字列ではなく画像(天守写真)として描画するため。
6. **[国宝件数] の KEEPFILTERS** — 指定区分スライサーの選択と交差させるため。たとえば「重要文化財」選択時に 817 へ上書きせず 0 を返す(選択を尊重する)挙動を意図している。
7. **QuoteStyle.None → Csv(L7)** — 将来カンマを含む名称が Gold CSV に現れても列ずれしないための予防措置。
8. **Import モード一択** — Gold 層 CSV は DirectQuery 非対応ソースのため(pbip/README.md)。データ更新は CSV 再生成後に Desktop で「最新の情報に更新」する運用。
9. **M ソースのパスはパラメーター `DataGoldPath` 経由(L11)** — Power BI Desktop は相対パスを解決できないため、絶対パスをテキストパラメーターに集約した。クローン環境では Desktop の「データの変換 > パラメーターの編集」で `DataGoldPath` を自環境の `data/gold` 絶対パスに変更するだけでよい。既定値が作者環境のパスである点は仕様(パラメーター既定値は何かしらの実パスである必要がある)。

## 変更手順

1. セマンティックモデル/レポートを変更する(TMDL 直接編集 または Power BI Desktop)。
   使い分けと Red/Green の考え方は [pbip/README.md](../pbip/README.md) の「ループ対象としての扱い」に従う。
2. 本書の自動生成セクションを再生成する:

   ```powershell
   # リポジトリルートから
   $env:PYTHONPATH = "tools\pbip_doc\src"
   python -m pbip_doc pbip -o docs/DESIGN_PBIP.md
   ```

3. `git diff docs/DESIGN_PBIP.md` で意図した変更だけが現れていることを確認し、pbip の変更と同一コミットに含める。

補足:

- スライサーの保存時選択状態は「設計ではなく状態」のため既定で除外している。必要な場合のみ `--include-state` を付ける(本書では使わない)。
- Power BI Desktop で保存すると、レイアウト座標などの数値 diff が意図せず出ることがある。再生成後の diff で「設計変更」と「保存ノイズ」を区別すること。
- 手書きセクション(本節・位置づけ・設計判断)はマーカー区間の外にあるため再生成の影響を受けない。
