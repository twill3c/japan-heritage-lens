"""TMDL の寛容なサブセットパーサー。

設計書に必要な構造(table/column/measure/partition/relationship)だけを型付きで取り出し、
未知の構文(hierarchy 等)はノードとして保持するだけで解釈しない。
完全準拠パーサーではない(対象: Power BI Desktop が出力する TMDL)。
"""

from __future__ import annotations

import re

from .model import (
    TmdlColumn,
    TmdlExpression,
    TmdlMeasure,
    TmdlPartition,
    TmdlRelationship,
    TmdlTable,
)

OBJECT_KEYWORDS = {
    "table",
    "expression",
    "column",
    "measure",
    "partition",
    "relationship",
    "hierarchy",
    "level",
    "annotation",
    "model",
    "role",
    "perspective",
    "cultureInfo",
    "variation",
    "extendedProperty",
    "calculationGroup",
    "calculationItem",
}


class _Node:
    """TMDL の 1 オブジェクト(汎用)。"""

    __slots__ = ("kind", "name", "expression", "props", "flags", "children")

    def __init__(self, kind: str, name: str = "") -> None:
        self.kind = kind
        self.name = name
        self.expression = ""
        self.props: dict[str, str] = {}
        self.flags: set[str] = set()
        self.children: list[_Node] = []


def _indent_of(line: str) -> int:
    """タブ(または 4 スペース)を 1 レベルとしてインデント段数を返す。"""
    level = 0
    i = 0
    while i < len(line):
        if line[i] == "\t":
            level += 1
            i += 1
        elif line.startswith("    ", i):
            level += 1
            i += 4
        else:
            break
    return level


def _unquote(name: str) -> str:
    if len(name) >= 2 and name.startswith("'") and name.endswith("'"):
        return name[1:-1]
    return name


def _dedent_expression(rhs: str, lines: list[str]) -> str:
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and any(ln for ln in lines) and all(ln.startswith("\t") for ln in lines if ln):
        lines = [ln[1:] if ln else "" for ln in lines]
    body = "\n".join(lines)
    if rhs and body:
        return rhs + "\n" + body
    return body or rhs


def parse_tmdl(text: str) -> list[_Node]:
    """TMDL テキストをトップレベルノードのリストに変換する。"""
    roots: list[_Node] = []
    stack: list[tuple[int, _Node]] = []
    # 進行中の `X =` 複数行式: (対象ノード, プロパティ名 or None, 基準インデント, 右辺, 継続行)
    pending: tuple[_Node, str | None, int, str, list[str]] | None = None

    def finalize() -> None:
        nonlocal pending
        assert pending is not None
        node, key, _, rhs, lines = pending
        value = _dedent_expression(rhs, lines)
        if key is None:
            node.expression = value
        else:
            node.props[key] = value
        pending = None

    for raw in text.splitlines():
        if pending is not None:
            if not raw.strip():
                pending[4].append("")
                continue
            if _indent_of(raw) >= pending[2] + 2:
                pending[4].append(raw)
                continue
            finalize()
        if not raw.strip():
            continue
        indent = _indent_of(raw)
        stripped = raw.strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1] if stack else None

        # 代入(オブジェクトヘッダー `measure X = ...` / プロパティ `source = ...`)
        left: str | None = None
        rhs = ""
        if stripped.endswith(" ="):
            left = stripped[:-2].rstrip()
        elif " = " in stripped:
            left, _, rhs = stripped.partition(" = ")
            left = left.rstrip()
            rhs = rhs.strip()
        if left is not None:
            head, _, name = left.partition(" ")
            if head in OBJECT_KEYWORDS:
                node = _Node(head, _unquote(name.strip()))
                (parent.children if parent else roots).append(node)
                stack.append((indent, node))
                pending = (node, None, indent, rhs, [])
            elif parent is not None and " " not in left:
                pending = (parent, left, indent, rhs, [])
            continue

        first, _, rest = stripped.partition(" ")
        if first.endswith(":"):
            if parent is not None:
                parent.props[first[:-1]] = rest.strip()
            continue
        if first in OBJECT_KEYWORDS:
            node = _Node(first, _unquote(rest.strip()))
            (parent.children if parent else roots).append(node)
            stack.append((indent, node))
            continue
        if first == "ref":
            continue
        if parent is not None and not rest:
            parent.flags.add(first)

    if pending is not None:
        finalize()
    return roots


def _flag(node: _Node, name: str) -> bool:
    return name in node.flags or node.props.get(name, "").strip().lower() == "true"


def _to_table(node: _Node) -> TmdlTable:
    table = TmdlTable(name=node.name, is_hidden=_flag(node, "isHidden"))
    for child in node.children:
        if child.kind == "column":
            table.columns.append(
                TmdlColumn(
                    name=child.name,
                    data_type=child.props.get("dataType"),
                    source_column=child.props.get("sourceColumn"),
                    format_string=child.props.get("formatString"),
                    data_category=child.props.get("dataCategory"),
                    summarize_by=child.props.get("summarizeBy"),
                    sort_by_column=child.props.get("sortByColumn"),
                    is_hidden=_flag(child, "isHidden"),
                )
            )
        elif child.kind == "measure":
            table.measures.append(
                TmdlMeasure(
                    name=child.name,
                    expression=child.expression,
                    format_string=child.props.get("formatString"),
                    is_hidden=_flag(child, "isHidden"),
                )
            )
        elif child.kind == "partition":
            table.partitions.append(
                TmdlPartition(
                    name=child.name,
                    source_type=child.expression or None,
                    mode=child.props.get("mode"),
                    expression=child.props.get("source", ""),
                )
            )
    return table


def parse_table(text: str) -> TmdlTable:
    """table 定義の TMDL テキストを TmdlTable に変換する。"""
    for node in parse_tmdl(text):
        if node.kind == "table":
            return _to_table(node)
    raise ValueError("table 定義が見つからない")


def parse_expressions(text: str) -> list[TmdlExpression]:
    """expressions.tmdl を TmdlExpression のリストに変換する。

    `meta [IsParameterQuery=true, ...]` を持つものはパラメーターとして
    既定値(先頭のリテラル)と Type を抽出する。
    """
    expressions = []
    for node in parse_tmdl(text):
        if node.kind != "expression":
            continue
        raw = node.expression
        is_parameter = "IsParameterQuery=true" in raw
        value = None
        value_type = None
        if is_parameter:
            value_match = re.match(r'^"([^"]*)"', raw)
            if value_match:
                value = value_match.group(1)
            type_match = re.search(r'Type="([^"]+)"', raw)
            if type_match:
                value_type = type_match.group(1)
        expressions.append(
            TmdlExpression(
                name=node.name,
                expression=raw,
                is_parameter=is_parameter,
                value=value,
                value_type=value_type,
            )
        )
    return expressions


def parse_relationships(text: str) -> list[TmdlRelationship]:
    """relationships.tmdl を TmdlRelationship のリストに変換する。

    TMDL で省略された属性は TOM の既定値(多対一・単方向・アクティブ)に解決する。
    """
    relationships = []
    for node in parse_tmdl(text):
        if node.kind != "relationship":
            continue
        relationships.append(
            TmdlRelationship(
                name=node.name,
                from_column=node.props.get("fromColumn", ""),
                to_column=node.props.get("toColumn", ""),
                from_cardinality=node.props.get("fromCardinality", "many"),
                to_cardinality=node.props.get("toCardinality", "one"),
                cross_filtering_behavior=node.props.get("crossFilteringBehavior", "oneDirection"),
                is_active=node.props.get("isActive", "true").strip().lower() != "false",
            )
        )
    return relationships
