"""パイプライン結線と CLI。

usage:
    python -m shiro_lens.pipeline fetch      # SPARQL 実取得 → Bronze(人間が明示実行)
    python -m shiro_lens.pipeline transform  # Bronze → Silver → Gold
    python -m shiro_lens.pipeline all
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from . import fetch, transform
from .schemas import (
    dim_designation_schema,
    dim_era_schema,
    dim_prefecture_schema,
    fact_cultural_property_schema,
)

ROOT = Path(__file__).resolve().parents[2]
QUERIES_DIR = ROOT / "queries"
BRONZE_DIR = ROOT / "data" / "bronze"
SILVER_DIR = ROOT / "data" / "silver"
GOLD_DIR = ROOT / "data" / "gold"
ERA_MASTER = ROOT / "data" / "reference" / "era_master.csv"
REGION_MASTER = ROOT / "data" / "reference" / "region_master.csv"


def bindings_to_df(payload: dict) -> pd.DataFrame:
    """SPARQL JSON の results.bindings をフラットな DataFrame へ。"""
    rows = []
    for b in payload.get("results", {}).get("bindings", []):
        rows.append({k: v.get("value") for k, v in b.items()})
    return pd.DataFrame(rows)


def transform_bronze_file(path: Path, era_master: pd.DataFrame) -> pd.DataFrame:
    """Bronze 1 ファイル → Silver 相当の整形済み DataFrame。"""
    payload = json.loads(path.read_text(encoding="utf-8"))
    df = bindings_to_df(payload)
    if df.empty:
        return df

    df["qid"] = df["item"].str.rsplit("/", n=1).str[-1]
    coords = df.get("coord", pd.Series([None] * len(df))).map(transform.parse_wkt_point)
    df["longitude"] = coords.map(lambda t: t[0])
    df["latitude"] = coords.map(lambda t: t[1])

    prec = pd.to_numeric(df.get("inceptionPrecision"), errors="coerce")
    df["era_key"] = [
        transform.assign_era(t, int(p) if pd.notna(p) else None, era_master)
        for t, p in zip(df.get("inception", pd.Series([None] * len(df))), prec)
    ]
    df["inception_year"] = df.get("inception", pd.Series([None] * len(df))).map(
        transform.extract_year
    )

    df = df.rename(
        columns={
            "itemLabel": "name",
            "prefLabel": "pref_name",
            "designationLabel": "designation_label",
            "image": "image_url",
        }
    )
    keep = [
        "qid", "name", "latitude", "longitude", "inception_year",
        "pref_name", "designation_label", "era_key", "image_url",
    ]
    for col in keep:
        if col not in df.columns:
            df[col] = None
    return transform.dedupe_by_qid(df[keep])


def build_gold(silver: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Silver → Gold スタースキーマ 4 テーブル。"""
    fact = silver.copy()
    fact["designation_key"] = fact["designation_label"].map(transform.designation_to_key)
    fact = fact.drop(columns=["designation_label"])

    dim_era = pd.read_csv(ERA_MASTER)
    region = pd.read_csv(REGION_MASTER)

    dim_pref = (
        fact[["pref_name"]].dropna().drop_duplicates()
        .merge(region, on="pref_name", how="left")
    )
    dim_pref["region"] = dim_pref["region"].fillna("不明")

    dim_designation = pd.DataFrame(
        {
            "designation_key": [1, 2, 9],
            "designation_name": ["国宝", "重要文化財", "指定なし/その他"],
            "sort_order": [1, 2, 9],
        }
    )
    return {
        "fact_cultural_property": fact,
        "dim_era": dim_era,
        "dim_designation": dim_designation,
        "dim_prefecture": dim_pref,
    }


def validate_and_write_gold(tables: dict[str, pd.DataFrame], gold_dir: Path) -> None:
    """pandera 検証 → CSV 出力。違反時は出力せず異常終了(F-07)。"""
    schemas = {
        "fact_cultural_property": fact_cultural_property_schema,
        "dim_era": dim_era_schema,
        "dim_designation": dim_designation_schema,
        "dim_prefecture": dim_prefecture_schema,
    }
    validated = {name: schemas[name].validate(df) for name, df in tables.items()}
    gold_dir.mkdir(parents=True, exist_ok=True)
    for name, df in validated.items():
        df.to_csv(gold_dir / f"{name}.csv", index=False, encoding="utf-8-sig")


def cmd_fetch() -> None:
    for rq in sorted(QUERIES_DIR.glob("*.rq")):
        path = fetch.fetch_and_save(rq, BRONZE_DIR)
        print(f"saved: {path}")


def cmd_transform() -> None:
    era_master = transform.load_era_master(ERA_MASTER)
    frames = [
        transform_bronze_file(p, era_master) for p in sorted(BRONZE_DIR.glob("*.json"))
    ]
    frames = [f for f in frames if not f.empty]
    if not frames:
        print("Bronze にデータがありません。先に fetch を実行してください。", file=sys.stderr)
        sys.exit(1)
    silver = transform.dedupe_by_qid(pd.concat(frames, ignore_index=True))
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    silver.to_parquet(SILVER_DIR / "cultural_property.parquet", index=False)
    validate_and_write_gold(build_gold(silver), GOLD_DIR)
    print(f"gold written: {GOLD_DIR}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="shiro-lens")
    parser.add_argument("command", choices=["fetch", "transform", "all"])
    args = parser.parse_args()
    if args.command in ("fetch", "all"):
        cmd_fetch()
    if args.command in ("transform", "all"):
        cmd_transform()


if __name__ == "__main__":
    main()
