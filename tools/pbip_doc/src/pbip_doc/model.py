"""pbip_doc の中間モデル。抽出(tmdl/report)と描画(render)の境界。"""

from __future__ import annotations

from dataclasses import dataclass, field as dc_field


# --- セマンティックモデル(TMDL)側 ---


@dataclass
class TmdlColumn:
    name: str
    data_type: str | None = None
    source_column: str | None = None
    format_string: str | None = None
    data_category: str | None = None
    summarize_by: str | None = None
    sort_by_column: str | None = None
    is_hidden: bool = False


@dataclass
class TmdlMeasure:
    name: str
    expression: str = ""
    format_string: str | None = None
    is_hidden: bool = False


@dataclass
class TmdlPartition:
    name: str
    source_type: str | None = None
    mode: str | None = None
    expression: str = ""


@dataclass
class TmdlTable:
    name: str
    is_hidden: bool = False
    columns: list[TmdlColumn] = dc_field(default_factory=list)
    measures: list[TmdlMeasure] = dc_field(default_factory=list)
    partitions: list[TmdlPartition] = dc_field(default_factory=list)


@dataclass
class TmdlRelationship:
    name: str
    from_column: str = ""
    to_column: str = ""
    from_cardinality: str = "many"
    to_cardinality: str = "one"
    cross_filtering_behavior: str = "oneDirection"
    is_active: bool = True


@dataclass
class TmdlExpression:
    """expressions.tmdl の共有式。IsParameterQuery=true のものは M パラメーター。"""

    name: str
    expression: str = ""
    is_parameter: bool = False
    value: str | None = None
    value_type: str | None = None


@dataclass
class SemanticModel:
    name: str
    tables: list[TmdlTable] = dc_field(default_factory=list)
    relationships: list[TmdlRelationship] = dc_field(default_factory=list)
    expressions: list[TmdlExpression] = dc_field(default_factory=list)


# --- レポート(PBIR)側 ---


@dataclass
class FieldRef:
    kind: str  # "column" | "measure" | "other"
    entity: str
    prop: str

    def __str__(self) -> str:
        return f"{self.entity}.{self.prop}"


@dataclass
class Projection:
    role: str
    field: FieldRef
    active: bool = False


@dataclass
class SortItem:
    field: FieldRef
    direction: str = ""


@dataclass
class VisualFilter:
    field: FieldRef
    filter_type: str = ""
    condition: str | None = None


@dataclass
class Visual:
    name: str
    visual_type: str
    label: str = ""
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    width: float = 0.0
    height: float = 0.0
    tab_order: int | None = None
    projections: list[Projection] = dc_field(default_factory=list)
    sorts: list[SortItem] = dc_field(default_factory=list)
    filters: list[VisualFilter] = dc_field(default_factory=list)
    saved_state: list[str] = dc_field(default_factory=list)
    properties: dict[str, str] = dc_field(default_factory=dict)


@dataclass
class Page:
    name: str
    display_name: str = ""
    width: float = 0.0
    height: float = 0.0
    display_option: str = ""
    visuals: list[Visual] = dc_field(default_factory=list)


@dataclass
class ReportDef:
    name: str
    theme: str | None = None
    settings: dict = dc_field(default_factory=dict)
    pages: list[Page] = dc_field(default_factory=list)


@dataclass
class PbipProject:
    root: str
    semantic_models: list[SemanticModel] = dc_field(default_factory=list)
    reports: list[ReportDef] = dc_field(default_factory=list)
