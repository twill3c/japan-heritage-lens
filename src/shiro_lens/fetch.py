"""SPARQL 取得と Bronze 保存。ネットワーク境界はこのモジュールに閉じる。

ループ内での実取得は禁止(AGENTS.md ハーネス規約)。
人間が `python -m shiro_lens.pipeline fetch` で明示実行する。
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import requests

SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "shiro-lens/0.1 (personal Power BI training project)"
TIMEOUT_SEC = 60
MAX_RETRIES = 2


def run_sparql(query: str) -> dict:
    """SPARQL クエリを実行し JSON レスポンスを返す(リトライ 2 回)。"""
    last_err: Exception | None = None
    for _ in range(MAX_RETRIES + 1):
        try:
            resp = requests.get(
                SPARQL_ENDPOINT,
                params={"query": query, "format": "json"},
                headers={"User-Agent": USER_AGENT},
                timeout=TIMEOUT_SEC,
            )
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as err:  # noqa: PERF203
            last_err = err
    raise RuntimeError(f"SPARQL 取得に失敗しました: {last_err}") from last_err


def bronze_path(bronze_dir: str | Path, name: str, today: dt.date | None = None) -> Path:
    """Bronze 保存先パスを決める。同日重複時は連番付与(F-02)。上書き禁止。"""
    today = today or dt.date.today()
    stamp = today.strftime("%Y%m%d")
    bronze_dir = Path(bronze_dir)
    candidate = bronze_dir / f"{name}_{stamp}.json"
    seq = 2
    while candidate.exists():
        candidate = bronze_dir / f"{name}_{stamp}_{seq}.json"
        seq += 1
    return candidate


def save_bronze(payload: dict, bronze_dir: str | Path, name: str) -> Path:
    """SPARQL レスポンス原本を無加工で保存する(AGENTS.md 不変条件 1)。"""
    path = bronze_path(bronze_dir, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def fetch_and_save(query_file: str | Path, bronze_dir: str | Path) -> Path:
    """クエリファイル(.rq)を実行し Bronze に保存する。"""
    query_file = Path(query_file)
    query = query_file.read_text(encoding="utf-8")
    payload = run_sparql(query)
    return save_bronze(payload, bronze_dir, query_file.stem)
