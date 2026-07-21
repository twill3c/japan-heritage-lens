"""TMDL サブセットパーサーのテスト(T-PD-TMDL)。"""

from pathlib import Path

import pytest

from pbip_doc.tmdl import parse_expressions, parse_relationships, parse_table

FIXTURE = Path(__file__).parent / "fixtures" / "sample_pbip"
TABLES = FIXTURE / "Sample.SemanticModel" / "definition" / "tables"


@pytest.fixture(scope="module")
def fact():
    return parse_table((TABLES / "fact_sales.tmdl").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def dim():
    return parse_table((TABLES / "dim_product.tmdl").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def relationships():
    text = (FIXTURE / "Sample.SemanticModel" / "definition" / "relationships.tmdl").read_text(
        encoding="utf-8"
    )
    return parse_relationships(text)


class TestTable:
    def test_table_name(self, fact):
        assert fact.name == "fact_sales"

    def test_column_names_in_order(self, fact):
        assert [c.name for c in fact.columns] == [
            "sale_id",
            "product_key",
            "amount",
            "image_url",
            "secret",
        ]

    def test_column_properties(self, fact):
        col = {c.name: c for c in fact.columns}["product_key"]
        assert col.data_type == "int64"
        assert col.format_string == "0"
        assert col.summarize_by == "none"
        assert col.source_column == "product_key"

    def test_data_category(self, fact):
        col = {c.name: c for c in fact.columns}["image_url"]
        assert col.data_category == "ImageUrl"

    def test_hidden_column_flag(self, fact):
        cols = {c.name: c for c in fact.columns}
        assert cols["secret"].is_hidden is True
        assert cols["amount"].is_hidden is False

    def test_sort_by_column(self, dim):
        col = {c.name: c for c in dim.columns}["product_name"]
        assert col.sort_by_column == "sort_order"

    def test_unknown_constructs_are_tolerated(self, dim):
        # hierarchy/level を含んでいても列は 3 本だけ抽出される
        assert len(dim.columns) == 3


class TestMeasure:
    def test_single_line_measure(self, fact):
        m = {m.name: m for m in fact.measures}["売上件数"]
        assert m.expression == "COUNTROWS(fact_sales)"
        assert m.format_string == "#,0"

    def test_multiline_measure_with_quoted_name(self, fact):
        m = {m.name: m for m in fact.measures}["売上比率"]
        assert "VAR total = COUNTROWS(ALL(fact_sales))" in m.expression
        assert "RETURN DIVIDE([売上件数], total)" in m.expression
        # プロパティ行は式に混入しない
        assert "formatString" not in m.expression
        assert m.format_string == "0.0%"


class TestPartition:
    def test_partition_mode_and_source(self, fact):
        assert len(fact.partitions) == 1
        p = fact.partitions[0]
        assert p.mode == "import"
        assert p.source_type == "m"
        assert "Csv.Document" in p.expression


@pytest.fixture(scope="module")
def expressions():
    text = (FIXTURE / "Sample.SemanticModel" / "definition" / "expressions.tmdl").read_text(
        encoding="utf-8"
    )
    return parse_expressions(text)


class TestExpressions:
    def test_count(self, expressions):
        assert len(expressions) == 2

    def test_parameter(self, expressions):
        param = {e.name: e for e in expressions}["DataPath"]
        assert param.is_parameter is True
        assert param.value == "C:\\data"
        assert param.value_type == "Text"

    def test_shared_expression_multiline(self, expressions):
        expr = {e.name: e for e in expressions}["BuildInfo"]
        assert expr.is_parameter is False
        assert "let" in expr.expression
        assert 'info = "sample"' in expr.expression


class TestRelationships:
    def test_count(self, relationships):
        assert len(relationships) == 2

    def test_defaults_resolved(self, relationships):
        rel = relationships[0]
        assert rel.from_column == "fact_sales.product_key"
        assert rel.to_column == "dim_product.product_key"
        assert rel.from_cardinality == "many"
        assert rel.to_cardinality == "one"
        assert rel.cross_filtering_behavior == "oneDirection"
        assert rel.is_active is True

    def test_explicit_properties(self, relationships):
        rel = relationships[1]
        assert rel.is_active is False
        assert rel.cross_filtering_behavior == "bothDirections"
