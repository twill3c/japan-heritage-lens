"""マーカー区間注入のテスト(T-PD-INJ)。"""

import pytest

from pbip_doc.inject import BEGIN_MARKER, END_MARKER, inject


def test_creates_new_file_with_markers(tmp_path):
    target = tmp_path / "doc.md"
    inject(target, "生成コンテンツ")
    text = target.read_text(encoding="utf-8")
    assert BEGIN_MARKER in text
    assert END_MARKER in text
    assert "生成コンテンツ" in text
    assert text.index(BEGIN_MARKER) < text.index("生成コンテンツ") < text.index(END_MARKER)


def test_replaces_only_between_markers(tmp_path):
    target = tmp_path / "doc.md"
    target.write_text(
        f"# 手書きタイトル\n\n手書き前文\n\n{BEGIN_MARKER}\n旧コンテンツ\n{END_MARKER}\n\n手書き後文\n",
        encoding="utf-8",
    )
    inject(target, "新コンテンツ")
    text = target.read_text(encoding="utf-8")
    assert "手書き前文" in text
    assert "手書き後文" in text
    assert "新コンテンツ" in text
    assert "旧コンテンツ" not in text


def test_idempotent(tmp_path):
    target = tmp_path / "doc.md"
    inject(target, "コンテンツ")
    first = target.read_text(encoding="utf-8")
    inject(target, "コンテンツ")
    assert target.read_text(encoding="utf-8") == first


def test_missing_end_marker_raises(tmp_path):
    target = tmp_path / "doc.md"
    target.write_text(f"{BEGIN_MARKER}\nコンテンツ\n", encoding="utf-8")
    with pytest.raises(ValueError):
        inject(target, "新コンテンツ")


def test_existing_file_without_markers_raises(tmp_path):
    target = tmp_path / "doc.md"
    target.write_text("マーカーのない既存ファイル\n", encoding="utf-8")
    with pytest.raises(ValueError):
        inject(target, "新コンテンツ")
