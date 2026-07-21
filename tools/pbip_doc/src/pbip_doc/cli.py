"""pbip_doc の CLI。

使い方:
    python -m pbip_doc <PBIPルート> -o docs/DESIGN_PBIP.md [--json model.json] [--include-state]
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

from .inject import inject
from .project import load_project
from .render import render_document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pbip_doc",
        description="PBIP(TMDL + PBIR)から Markdown 設計書を生成する。",
    )
    parser.add_argument("root", help="*.SemanticModel / *.Report を含む PBIP ルートフォルダー")
    parser.add_argument(
        "-o",
        "--output",
        help="出力先 Markdown。マーカー区間のみ更新する(省略時は標準出力)",
    )
    parser.add_argument("--json", dest="json_path", help="中間モデルを JSON でも出力する")
    parser.add_argument(
        "--include-state",
        action="store_true",
        help="保存時のスライサー選択状態など、設計ではない状態も含める",
    )
    args = parser.parse_args(argv)

    try:
        project = load_project(Path(args.root))
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    markdown = render_document(project, include_state=args.include_state)

    if args.json_path:
        Path(args.json_path).write_text(
            json.dumps(dataclasses.asdict(project), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if args.output:
        try:
            inject(Path(args.output), markdown)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    else:
        print(markdown)
    return 0
