"""PBIR レポート定義抽出のテスト(T-PD-RPT)。"""

from pathlib import Path

import pytest

from pbip_doc.report import parse_report

FIXTURE = Path(__file__).parent / "fixtures" / "sample_pbip"


@pytest.fixture(scope="module")
def report():
    return parse_report(FIXTURE / "Sample.Report")


@pytest.fixture(scope="module")
def page(report):
    return report.pages[0]


class TestPage:
    def test_page_metadata(self, report, page):
        assert len(report.pages) == 1
        assert page.display_name == "サンプルページ"
        assert page.width == 1280
        assert page.height == 720
        assert page.display_option == "FitToPage"

    def test_visuals_ordered_by_tab_order(self, page):
        assert [v.visual_type for v in page.visuals] == ["slicer", "tableEx"]

    def test_visual_labels(self, page):
        assert [v.label for v in page.visuals] == ["v1", "v2"]


class TestProjections:
    def test_column_and_measure_are_distinguished(self, page):
        table = page.visuals[1]
        kinds = {(p.field.kind, str(p.field)) for p in table.projections}
        assert ("column", "dim_product.product_name") in kinds
        assert ("column", "fact_sales.amount") in kinds
        assert ("measure", "fact_sales.売上件数") in kinds

    def test_sort_definition(self, page):
        table = page.visuals[1]
        assert len(table.sorts) == 1
        assert str(table.sorts[0].field) == "dim_product.product_name"
        assert table.sorts[0].direction == "Ascending"


class TestFilters:
    def test_filter_slots(self, page):
        table = page.visuals[1]
        by_field = {str(f.field): f for f in table.filters}
        assert by_field["dim_product.product_name"].filter_type == "Categorical"
        assert by_field["fact_sales.売上件数"].filter_type == "Advanced"

    def test_in_condition_rendered_human_readable(self, page):
        table = page.visuals[1]
        cond = {str(f.field): f.condition for f in table.filters}["dim_product.product_name"]
        assert cond == "dim_product.product_name IN {Gadget, Sprocket}"

    def test_condition_absent_when_not_set(self, page):
        table = page.visuals[1]
        assert {str(f.field): f.condition for f in table.filters}["fact_sales.売上件数"] is None


class TestSavedState:
    def test_slicer_saved_selection_is_captured_separately(self, page):
        slicer = page.visuals[0]
        assert slicer.saved_state == ["dim_product.product_name IN {Widget}"]

    def test_visual_without_state(self, page):
        assert page.visuals[1].saved_state == []
