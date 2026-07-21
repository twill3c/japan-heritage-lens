"""Markdown レンダラーのテスト(T-PD-RDR)。"""

from pathlib import Path

import pytest

from pbip_doc.project import load_project
from pbip_doc.render import render_document

FIXTURE = Path(__file__).parent / "fixtures" / "sample_pbip"


@pytest.fixture(scope="module")
def project():
    return load_project(FIXTURE)


@pytest.fixture(scope="module")
def md(project):
    return render_document(project)


class TestSemanticModelSection:
    def test_mermaid_er_diagram(self, md):
        assert "```mermaid" in md
        assert "erDiagram" in md
        # 多対一のカーディナリティ記法
        assert "}o--||" in md

    def test_inactive_relationship_is_annotated(self, md):
        assert "非アクティブ" in md

    def test_measures_with_dax(self, md):
        assert "COUNTROWS(fact_sales)" in md
        assert "売上比率" in md

    def test_column_display_settings(self, md):
        assert "ImageUrl" in md
        assert "sort_order" in md


class TestParameters:
    def test_parameter_section(self, md):
        assert "パラメーター" in md
        assert "DataPath" in md
        assert "C:\\data" in md

    def test_partition_uses_parameter(self, md):
        assert 'DataPath & "\\fact_sales.csv"' in md


class TestReportSection:
    def test_page_and_visual_inventory(self, md):
        assert "サンプルページ" in md
        # visualType の日本語対応表(頻出分)
        assert "テーブル(新)" in md
        assert "スライサー" in md

    def test_wireframe(self, md):
        assert "ワイヤーフレーム" in md
        assert "+--" in md  # ASCII 罫線ボックス
        assert "v1" in md

    def test_dependency_matrix(self, md):
        assert "✓" in md
        assert "fact_sales.売上件数" in md

    def test_filter_condition_rendered(self, md):
        assert "IN {Gadget, Sprocket}" in md


class TestSavedState:
    def test_saved_state_excluded_by_default(self, md):
        assert "Widget" not in md

    def test_saved_state_included_with_flag(self, project):
        md_with_state = render_document(project, include_state=True)
        assert "IN {Widget}" in md_with_state
