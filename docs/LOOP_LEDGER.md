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
{"loop_id": "L8", "date": "2026-07-21", "stage_reached": "Ship", "files_changed": ["tools/pbip_doc/(新規一式)", "pyproject.toml", ".github/workflows/ci.yml"], "tests_added": ["T-PD-TMDL(13)", "T-PD-RPT(10)", "T-PD-RDR(10)", "T-PD-INJ(5)", "T-PD-CLI(6)"], "tests_passed": true, "notes": "PBIP→Markdown設計書の汎用生成ツール pbip_doc を tools/ 配下に独立パッケージとしてTDDで実装(shiro-lens非依存・標準ライブラリのみ・TMDL+PBIRのみ対応)。TMDL寛容パーサー(リレーションシップ省略属性は既定値=多対一・単方向・アクティブに解決)、PBIR抽出(スライサー保存時選択状態は設計でなく状態として既定除外、--include-stateで包含)、GFMレンダラー(mermaid ER図/ASCIIワイヤーフレーム/依存マトリクス/明示プロパティ付録)、マーカー区間注入(pbip-doc:begin/end、手書きセクション共存)。pytest testpaths と CI の ruff 対象に tools を追加。実pbipスモーク検証済み。次ループ: docs/DESIGN_PBIP.md 生成+手書きセクション(位置づけ/設計判断/変更手順)執筆。"}
{"loop_id": "L9", "date": "2026-07-21", "stage_reached": "Ship", "files_changed": ["docs/DESIGN_PBIP.md"], "tests_added": [], "tests_passed": true, "notes": "PBIP設計書を新規作成。手書きセクション(位置づけ=AGENTS.md/SPEC.md/pbip READMEとの役割分担、設計判断9項目=自然キー結合/sort_order/era_key=0/座標・画像カテゴリ/KEEPFILTERS意図/QuoteStyle.Csv/Import一択/M絶対パス制約、変更手順=再生成コマンドと運用注意)+pbip_docによる自動生成区間(--include-stateなし)で構成。再実行で冪等・手書き保全を確認。docsのみのためRed/Green対象外(L2先例)。注意: 自動生成区間はワーキングツリーの現状(L7 Redの未コミットビジュアル5本を含む)を反映しており、L7のShip時に本書も再生成して同期すること。"}
{"loop_id": "L7", "date": "2026-07-21", "stage_reached": "Ship", "files_changed": ["pbip/shiro-lens.Report/(ビジュアル5本・ページ・レポート設定)", "pbip/shiro-lens.SemanticModel/(TMDL体裁・diagramLayout)"], "tests_added": [], "tests_passed": true, "notes": "L7クローズ。Red期待値をユーザーがDesktop目視でGreen確認(カード[件数]=3,599/[国宝件数]=817/[国宝比率]=22.7%、時代・指定区分スライサーの並び順)。Gold CSVからの検算でも3599/817/22.7%・QIDユニークを確認。ビジュアル構成: 時代スライサー/指定区分スライサー/地方→都道府県階層スライサー/カード(メジャー3本)/詳細テーブル9列(image_url画像表示)。スライサーの保存時選択状態(平安〜江戸・近畿)がvisual.jsonに焼き込まれている点は既知(DESIGN_PBIP.mdでは既定除外)。docs/DESIGN_PBIP.mdは生成済み内容と同期済みのため差分なし。"}
```
