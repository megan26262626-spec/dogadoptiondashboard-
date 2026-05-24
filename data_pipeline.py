"""
Data Pipeline for Dog Adoption Dashboard

This script reads Taiwan animal adoption data from a local JSON file,
filters dog records, cleans key fields, creates analytical features,
and outputs processed datasets for a Streamlit dashboard.

Input:
    data/TransService.json

Outputs:
    processed/processed_dog_adoption_data.csv
    processed/city_summary.csv
    processed/shelter_summary.csv
    processed/breed_summary.csv
    processed/pipeline_summary.txt
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

import pandas as pd


RAW_DATA_PATH = Path("data/TransService.json")
PROCESSED_DIR = Path("processed")
PROCESSED_DATA_PATH = PROCESSED_DIR / "processed_dog_adoption_data.csv"


def load_raw_json(file_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Extract: Load raw animal adoption JSON data into a DataFrame."""
    if not file_path.exists():
        raise FileNotFoundError(
            f"Cannot find {file_path}. Please put TransService.json under the data/ folder."
        )

    with open(file_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    if not isinstance(raw_data, list):
        raise ValueError("The JSON file should contain a list of animal records.")

    return pd.DataFrame(raw_data)


def clean_text(value) -> str:
    """Clean text values by handling missing values and extra spaces."""
    if pd.isna(value):
        return "Unknown"
    value = str(value).strip()
    return value if value else "Unknown"


def extract_city(address: str, place: str = "") -> str:
    """
    Extract city/county name from shelter address.
    Falls back to animal place if address is missing.
    """
    text = clean_text(address)
    fallback = clean_text(place)

    if text == "Unknown":
        text = fallback

    # Taiwan city/county names usually end with 縣 or 市.
    match = re.search(r"(.{2,3}[縣市])", text)
    if match:
        return match.group(1)

    return "Unknown"


def map_gender(value: str) -> str:
    mapping = {
        "M": "Male",
        "F": "Female",
        "N": "Unknown",
        "公": "Male",
        "母": "Female",
    }
    return mapping.get(clean_text(value), "Unknown")


def map_body_type(value: str) -> str:
    mapping = {
        "SMALL": "Small",
        "MEDIUM": "Medium",
        "BIG": "Large",
        "小型": "Small",
        "中型": "Medium",
        "大型": "Large",
    }
    return mapping.get(clean_text(value), "Unknown")


def map_age(value: str) -> str:
    mapping = {
        "CHILD": "Young",
        "ADULT": "Adult",
        "幼": "Young",
        "成": "Adult",
    }
    raw = clean_text(value)

    if raw in mapping:
        return mapping[raw]

    if "CHILD" in raw or "幼" in raw:
        return "Young"
    if "ADULT" in raw or "成" in raw:
        return "Adult"

    return "Unknown"


def map_yes_no_unknown(value: str) -> str:
    """
    Map T/F/N style fields to readable labels.
    T usually means yes/true, F means no/false, N means unknown/not sure.
    """
    mapping = {
        "T": "Yes",
        "F": "No",
        "N": "Unknown",
        "Y": "Yes",
    }
    return mapping.get(clean_text(value), "Unknown")


def parse_date(series: pd.Series) -> pd.Series:
    """Convert mixed date formats into datetime."""
    return pd.to_datetime(series.replace({"": pd.NA, "Unknown": pd.NA}), errors="coerce")


def classify_adoption_readiness(row: pd.Series, today: Optional[pd.Timestamp] = None) -> str:
    """
    Create an adoption readiness label based on status, open date, and remarks.

    Available:
        status is OPEN, open date is not in the future, and remarks do not clearly say unavailable.
    Not Yet Open:
        open date is in the future.
    Temporarily Unavailable:
        remarks mention 暫不開放 or similar.
    Unknown:
        insufficient date/status information.
    """
    if today is None:
        today = pd.Timestamp.today().normalize()

    status = clean_text(row.get("status", "Unknown"))
    open_date = row.get("open_date")
    remark = clean_text(row.get("remark", ""))

    unavailable_keywords = ["暫不開放", "通知飼主", "協尋飼主", "待協尋", "不開放"]
    if any(keyword in remark for keyword in unavailable_keywords):
        return "Temporarily Unavailable"

    if status != "OPEN":
        return "Closed or Unknown"

    if pd.notna(open_date):
        if open_date.normalize() > today:
            return "Not Yet Open"
        return "Available"

    return "Unknown"


def transform_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Transform: filter dog records, clean fields, and create analytical features."""
    df = raw_df.copy()

    # Replace empty strings with NA-like values for easier cleaning.
    df = df.replace("", pd.NA)

    # Keep only dogs for the dashboard topic.
    df = df[df["animal_kind"] == "狗"].copy()

    # Select and rename useful columns.
    selected_columns = [
        "animal_id",
        "animal_subid",
        "animal_area_pkid",
        "animal_shelter_pkid",
        "animal_place",
        "animal_kind",
        "animal_Variety",
        "animal_sex",
        "animal_bodytype",
        "animal_colour",
        "animal_age",
        "animal_sterilization",
        "animal_bacterin",
        "animal_foundplace",
        "animal_status",
        "animal_remark",
        "animal_opendate",
        "animal_closeddate",
        "animal_update",
        "animal_createtime",
        "shelter_name",
        "album_file",
        "cDate",
        "shelter_address",
        "shelter_tel",
    ]

    existing_columns = [col for col in selected_columns if col in df.columns]
    df = df[existing_columns].copy()

    rename_map = {
        "animal_id": "animal_id",
        "animal_subid": "shelter_animal_id",
        "animal_area_pkid": "area_id",
        "animal_shelter_pkid": "shelter_id",
        "animal_place": "animal_place",
        "animal_kind": "animal_type",
        "animal_Variety": "breed",
        "animal_sex": "gender_raw",
        "animal_bodytype": "body_type_raw",
        "animal_colour": "color",
        "animal_age": "age_raw",
        "animal_sterilization": "sterilization_raw",
        "animal_bacterin": "rabies_vaccine_raw",
        "animal_foundplace": "found_place",
        "animal_status": "status",
        "animal_remark": "remark",
        "animal_opendate": "open_date",
        "animal_closeddate": "closed_date",
        "animal_update": "updated_at",
        "animal_createtime": "created_at",
        "shelter_name": "shelter_name",
        "album_file": "image_url",
        "cDate": "data_date",
        "shelter_address": "shelter_address",
        "shelter_tel": "shelter_tel",
    }
    df = df.rename(columns=rename_map)

    # Text cleaning.
    text_columns = [
        "shelter_animal_id",
        "animal_place",
        "animal_type",
        "breed",
        "gender_raw",
        "body_type_raw",
        "color",
        "age_raw",
        "sterilization_raw",
        "rabies_vaccine_raw",
        "found_place",
        "status",
        "remark",
        "shelter_name",
        "image_url",
        "shelter_address",
        "shelter_tel",
    ]

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].apply(clean_text)

    # Standardize fields for analysis.
    df["breed"] = df["breed"].str.replace(r"\s+", "", regex=True)
    df["gender"] = df["gender_raw"].apply(map_gender)
    df["body_type"] = df["body_type_raw"].apply(map_body_type)
    df["age_group"] = df["age_raw"].apply(map_age)
    df["sterilization"] = df["sterilization_raw"].apply(map_yes_no_unknown)
    df["rabies_vaccine"] = df["rabies_vaccine_raw"].apply(map_yes_no_unknown)

    # Date conversion.
    for col in ["open_date", "closed_date", "updated_at", "created_at", "data_date"]:
        if col in df.columns:
            df[col] = parse_date(df[col])

    # Location-related features.
    df["city"] = df.apply(
        lambda row: extract_city(row.get("shelter_address", ""), row.get("animal_place", "")),
        axis=1,
    )

    # Image flag.
    df["has_image"] = df["image_url"].apply(
        lambda x: "Yes" if isinstance(x, str) and x.startswith("http") else "No"
    )

    # Adoption readiness.
    df["adoption_readiness"] = df.apply(classify_adoption_readiness, axis=1)

    # Time features for trend charts.
    df["created_year"] = df["created_at"].dt.year
    df["created_month"] = df["created_at"].dt.month
    df["created_year_month"] = df["created_at"].dt.to_period("M").astype(str)

    df["open_year"] = df["open_date"].dt.year
    df["open_month"] = df["open_date"].dt.month
    df["open_year_month"] = df["open_date"].dt.to_period("M").astype(str)

    # Days waiting since open date.
    today = pd.Timestamp.today().normalize()
    df["days_since_open"] = (today - df["open_date"]).dt.days
    df.loc[df["days_since_open"] < 0, "days_since_open"] = pd.NA

    # Remove duplicated animal IDs.
    if "animal_id" in df.columns:
        df = df.drop_duplicates(subset=["animal_id"], keep="last")

    # Sort newest records first.
    df = df.sort_values(by=["created_at", "animal_id"], ascending=[False, False])

    return df


def create_summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Create aggregated tables for faster dashboard loading."""
    city_summary = (
        df.groupby("city", dropna=False)
        .agg(
            dog_count=("animal_id", "count"),
            shelter_count=("shelter_name", "nunique"),
            breed_count=("breed", "nunique"),
            available_count=("adoption_readiness", lambda x: (x == "Available").sum()),
            with_image_count=("has_image", lambda x: (x == "Yes").sum()),
        )
        .reset_index()
        .sort_values("dog_count", ascending=False)
    )

    shelter_summary = (
        df.groupby(["city", "shelter_name"], dropna=False)
        .agg(
            dog_count=("animal_id", "count"),
            breed_count=("breed", "nunique"),
            available_count=("adoption_readiness", lambda x: (x == "Available").sum()),
            avg_days_since_open=("days_since_open", "mean"),
        )
        .reset_index()
        .sort_values("dog_count", ascending=False)
    )

    breed_summary = (
        df.groupby("breed", dropna=False)
        .agg(
            dog_count=("animal_id", "count"),
            city_count=("city", "nunique"),
            shelter_count=("shelter_name", "nunique"),
            available_count=("adoption_readiness", lambda x: (x == "Available").sum()),
        )
        .reset_index()
        .sort_values("dog_count", ascending=False)
    )

    return {
        "city_summary": city_summary,
        "shelter_summary": shelter_summary,
        "breed_summary": breed_summary,
    }


def run_pipeline(
    raw_data_path: Path = RAW_DATA_PATH,
    processed_dir: Path = PROCESSED_DIR,
) -> pd.DataFrame:
    """
    Full ETL pipeline:
    1. Extract raw JSON
    2. Transform and clean dog adoption records
    3. Load processed CSV and summary tables
    """
    processed_dir.mkdir(parents=True, exist_ok=True)

    raw_df = load_raw_json(raw_data_path)
    processed_df = transform_data(raw_df)

    processed_df.to_csv(
        processed_dir / "processed_dog_adoption_data.csv",
        index=False,
        encoding="utf-8-sig",
    )

    summary_tables = create_summary_tables(processed_df)
    for table_name, table_df in summary_tables.items():
        table_df.to_csv(processed_dir / f"{table_name}.csv", index=False, encoding="utf-8-sig")

    summary_text = f"""Dog Adoption Data Pipeline Summary
==================================

Raw records: {len(raw_df)}
Processed dog records: {len(processed_df)}
Cities: {processed_df['city'].nunique()}
Shelters: {processed_df['shelter_name'].nunique()}
Breeds: {processed_df['breed'].nunique()}
Available dogs: {(processed_df['adoption_readiness'] == 'Available').sum()}
Dogs with image: {(processed_df['has_image'] == 'Yes').sum()}

Output files:
- processed_dog_adoption_data.csv
- city_summary.csv
- shelter_summary.csv
- breed_summary.csv
"""
    with open(processed_dir / "pipeline_summary.txt", "w", encoding="utf-8") as file:
        file.write(summary_text)

    return processed_df


if __name__ == "__main__":
    df = run_pipeline()
    print(f"Pipeline completed. Processed {len(df)} dog adoption records.")
