"""TEST_SPEC.md: T-SCH(pandera 契約)と T-E2E(フィクスチャ E2E)。"""

import json
from pathlib import Path

import pandas as pd
import pandera as pa
import pytest

from shiro_lens import pipeline, transform
from shiro_lens.schemas import fact_cultural_property_schema

FIXTURE = Path(__file__).parent / "fixtures" / "castles_sample.json"
ERA_MASTER = Path(__file__).resolve().parents[1] / "data" / "reference" / "era_master.csv"


def valid_fact() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "qid": ["Q188754"],
            "name": ["姫路城"],
            "latitude": [34.839],
            "longitude": [134.694],
            "inception_year": [1601],
            "pref_name": ["兵庫県"],
            "designation_key": [1],
            "era_key": [6],
            "image_url": [None],
        }
    )


class TestFactSchema:
    def test_t_sch_01_duplicate_qid(self):
        """T-SCH-01: QID 重複は SchemaError。"""
        df = pd.concat([valid_fact(), valid_fact()], ignore_index=True)
        with pytest.raises(pa.errors.SchemaError):
            fact_cultural_property_schema.validate(df)

    def test_t_sch_02_latitude_out_of_range(self):
        """T-SCH-02: 緯度 91.0 は SchemaError。"""
        df = valid_fact()
        df["latitude"] = 91.0
        with pytest.raises(pa.errors.SchemaError):
            fact_cultural_property_schema.validate(df)

    def test_t_sch_03_invalid_era_key(self):
        """T-SCH-03: dim_era に存在しない era_key は SchemaError。"""
        df = valid_fact()
        df["era_key"] = 42
        with pytest.raises(pa.errors.SchemaError):
            fact_cultural_property_schema.validate(df)

    def test_t_sch_04_valid(self):
        """T-SCH-04: 正常データは通過。"""
        fact_cultural_property_schema.validate(valid_fact())


class TestEndToEnd:
    def test_t_e2e_01_fixture_to_gold(self, tmp_path):
        """T-E2E-01: フィクスチャ入力で Gold 4 ファイルが生成され pandera を通過する。"""
        era_master = transform.load_era_master(ERA_MASTER)
        silver = pipeline.transform_bronze_file(FIXTURE, era_master)
        assert not silver.empty
        tables = pipeline.build_gold(silver)
        pipeline.validate_and_write_gold(tables, tmp_path)
        for name in [
            "fact_cultural_property",
            "dim_era",
            "dim_designation",
            "dim_prefecture",
        ]:
            assert (tmp_path / f"{name}.csv").exists()


class TestBronzeNaming:
    def test_f_02_sequence_on_same_day(self, tmp_path):
        """F-02: 同日再実行時は上書きせず連番付与。"""
        from shiro_lens import fetch
        import datetime as dt

        day = dt.date(2026, 7, 18)
        p1 = fetch.bronze_path(tmp_path, "castles", day)
        p1.write_text("{}", encoding="utf-8")
        p2 = fetch.bronze_path(tmp_path, "castles", day)
        assert p1.name == "castles_20260718.json"
        assert p2.name == "castles_20260718_2.json"
