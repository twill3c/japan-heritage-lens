"""PBIR(拡張レポート形式)の定義 JSON から構造を抽出する。

JSON に書かれるのは既定値からの差分のみであるため、ここで得られるのは
「明示的に設定された内容」であって見た目の完全仕様ではない。
未知の構造は無視して通す(防御的抽出)。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .model import FieldRef, Page, Projection, ReportDef, SortItem, Visual, VisualFilter

_COMPARISON_OPS = {0: "=", 1: ">", 2: ">=", 3: "<", 4: "<="}


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _literal(node: Any) -> str:
    """フィルタ条件の Literal を可読値へ('Widget' → Widget, 120.5D → 120.5)。"""
    if not isinstance(node, dict) or "Literal" not in node:
        return "?"
    value = str(node["Literal"].get("Value", "?"))
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    if value and value[-1] in "LD" and value[:-1].replace(".", "", 1).lstrip("-").isdigit():
        return value[:-1]
    return value


def _field_ref(field: dict, aliases: dict[str, str] | None = None) -> FieldRef | None:
    aliases = aliases or {}
    for key, kind in (("Column", "column"), ("Measure", "measure")):
        if key in field:
            inner = field[key]
            source = inner.get("Expression", {}).get("SourceRef", {})
            entity = source.get("Entity") or aliases.get(source.get("Source", ""), "?")
            return FieldRef(kind=kind, entity=entity, prop=inner.get("Property", "?"))
    return None


def _render_condition(condition: dict, aliases: dict[str, str]) -> str:
    if "In" in condition:
        clause = condition["In"]
        target = _field_ref(clause.get("Expressions", [{}])[0], aliases)
        values = [_literal(row[0]) for row in clause.get("Values", []) if row]
        return f"{target or '?'} IN {{{', '.join(values)}}}"
    if "Not" in condition:
        inner = _render_condition(condition["Not"].get("Expression", {}), aliases)
        return f"NOT ({inner})"
    if "Comparison" in condition:
        clause = condition["Comparison"]
        op = _COMPARISON_OPS.get(clause.get("ComparisonKind"), "?")
        left = clause.get("Left", {})
        left_str = str(_field_ref(left, aliases) or _literal(left))
        right = clause.get("Right", {})
        right_str = str(_field_ref(right, aliases) or _literal(right))
        return f"{left_str} {op} {right_str}"
    if "And" in condition or "Or" in condition:
        key = "And" if "And" in condition else "Or"
        clause = condition[key]
        parts = [_render_condition(clause.get(side, {}), aliases) for side in ("Left", "Right")]
        return f"({parts[0]} {key.upper()} {parts[1]})"
    return "(解析対象外の条件)"


def _render_filter(filter_dict: dict | None) -> list[str]:
    """PBIR のフィルタ定義(Version/From/Where)を可読な条件文字列のリストへ。"""
    if not filter_dict:
        return []
    aliases = {
        f.get("Name", ""): f.get("Entity", "?")
        for f in filter_dict.get("From", [])
        if isinstance(f, dict)
    }
    rendered = []
    for where in filter_dict.get("Where", []):
        condition = where.get("Condition")
        if condition:
            rendered.append(_render_condition(condition, aliases))
    return rendered


def _flatten_properties(objects: dict) -> dict[str, str]:
    """objects 配下の Literal 値プロパティを key=value に平坦化(複雑な式はスキップ)。"""
    flat: dict[str, str] = {}
    for group, items in objects.items():
        if not isinstance(items, list):
            continue
        for item in items:
            selector = item.get("selector", {}).get("metadata", "")
            for prop, value in item.get("properties", {}).items():
                literal = value.get("expr", {}).get("Literal", {}) if isinstance(value, dict) else {}
                if "Value" not in literal:
                    continue
                key = f"{group}.{prop}" + (f"[{selector}]" if selector else "")
                flat[key] = _literal({"Literal": literal})
    return flat


def _saved_state(objects: dict) -> list[str]:
    """objects.general.filter に焼き込まれた保存時の選択状態(設計ではなく状態)。"""
    state: list[str] = []
    for item in objects.get("general", []):
        filter_prop = item.get("properties", {}).get("filter", {})
        if isinstance(filter_prop, dict):
            state.extend(_render_filter(filter_prop.get("filter")))
    return state


def _parse_visual(data: dict) -> Visual:
    position = data.get("position", {})
    vis = data.get("visual", {})
    visual = Visual(
        name=data.get("name", "?"),
        visual_type=vis.get("visualType", "unknown"),
        x=position.get("x", 0.0),
        y=position.get("y", 0.0),
        z=position.get("z", 0.0),
        width=position.get("width", 0.0),
        height=position.get("height", 0.0),
        tab_order=position.get("tabOrder"),
    )
    query = vis.get("query", {})
    for role, role_body in query.get("queryState", {}).items():
        for projection in role_body.get("projections", []):
            ref = _field_ref(projection.get("field", {}))
            if ref is None:
                query_ref = projection.get("queryRef", "?")
                entity, _, prop = query_ref.partition(".")
                ref = FieldRef(kind="other", entity=entity, prop=prop or query_ref)
            visual.projections.append(
                Projection(role=role, field=ref, active=projection.get("active", False))
            )
    for sort in query.get("sortDefinition", {}).get("sort", []):
        ref = _field_ref(sort.get("field", {}))
        if ref is not None:
            visual.sorts.append(SortItem(field=ref, direction=sort.get("direction", "")))
    for flt in data.get("filterConfig", {}).get("filters", []):
        ref = _field_ref(flt.get("field", {}))
        if ref is None:
            continue
        conditions = _render_filter(flt.get("filter"))
        visual.filters.append(
            VisualFilter(
                field=ref,
                filter_type=flt.get("type", ""),
                condition=" AND ".join(conditions) if conditions else None,
            )
        )
    objects = vis.get("objects", {})
    visual.saved_state = _saved_state(objects)
    visual.properties = _flatten_properties(objects)
    return visual


def _parse_page(page_dir: Path) -> Page:
    meta = _load_json(page_dir / "page.json")
    page = Page(
        name=meta.get("name", page_dir.name),
        display_name=meta.get("displayName", ""),
        width=meta.get("width", 0.0),
        height=meta.get("height", 0.0),
        display_option=meta.get("displayOption", ""),
    )
    visuals_dir = page_dir / "visuals"
    if visuals_dir.is_dir():
        for visual_json in sorted(visuals_dir.glob("*/visual.json")):
            page.visuals.append(_parse_visual(_load_json(visual_json)))
    page.visuals.sort(key=lambda v: (v.tab_order is None, v.tab_order, v.name))
    for index, visual in enumerate(page.visuals, start=1):
        visual.label = f"v{index}"
    return page


def parse_report(report_dir: Path) -> ReportDef:
    """<name>.Report フォルダーを ReportDef に変換する。"""
    report_dir = Path(report_dir)
    definition = report_dir / "definition"
    report = ReportDef(name=report_dir.name.removesuffix(".Report"))

    report_json_path = definition / "report.json"
    if report_json_path.exists():
        meta = _load_json(report_json_path)
        report.theme = meta.get("themeCollection", {}).get("baseTheme", {}).get("name")
        report.settings = meta.get("settings", {})

    pages_dir = definition / "pages"
    if not pages_dir.is_dir():
        return report
    page_order = None
    pages_json = pages_dir / "pages.json"
    if pages_json.exists():
        page_order = _load_json(pages_json).get("pageOrder")
    if not page_order:
        page_order = sorted(d.name for d in pages_dir.iterdir() if d.is_dir())
    for page_name in page_order:
        page_dir = pages_dir / page_name
        if (page_dir / "page.json").exists():
            report.pages.append(_parse_page(page_dir))
    return report
