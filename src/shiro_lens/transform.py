"""Silver 層変換の純関数群。

すべての関数はネットワーク・ファイルシステムに依存しない。
テストは TEST_SPEC.md の T-WKT / T-ERA / T-DUP に対応する。
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

WKT_POINT_RE = re.compile(r"point\(\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*\)", re.IGNORECASE)

# Wikidata timePrecision: 9 = 年精度。これ未満(世紀=7 等)は時代判定に使わない
YEAR_PRECISION = 9

ERA_UNKNOWN_KEY = 0

# 指定区分の優先度(小さいほど優先)。dedupe_by_qid の代表値選択に使用
DESIGNATION_PRIORITY = {"国宝": 1, "重要文化財": 2}
DESIGNATION_KEY = {"国宝": 1, "重要文化財": 2}
DESIGNATION_OTHER_KEY = 9


def parse_wkt_point(value: str | None) -> tuple[float | None, float | None]:
    """WKT 'Point(lon lat)' を (lon, lat) に分解する。

    T-WKT-01..04。分解不能な場合は (None, None) を返し例外は投げない(F-03)。
    """
    # 文字列以外(pandas 欠損の NaN 等)は欠損として扱う
    if not isinstance(value, str) or not value:
        return (None, None)
    m = WKT_POINT_RE.search(value)
    if not m:
        logger.warning("WKT を分解できません(両座標を null にします): %s", value)
        return (None, None)
    return (float(m.group(1)), float(m.group(2)))


def load_era_master(path: str | Path) -> pd.DataFrame:
    """era_master.csv を読み込む。ハードコード複製の禁止(AGENTS.md 不変条件 3)。"""
    df = pd.read_csv(path)
    required = {"era_key", "era_name", "start_year", "end_year", "sort_order"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"era_master.csv に必須列がありません: {missing}")
    return df


def extract_year(time_value: str | None) -> int | None:
    """Wikidata 時刻文字列 '1603-01-01T00:00:00Z' から年を抽出する。

    紀元前('-0100-...')は None を返す(本プロジェクトのスコープ外)。
    """
    if not time_value:
        return None
    m = re.match(r"^\+?(\d{1,4})-", str(time_value))
    if not m:
        return None
    return int(m.group(1))


def assign_era(
    time_value: str | None,
    precision: int | None,
    era_master: pd.DataFrame,
) -> int:
    """建造年から era_key を半開区間 [start_year, end_year) で判定する。

    T-ERA-01..07。
    - precision が年精度(9)未満または不明 → ERA_UNKNOWN_KEY(F-05)
    - 区間に該当なし → ERA_UNKNOWN_KEY
    """
    if precision is None or precision < YEAR_PRECISION:
        return ERA_UNKNOWN_KEY
    year = extract_year(time_value)
    if year is None:
        return ERA_UNKNOWN_KEY

    eras = era_master.dropna(subset=["start_year", "end_year"])
    hit = eras[(eras["start_year"] <= year) & (year < eras["end_year"])]
    if hit.empty:
        # 上限(9999)を超える等。明治以降に丸めず不詳へ逃がすかは SPEC 次第だが、
        # end_year=9999 の設計により通常ここには到達しない
        return ERA_UNKNOWN_KEY
    return int(hit.iloc[0]["era_key"])


def _pick_designation(values: pd.Series) -> str | None:
    """多値 designation から優先度規則で 1 値選ぶ(国宝 > 重文 > その他)。"""
    candidates = [v for v in values.dropna().unique()]
    if not candidates:
        return None
    return sorted(candidates, key=lambda v: DESIGNATION_PRIORITY.get(v, 99))[0]


def _first_non_null(values: pd.Series):
    non_null = values.dropna()
    return non_null.iloc[0] if len(non_null) else None


def dedupe_by_qid(df: pd.DataFrame) -> pd.DataFrame:
    """QID 単位で 1 行に集約する(T-DUP-01..03)。

    前提列: qid。集約規則:
    - designation_label: 優先度規則
    - その他の列: 非 null 優先で first
    """
    if "qid" not in df.columns:
        raise ValueError("dedupe_by_qid には qid 列が必要です")

    agg: dict = {}
    for col in df.columns:
        if col == "qid":
            continue
        if col == "designation_label":
            agg[col] = _pick_designation
        else:
            agg[col] = _first_non_null
    return df.groupby("qid", as_index=False).agg(agg)


def designation_to_key(label: str | None) -> int:
    """指定区分ラベルを designation_key に変換する(SPEC データ定義参照)。"""
    if label is None:
        return DESIGNATION_OTHER_KEY
    return DESIGNATION_KEY.get(label, DESIGNATION_OTHER_KEY)
