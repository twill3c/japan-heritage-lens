# pbip_doc

PBIP(Power BI プロジェクト)から Markdown 設計書を生成する汎用ツール。
shiro-lens には依存しない(将来の切り出しを想定した独立パッケージ)。

## 対応形式

- セマンティックモデル: **TMDL**(`*.SemanticModel/definition/`)
- レポート: **PBIR**(`*.Report/definition/pages/`)

いずれも現行 Power BI Desktop の標準出力形式。旧形式(`model.bim` / 単一 `report.json`)は非対応。

## 使い方

```powershell
# リポジトリルートから(インストール不要)
$env:PYTHONPATH = "tools\pbip_doc\src"
python -m pbip_doc <PBIPルート> -o docs/DESIGN_PBIP.md
```

| オプション | 説明 |
|---|---|
| `-o, --output` | 出力先 Markdown。**マーカー区間のみ**更新する(省略時は標準出力) |
| `--json PATH` | 中間モデルを JSON でも出力 |
| `--include-state` | スライサーの保存時選択状態など「設計ではない状態」も含める |

## マーカー方式

出力ファイル内の `<!-- pbip-doc:begin -->` 〜 `<!-- pbip-doc:end -->` の区間だけを再生成する。
区間の外(位置づけ・設計判断・変更手順などの手書きセクション)は変更しない。
ファイルが存在しない場合はマーカー付きで新規作成する。

## 生成内容と限界

- セマンティックモデル: スタースキーマ図(mermaid)/ テーブル・列定義 / パーティション(M ソース)/ メジャー(DAX)/ リレーションシップ(TMDL 省略時は既定値=多対一・単方向・アクティブに解決)
- レポート: ページ / ワイヤーフレーム(ASCII)/ ビジュアル一覧(フィールドバインド・ソート)/ フィルタ / 依存マトリクス / 明示プロパティ(付録)
- **限界**: PBIR に書かれるのは既定値からの差分のみ。生成されるのは「明示設定の記録」であり、見た目の完全仕様ではない。未知の構文・スキーマ要素は無視して通す(寛容パース)。

## テスト

リポジトリルートの `pytest -x -q` に含まれる(`tools/pbip_doc/tests/`)。
