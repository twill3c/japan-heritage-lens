"""CLI エンドツーエンドのテスト(T-PD-CLI)。"""

import json
from pathlib import Path

import pytest

from pbip_doc.cli import main
from pbip_doc.inject import BEGIN_MARKER, END_MARKER

FIXTURE = Path(__file__).parent / "fixtures" / "sample_pbip"
REPO_PBIP = Path(__file__).resolve().parents[3] / "pbip"


def test_generates_markdown(tmp_path):
    out = tmp_path / "design.md"
    assert main([str(FIXTURE), "-o", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert BEGIN_MARKER in text
    assert END_MARKER in text
    assert "fact_sales" in text
    assert "サンプルページ" in text


def test_rerun_preserves_handwritten_sections(tmp_path):
    out = tmp_path / "design.md"
    main([str(FIXTURE), "-o", str(out)])
    text = out.read_text(encoding="utf-8")
    out.write_text(text + "\n## 手書き設計判断\n\n自然キー結合の理由。\n", encoding="utf-8")
    assert main([str(FIXTURE), "-o", str(out)]) == 0
    after = out.read_text(encoding="utf-8")
    assert "手書き設計判断" in after
    assert "自然キー結合の理由。" in after


def test_json_output(tmp_path):
    out = tmp_path / "design.md"
    json_out = tmp_path / "model.json"
    assert main([str(FIXTURE), "-o", str(out), "--json", str(json_out)]) == 0
    data = json.loads(json_out.read_text(encoding="utf-8"))
    tables = {t["name"] for m in data["semantic_models"] for t in m["tables"]}
    assert {"fact_sales", "dim_product"} <= tables
    assert data["reports"][0]["pages"][0]["display_name"] == "サンプルページ"


def test_missing_pbip_root_fails(tmp_path):
    assert main([str(tmp_path / "nonexistent"), "-o", str(tmp_path / "x.md")]) != 0


def test_folder_without_pbip_artifacts_fails(tmp_path):
    assert main([str(tmp_path), "-o", str(tmp_path / "x.md")]) != 0


@pytest.mark.skipif(not REPO_PBIP.exists(), reason="リポジトリの実 pbip がない環境")
def test_smoke_on_real_pbip(tmp_path):
    out = tmp_path / "design.md"
    assert main([str(REPO_PBIP), "-o", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert "fact_cultural_property" in text
    assert "dim_era" in text
