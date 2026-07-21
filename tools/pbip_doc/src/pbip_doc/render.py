"""中間モデルから GFM Markdown を描画する。

出力は決定的(タイムスタンプなし)。git diff で pbip の変更を追えるようにするため。
"""

from __future__ import annotations

from .model import Page, PbipProject, ReportDef, SemanticModel, TmdlRelationship, Visual

VISUAL_TYPE_JA = {
    "slicer": "スライサー",
    "tableEx": "テーブル(新)",
    "pivotTable": "マトリックス",
    "cardVisual": "カード(新)",
    "card": "カード",
    "multiRowCard": "複数行カード",
    "kpi": "KPI",
    "gauge": "ゲージ",
    "map": "マップ",
    "filledMap": "塗り分け地図",
    "azureMap": "Azure マップ",
    "barChart": "積み上げ横棒グラフ",
    "columnChart": "積み上げ縦棒グラフ",
    "clusteredBarChart": "集合横棒グラフ",
    "clusteredColumnChart": "集合縦棒グラフ",
    "lineChart": "折れ線グラフ",
    "areaChart": "面グラフ",
    "pieChart": "円グラフ",
    "donutChart": "ドーナツ グラフ",
    "treemap": "ツリーマップ",
    "scatterChart": "散布図",
    "waterfallChart": "ウォーターフォール図",
    "funnel": "じょうごグラフ",
    "ribbonChart": "リボン チャート",
    "decompositionTreeVisual": "分解ツリー",
    "keyDriversVisual": "主要なインフルエンサー",
    "actionButton": "ボタン",
    "textbox": "テキスト ボックス",
    "shape": "図形",
    "image": "画像",
}

_CARDINALITY_JA = {("many", "one"): "多対一", ("one", "one"): "一対一", ("many", "many"): "多対多"}
_DIRECTION_JA = {"oneDirection": "単方向", "bothDirections": "双方向", "automatic": "自動"}

_GENERATED_NOTE = (
    "<!-- この区間は pbip_doc により自動生成される。手動編集しないこと。"
    "手書きの記述はマーカー区間の外に書く。 -->"
)


def visual_type_label(visual_type: str) -> str:
    ja = VISUAL_TYPE_JA.get(visual_type)
    return f"{ja}({visual_type})" if ja else visual_type


def _visual_summary(visual: Visual) -> str:
    fields = ", ".join(str(p.field) for p in visual.projections) or "-"
    return f"{visual_type_label(visual.visual_type)}: {fields}"


def _relationship_edge(rel: TmdlRelationship) -> str:
    right = "o{" if rel.to_cardinality == "many" else "||"
    from_table = rel.from_column.rsplit(".", 1)[0]
    to_table = rel.to_column.rsplit(".", 1)[0]
    notes = ""
    if not rel.is_active:
        notes += "(非アクティブ)"
    if rel.cross_filtering_behavior == "bothDirections":
        notes += "(双方向)"
    label = f"{rel.from_column.rsplit('.', 1)[-1]} → {rel.to_column.rsplit('.', 1)[-1]}{notes}"
    return f'    {from_table} }}o--{right} {to_table} : "{label}"'


def _mermaid_er(model: SemanticModel) -> list[str]:
    lines = ["```mermaid", "erDiagram"]
    for rel in model.relationships:
        lines.append(_relationship_edge(rel))
    for table in model.tables:
        lines.append(f"    {table.name} {{")
        for col in table.columns:
            data_type = (col.data_type or "unknown").replace(" ", "_")
            lines.append(f"        {data_type} {col.name.replace(' ', '_')}")
        lines.append("    }")
    lines.append("```")
    return lines


def _table_section(model: SemanticModel) -> list[str]:
    lines: list[str] = []
    for table in model.tables:
        hidden = "(非表示)" if table.is_hidden else ""
        lines += [f"#### {table.name}{hidden}", ""]
        lines.append("| 列名 | 型 | 書式 | 集計 | データカテゴリ | 並べ替え列 | 非表示 |")
        lines.append("|---|---|---|---|---|---|---|")
        for col in table.columns:
            lines.append(
                "| {} | {} | {} | {} | {} | {} | {} |".format(
                    col.name,
                    col.data_type or "",
                    col.format_string or "",
                    col.summarize_by or "",
                    col.data_category or "",
                    col.sort_by_column or "",
                    "✓" if col.is_hidden else "",
                )
            )
        lines.append("")
        for partition in table.partitions:
            source_type = partition.source_type or "?"
            mode = partition.mode or "?"
            lines += [
                f"パーティション `{partition.name}`(mode: {mode} / 種別: {source_type}):",
                "",
                "```",
                partition.expression.strip(),
                "```",
                "",
            ]
    return lines


