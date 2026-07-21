"""マーカー区間への生成コンテンツ注入。

手書きセクションと自動生成セクションを 1 ファイルに共存させるための仕組み。
マーカー区間の外は一切変更しない。
"""

from __future__ import annotations

from pathlib import Path

BEGIN_MARKER = "<!-- pbip-doc:begin -->"
END_MARKER = "<!-- pbip-doc:end -->"

_NEW_FILE_TEMPLATE = """# PBIP 設計書

{block}
"""


def inject(path: Path, content: str) -> None:
    """path のマーカー区間を content で置き換える。ファイルがなければ新規作成する。"""
    path = Path(path)
    block = f"{BEGIN_MARKER}\n{content.strip()}\n{END_MARKER}"
    if not path.exists():
        path.write_text(_NEW_FILE_TEMPLATE.format(block=block), encoding="utf-8")
        return
    text = path.read_text(encoding="utf-8")
    begin = text.find(BEGIN_MARKER)
    end = text.find(END_MARKER)
    if begin == -1 or end == -1 or end < begin:
        raise ValueError(
            f"マーカー({BEGIN_MARKER} / {END_MARKER})が見つからないため注入できない: {path}"
        )
    updated = text[:begin] + block + text[end + len(END_MARKER):]
    path.write_text(updated, encoding="utf-8")
