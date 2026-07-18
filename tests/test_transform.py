"""TEST_SPEC.md: T-WKT / T-ERA / T-DUP のテストコード化。

ループ L1〜L3 の Red ステージ成果物。ネットワーク非依存。
"""

import logging
from pathlib import Path

import pandas as pd
import pytest

from shiro_lens import transform

ERA_MASTER = Path(__file__).resolve().parents[1] / "data" / "reference" / "era_master.csv"


@pytest.fixture(scope="module")
def era_master() -> pd.DataFrame:
    return transform.load_era_master(ERA_MASTER)


class TestParseWktPoint:
    def test_t_wkt_01_normal(self):
        """T-WKT-01: 正常系。順序は (lon, lat)。"""
        assert transform.parse_wkt_point("Point(139.75 35.68)") == (139.75, 35.68)

    def test_t_wkt_02_empty_and_none(self):
        """T-WKT-02: 空文字 / None は (None, None)。"""
        assert transform.parse_wkt_point("") == (None, None)
        assert transform.parse_wkt_point(None) == (None, None)

    def test_t_wkt_03_uppercase(self):
        """T-WKT-03: 大文字 POINT も受理する。"""
        assert transform.parse_wkt_point("POINT(139.75 35.68)") == (139.75, 35.68)

    def test_t_wkt_04_malformed(self):
        """T-WKT-04: 不正形式は (None, None)、例外を投げない(F-03)。"""
        assert transform.parse_wkt_point("Point(abc def)") == (None, None)

    def test_f_03_malformed_logs_warning(self, caplog):
        """F-03: 分解不能な値は警告ログを出す。"""
        with caplog.at_level(logging.WARNING, logger="shiro_lens.transform"):
            transform.parse_wkt_point("Point(abc def)")
        assert any("Point(abc def)" in r.message for r in caplog.records)

    def test_t_wkt_05_nan_input(self, caplog):
        """T-WKT-05: pandas 由来の NaN(float)は欠損として (None, None)、警告なし。

        座標が OPTIONAL のため実データでは coord 列に NaN が混入する。
        """
        with caplog.at_level(logging.WARNING, logger="shiro_lens.transform"):
            assert transform.parse_wkt_point(float("nan")) == (None, None)
        assert not caplog.records

    def test_f_03_missing_value_no_warning(self, caplog):
        """F-03 補足: 値なし(None/空)は欠損として扱い警告は出さない。"""
        with caplog.at_level(logging.WARNING, logger="shiro_lens.transform"):
            transform.parse_wkt_point(None)
            transform.parse_wkt_point("")
        assert not caplog.records


class TestAssignEra:
    def test_t_era_01_boundary_edo(self, era_master):
        """T-ERA-01: 境界年 1603 は新時代側(江戸)に落ちる。半開区間の検証。"""
        assert transform.assign_era("+1603-01-01T00:00:00Z", 9, era_master) == 7

    def test_t_era_02_azuchi_momoyama(self, era_master):
        """T-ERA-02: 1602 は安土桃山。"""
        assert transform.assign_era("+1602-01-01T00:00:00Z", 9, era_master) == 6

    def test_t_era_03_asuka_start(self, era_master):
        """T-ERA-03: 開始境界 592 は飛鳥。"""
        assert transform.assign_era("+0592-01-01T00:00:00Z", 9, era_master) == 1

    def test_t_era_04_century_precision(self, era_master):
        """T-ERA-04: 世紀精度(7)は時代不詳へ逃がす(F-05)。"""
        assert transform.assign_era("+1601-01-01T00:00:00Z", 7, era_master) == 0

    def test_t_era_05_null(self, era_master):
        """T-ERA-05: 入力 None は時代不詳。"""
        assert transform.assign_era(None, None, era_master) == 0

    def test_t_era_06_meiji_boundary(self, era_master):
        """T-ERA-06: 1868 は明治以降。"""
        assert transform.assign_era("+1868-01-01T00:00:00Z", 9, era_master) == 8

    def test_t_era_07_future(self, era_master):
        """T-ERA-07: 2100 も明治以降(end_year=9999)。"""
        assert transform.assign_era("+2100-01-01T00:00:00Z", 9, era_master) == 8


class TestDedupeByQid:
    def test_t_dup_01_designation_priority(self):
        """T-DUP-01: 国宝/重文の 2 行 → 1 行・国宝が代表値。"""
        df = pd.DataFrame(
            {
                "qid": ["Q1", "Q1"],
                "name": ["姫路城", "姫路城"],
                "designation_label": ["重要文化財", "国宝"],
            }
        )
        out = transform.dedupe_by_qid(df)
        assert len(out) == 1
        assert out.iloc[0]["designation_label"] == "国宝"

    def test_t_dup_02_non_null_first(self):
        """T-DUP-02: pref が null / 東京都 → 東京都を採用。"""
        df = pd.DataFrame(
            {
                "qid": ["Q2", "Q2"],
                "name": ["江戸城", "江戸城"],
                "designation_label": [None, None],
                "pref_name": [None, "東京都"],
            }
        )
        out = transform.dedupe_by_qid(df)
        assert len(out) == 1
        assert out.iloc[0]["pref_name"] == "東京都"

    def test_t_dup_03_no_duplicates(self):
        """T-DUP-03: 重複なし 3 QID はそのまま 3 行。"""
        df = pd.DataFrame(
            {
                "qid": ["Q1", "Q2", "Q3"],
                "name": ["a", "b", "c"],
                "designation_label": [None, None, None],
            }
        )
        assert len(transform.dedupe_by_qid(df)) == 3


class TestDesignationToKey:
    def test_mapping(self):
        assert transform.designation_to_key("国宝") == 1
        assert transform.designation_to_key("重要文化財") == 2
        assert transform.designation_to_key(None) == 9
        assert transform.designation_to_key("県指定") == 9