def _measure_section(model: SemanticModel) -> list[str]:
    lines: list[str] = []
    for table in model.tables:
        for measure in table.measures:
            fmt = f"(書式: `{measure.format_string}`)" if measure.format_string else ""
            hidden = "(非表示)" if measure.is_hidden else ""
            lines += [
                f"**[{measure.name}]**({table.name}){fmt}{hidden}",
                "",
                "```dax",
                measure.expression.strip(),
                "```",
                "",
            ]
    if not lines:
        lines = ["メジャーなし。", ""]
    return lines


def _relationship_section(model: SemanticModel) -> list[str]:
    if not model.relationships:
        return ["リレーションシップなし。", ""]
    lines = [
        "| From | To | カーディナリティ | フィルター方向 | 状態 |",
        "|---|---|---|---|---|",
    ]
    for rel in model.relationships:
        cardinality = _CARDINALITY_JA.get((rel.from_cardinality, rel.to_cardinality), "?")
        direction = _DIRECTION_JA.get(rel.cross_filtering_behavior, rel.cross_filtering_behavior)
        state = "アクティブ" if rel.is_active else "非アクティブ"
        lines.append(f"| {rel.from_column} | {rel.to_column} | {cardinality} | {direction} | {state} |")
    lines.append("")
    lines.append("※ TMDL で省略された属性は既定値(多対一・単方向・アクティブ)として解決している。")
    lines.append("")
    return lines


def _expression_section(model: SemanticModel) -> list[str]:
    if not model.expressions:
        return []
    lines = ["### パラメーター / 共有式", ""]
    lines.append("| 名前 | 種別 | 型 | 値 / 式 |")
    lines.append("|---|---|---|---|")
    for expr in model.expressions:
        if expr.is_parameter:
            kind = "パラメーター"
            value = f"`{expr.value}`" if expr.value is not None else ""
            value_type = expr.value_type or ""
        else:
            kind = "共有式"
            first_line = expr.expression.strip().splitlines()[0] if expr.expression else ""
            value = f"`{first_line} …`" if "\n" in expr.expression else f"`{first_line}`"
            value_type = ""
        lines.append(f"| {expr.name} | {kind} | {value_type} | {value} |")
    lines.append("")
    return lines


def _semantic_model_section(model: SemanticModel) -> list[str]:
    lines = [f"## セマンティックモデル: {model.name}", ""]
    lines += ["### スタースキーマ図", ""]
    lines += _mermaid_er(model)
    lines += [""]
    lines += _expression_section(model)
    lines += ["### テーブル定義", ""]
    lines += _table_section(model)
    lines += ["### メジャー", ""]
    lines += _measure_section(model)
    lines += ["### リレーションシップ", ""]
    lines += _relationship_section(model)
    return lines


def _wireframe(page: Page) -> list[str]:
    if not page.visuals or not page.width or not page.height:
        return ["(ビジュアルなし)"]
    cols = 64
    rows = max(8, round(cols * page.height / page.width / 2.2))
    grid = [[" "] * cols for _ in range(rows)]
    for visual in sorted(page.visuals, key=lambda v: v.z):
        x0 = min(cols - 4, max(0, int(visual.x / page.width * cols)))
        y0 = min(rows - 3, max(0, int(visual.y / page.height * rows)))
        x1 = min(cols - 1, max(x0 + 3, int((visual.x + visual.width) / page.width * cols) - 1))
        y1 = min(rows - 1, max(y0 + 2, int((visual.y + visual.height) / page.height * rows) - 1))
        for row in range(y0, y1 + 1):
            for col in range(x0, x1 + 1):
                on_edge_row = row in (y0, y1)
                on_edge_col = col in (x0, x1)
                if on_edge_row and on_edge_col:
                    grid[row][col] = "+"
                elif on_edge_row:
                    grid[row][col] = "-"
                elif on_edge_col:
                    grid[row][col] = "|"
                else:
                    grid[row][col] = " "
        for offset, char in enumerate(visual.label):
            if x0 + 2 + offset < x1:
                grid[y0 + 1][x0 + 2 + offset] = char
    return ["```text"] + ["".join(row).rstrip() for row in grid] + ["```"]


