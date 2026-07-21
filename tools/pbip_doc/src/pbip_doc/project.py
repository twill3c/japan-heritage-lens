"""PBIP フォルダー構造の探索と読み込み。"""

from __future__ import annotations

from pathlib import Path

from .model import PbipProject, SemanticModel
from .report import parse_report
from .tmdl import parse_expressions, parse_relationships, parse_table


def parse_semantic_model(model_dir: Path) -> SemanticModel:
    """<name>.SemanticModel フォルダー(TMDL 形式)を SemanticModel に変換する。"""
    definition = model_dir / "definition"
    model = SemanticModel(name=model_dir.name.removesuffix(".SemanticModel"))
    tables_dir = definition / "tables"
    if tables_dir.is_dir():
        for tmdl_path in sorted(tables_dir.glob("*.tmdl")):
            model.tables.append(parse_table(tmdl_path.read_text(encoding="utf-8-sig")))
    expressions_path = definition / "expressions.tmdl"
    if expressions_path.exists():
        model.expressions = parse_expressions(expressions_path.read_text(encoding="utf-8-sig"))
    relationships_path = definition / "relationships.tmdl"
    if relationships_path.exists():
        model.relationships = parse_relationships(
            relationships_path.read_text(encoding="utf-8-sig")
        )
    return model


def load_project(root: Path) -> PbipProject:
    """PBIP ルート(*.SemanticModel / *.Report を含むフォルダー)を読み込む。

    対応形式は TMDL + PBIR(現行 Power BI Desktop の標準出力)のみ。
    """
    root = Path(root)
    if not root.is_dir():
        raise FileNotFoundError(f"フォルダーが存在しない: {root}")
    model_dirs = sorted(d for d in root.glob("*.SemanticModel") if d.is_dir())
    report_dirs = sorted(d for d in root.glob("*.Report") if d.is_dir())
    if not model_dirs and not report_dirs:
        raise ValueError(
            f"PBIP 構造(*.SemanticModel / *.Report)が見つからない: {root}"
        )
    return PbipProject(
        root=str(root),
        semantic_models=[parse_semantic_model(d) for d in model_dirs],
        reports=[parse_report(d) for d in report_dirs],
    )
