"""pandera による DataFrame 契約(Silver / Gold 境界)。

TEST_SPEC.md の T-SCH に対応。Gold 出力前の検証は pipeline.py が必ず通す(F-07)。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Check, Column

_ERA_MASTER = Path(__file__).resolve().parents[2] / "data" / "reference" / "era_master.csv"

# era_master.csv から導出(ハードコード複製の禁止: AGENTS.md 不変条件 3)(T-SCH-03)
VALID_ERA_KEYS = pd.read_csv(_ERA_MASTER)["era_key"].astype(int).tolist()
VALID_DESIGNATION_KEYS = [1, 2, 9]

fact_cultural_property_schema = pa.DataFrameSchema(
    {
        "qid": Column(str, unique=True, nullable=False),  # T-SCH-01
        "name": Column(str, nullable=False),
        "latitude": Column(
            float, Check.in_range(-90.0, 90.0), nullable=True  # T-SCH-02
        ),
        "longitude": Column(float, Check.in_range(-180.0, 180.0), nullable=True),
        "inception_year": Column("Int64", nullable=True),
        "pref_name": Column(str, nullable=True),
        "designation_key": Column(int, Check.isin(VALID_DESIGNATION_KEYS)),
        "era_key": Column(int, Check.isin(VALID_ERA_KEYS)),
        "image_url": Column(str, nullable=True),
    },
    strict=True,
    coerce=True,
)

dim_era_schema = pa.DataFrameSchema(
    {
        "era_key": Column(int, unique=True),
        "era_name": Column(str),
        "start_year": Column("Int64", nullable=True),
        "end_year": Column("Int64", nullable=True),
        "sort_order": Column(int),
    },
    strict=True,
    coerce=True,
)

dim_designation_schema = pa.DataFrameSchema(
    {
        "designation_key": Column(int, unique=True, checks=Check.isin(VALID_DESIGNATION_KEYS)),
        "designation_name": Column(str),
        "sort_order": Column(int),
    },
    strict=True,
    coerce=True,
)

dim_prefecture_schema = pa.DataFrameSchema(
    {
        "pref_name": Column(str, unique=True),
        "region": Column(str),
    },
    strict=True,
    coerce=True,
)