def _dependency_matrix(page: Page) -> list[str]:
    fields = sorted({str(p.field) for v in page.visuals for p in v.projections})
    if not fields:
        return ["(フィールド参照なし)", ""]
    labels = [v.label for v in page.visuals]
    lines = [
        "| フィールド | " + " | ".join(labels) + " |",
        "|---|" + "---|" * len(labels),
    ]
    for field_name in fields:
        cells = [
            "✓" if any(str(p.field) == field_name for p in v.projections) else ""
            for v in page.visuals
        ]
        lines.append(f"| {field_name} | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def _page_section(page: Page, include_state: bool) -> list[str]:
    lines = [f"### ページ: {page.display_name or page.name}", ""]
    width = int(page.width) if float(page.width).is_integer() else page.width
    height = int(page.height) if float(page.height).is_integer() else page.height
    lines.append(f"- サイズ: {width} × {height} / 表示: {page.display_option or '-'}")
    lines.append("")
    lines += ["#### ワイヤーフレーム", ""]
    lines += _wireframe(page)
    lines += ["", "#### ビジュアル一覧", ""]
    lines.append("| ラベル | 種別 | フィールド | ソート |")
    lines.append("|---|---|---|---|")
    for visual in page.visuals:
        fields = ", ".join(str(p.field) for p in visual.projections) or "-"
        sorts = ", ".join(f"{s.field} {s.direction}" for s in visual.sorts) or "-"
        lines.append(
            f"| {visual.label} | {visual_type_label(visual.visual_type)} | {fields} | {sorts} |"
        )
    lines.append("")
    lines += ["#### フィルタ", ""]
    filter_rows = [
        (visual.label, flt) for visual in page.visuals for flt in visual.filters
    ]
    if filter_rows:
        lines.append("| ビジュアル | 対象 | 種別 | 条件 |")
        lines.append("|---|---|---|---|")
        for label, flt in filter_rows:
            lines.append(
                f"| {label} | {flt.field} | {flt.filter_type} | {flt.condition or '(条件なし)'} |"
            )
        lines.append("")
    else:
        lines += ["(フィルタなし)", ""]
    if include_state:
        state_rows = [(v.label, s) for v in page.visuals for s in v.saved_state]
        lines += ["#### 保存時の選択状態(設計ではなく保存タイミング依存の状態)", ""]
        if state_rows:
            lines.append("| ビジュアル | 条件 |")
            lines.append("|---|---|")
            for label, state in state_rows:
                lines.append(f"| {label} | {state} |")
            lines.append("")
        else:
            lines += ["(選択状態なし)", ""]
    lines += ["#### 依存マトリクス", ""]
    lines += _dependency_matrix(page)
    return lines


def _properties_appendix(report: ReportDef) -> list[str]:
    rows = [
        (page.display_name or page.name, visual.label, key, value)
        for page in report.pages
        for visual in page.visuals
        for key, value in sorted(visual.properties.items())
    ]
    if not rows:
        return []
    lines = [
        "### 付録: 明示プロパティ",
        "",
        "既定値から変更されたプロパティのみ(JSON に書かれていない設定は Desktop 既定値)。",
        "",
        "| ページ | ビジュアル | プロパティ | 値 |",
        "|---|---|---|---|",
    ]
    for page_name, label, key, value in rows:
        lines.append(f"| {page_name} | {label} | `{key}` | {value} |")
    lines.append("")
    return lines


def _report_section(report: ReportDef, include_state: bool) -> list[str]:
    lines = [f"## レポート: {report.name}", ""]
    lines.append(f"- テーマ: {report.theme or '-'}")
    for key, value in sorted(report.settings.items()):
        lines.append(f"- {key}: {value}")
    lines.append("")
    for page in report.pages:
        lines += _page_section(page, include_state)
    lines += _properties_appendix(report)
    return lines


def render_document(project: PbipProject, include_state: bool = False) -> str:
    """プロジェクト全体を Markdown(マーカー区間の内側)として描画する。"""
    lines: list[str] = [_GENERATED_NOTE, ""]
    for model in project.semantic_models:
        lines += _semantic_model_section(model)
    for report in project.reports:
        lines += _report_section(report, include_state)
    return "\n".join(lines).rstrip() + "\n"
