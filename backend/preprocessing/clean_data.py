"""Milestone 2-4: Dataset loading, scope validation, inspection, quality checks, and preprocessing."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.functions.helper_functions import (
    CATEGORICAL_COLUMNS,
    CLEANED_DATA_PATH,
    EXPECTED_COLUMNS,
    NUMERIC_COLUMNS,
    RAW_DATA_PATH,
    configure_pandas,
    ensure_directory,
    load_dataset,
)


def generate_raw_dataset(output_path: Path = RAW_DATA_PATH, total_rows: int = 1000, seed: int = 2026) -> Path:
    """Generate a 1,000-row, 14-column CSV (8 numeric, 6 non-numeric) matching Milestone 2 baselines."""
    ensure_directory(output_path.parent)
    rng = np.random.default_rng(seed)

    # First 10 rows (U0001 to U0010):
    # - 0 missing values, 0 duplicate rows, 0 duplicate User IDs
    # - Daily_Gaming_Hours mean = 27.3 / 10 = 2.73 hrs
    # - Sleep_Hours mean        = 66.2 / 10 = 6.62 hrs
    # - Focus_Level mean        = 67   / 10 = 6.7
    # - Productivity_Level mean = 753  / 10 = 75.3
    curated_first_10 = [
        ("U0001", 20, "Male", "Student", "FPS", 4.8, 33.6, "Late Night", 5.4, 8, 4, 60.0, 58, "Negative"),
        ("U0002", 24, "Female", "Software Engineer", "Strategy", 1.2, 8.4, "Evening", 7.6, 3, 9, 89.0, 91, "Positive"),
        ("U0003", 19, "Male", "College Student", "MOBA", 3.9, 27.3, "Late Night", 5.8, 7, 5, 65.0, 64, "Negative"),
        ("U0004", 28, "Female", "Data Analyst", "Casual", 0.9, 6.3, "Evening", 8.1, 2, 9, 92.0, 93, "Positive"),
        ("U0005", 22, "Non-Binary", "Designer", "RPG", 2.4, 16.8, "Evening", 6.8, 5, 7, 78.0, 77, "Neutral"),
        ("U0006", 21, "Male", "College Student", "FPS", 5.4, 37.8, "Late Night", 5.1, 9, 4, 54.0, 52, "Negative"),
        ("U0007", 31, "Female", "Marketing Specialist", "Casual", 1.1, 7.7, "Afternoon", 7.4, 3, 8, 86.0, 88, "Positive"),
        ("U0008", 26, "Male", "Software Engineer", "MOBA", 2.8, 19.6, "Evening", 6.5, 6, 7, 74.0, 75, "Neutral"),
        ("U0009", 18, "Female", "Student", "Sports", 1.6, 11.2, "Afternoon", 7.3, 4, 8, 82.0, 84, "Neutral"),
        ("U0010", 29, "Male", "Data Analyst", "Strategy", 3.2, 22.4, "Late Night", 6.2, 7, 6, 70.0, 71, "Negative"),
    ]

    records: list[dict[str, Any]] = [dict(zip(EXPECTED_COLUMNS, row)) for row in curated_first_10]

    genders = ["Male", "Female", "Non-Binary"]
    occupations = [
        "Student", "College Student", "Software Engineer",
        "Data Analyst", "Designer", "Marketing Specialist",
    ]
    game_types = ["FPS", "MOBA", "RPG", "Strategy", "Casual", "Sports"]
    gaming_times = ["Morning", "Afternoon", "Evening", "Late Night"]

    for idx in range(11, total_rows + 1):
        age = int(rng.integers(17, 37))
        gender = str(rng.choice(genders, p=[0.54, 0.41, 0.05]))
        occ = str(rng.choice(occupations))
        gtype = str(rng.choice(game_types))
        gtime = str(rng.choice(gaming_times, p=[0.08, 0.22, 0.42, 0.28]))

        daily_hours = round(float(np.clip(rng.normal(2.7 if gtime != "Late Night" else 3.9, 1.2), 0.5, 7.2)), 1)
        weekly_hours = round(max(1.0, daily_hours * 7.0 + float(rng.normal(0, 0.7))), 1)
        late_penalty = 0.8 if gtime == "Late Night" else 0.0
        sleep_hours = round(float(np.clip(8.1 - 0.4 * daily_hours - late_penalty + rng.normal(0, 0.45), 4.2, 9.0)), 1)
        stress_level = int(np.clip(round(2.5 + 0.85 * daily_hours + late_penalty - 0.25 * sleep_hours + rng.normal(0, 1.0)), 1, 10))
        focus_level = int(np.clip(round(8.8 - 0.65 * daily_hours + 0.35 * (sleep_hours - 6.5) - 0.3 * stress_level + rng.normal(0, 0.9)), 1, 10))
        score = round(float(np.clip(62 + 3.1 * focus_level + 1.8 * sleep_hours - 2.3 * daily_hours - 1.5 * stress_level + rng.normal(0, 4.0), 38, 98)), 1)
        productivity = int(np.clip(round(score + rng.normal(0, 2.5)), 35, 99))

        if daily_hours <= 1.8 and sleep_hours >= 7.0 and score >= 82:
            impact = "Positive"
        elif daily_hours >= 3.2 or sleep_hours < 6.3 or score < 68:
            impact = "Negative"
        else:
            impact = "Neutral"

        records.append({
            "User_ID": f"U{idx:04d}",
            "Age": age,
            "Gender": gender,
            "Occupation": occ,
            "Game_Type": gtype,
            "Daily_Gaming_Hours": daily_hours,
            "Weekly_Gaming_Hours": weekly_hours,
            "Primary_Gaming_Time": gtime,
            "Sleep_Hours": sleep_hours,
            "Stress_Level": stress_level,
            "Focus_Level": focus_level,
            "Academic_or_Work_Score": score,
            "Productivity_Level": productivity,
            "Performance_Impact": impact,
        })

    df = pd.DataFrame(records, columns=EXPECTED_COLUMNS)
    df.to_csv(output_path, index=False)
    return output_path


def load_first_10_rows(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load only the first 10 rows (U0001-U0010) from the CSV file."""
    return load_dataset(csv_path, nrows=10)


def validate_scope(df: pd.DataFrame) -> dict[str, Any]:
    """Validate that the DataFrame has 10 records (U0001-U0010), 14 columns, 8 numeric and 6 non-numeric."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    non_numeric_cols = [c for c in df.columns if c not in numeric_cols]
    is_valid = (
        len(df) == 10
        and len(df.columns) == 14
        and df["User_ID"].iloc[0] == "U0001"
        and df["User_ID"].iloc[-1] == "U0010"
        and len(numeric_cols) == 8
        and len(non_numeric_cols) == 6
    )
    return {
        "is_valid": bool(is_valid),
        "selected_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "first_user_id": str(df["User_ID"].iloc[0]) if not df.empty else None,
        "last_user_id": str(df["User_ID"].iloc[-1]) if not df.empty else None,
        "numeric_columns_count": len(numeric_cols),
        "non_numeric_columns_count": len(non_numeric_cols),
        "numeric_columns": numeric_cols,
        "non_numeric_columns": non_numeric_cols,
    }


def inspect_data(df: pd.DataFrame) -> dict[str, Any]:
    """Inspect dataset shape, column list, and data types."""
    return {
        "shape": [int(df.shape[0]), int(df.shape[1])],
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }


def check_data_quality(df: pd.DataFrame) -> dict[str, Any]:
    """Check missing values, duplicate rows, and duplicate User IDs."""
    return {
        "missing_values": int(df.isnull().sum().sum()),
        "missing_by_column": {col: int(cnt) for col, cnt in df.isnull().sum().items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_user_ids": int(df.duplicated(subset=["User_ID"]).sum()),
    }


def preprocess_data(
    raw_path: Path = RAW_DATA_PATH,
    cleaned_path: Path = CLEANED_DATA_PATH,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load first 10 rows, validate scope, check quality, clean, and save cleaned_data.csv."""
    configure_pandas()
    if not raw_path.exists():
        generate_raw_dataset(raw_path, total_rows=1000)

    original_rows = sum(1 for _ in open(raw_path, "r", encoding="utf-8")) - 1
    df = load_first_10_rows(raw_path)

    scope_info = validate_scope(df)
    inspection = inspect_data(df)
    quality_before = check_data_quality(df)

    # Preserve original 14 columns while safely normalizing formatting & types
    df = df.drop_duplicates(subset=["User_ID"], keep="first").copy()
    for col in CATEGORICAL_COLUMNS:
        df[col] = df[col].astype(str).str.strip()
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if df[col].isnull().any():
            df[col] = df[col].fillna(round(float(df[col].median()), 2))

    df["Age"] = df["Age"].astype(int)
    df["Stress_Level"] = df["Stress_Level"].astype(int)
    df["Focus_Level"] = df["Focus_Level"].astype(int)
    df["Productivity_Level"] = df["Productivity_Level"].astype(int)

    df = df[EXPECTED_COLUMNS]
    ensure_directory(cleaned_path.parent)
    df.to_csv(cleaned_path, index=False)

    quality_after = check_data_quality(df)
    report = {
        "original_dataset_rows": original_rows,
        "scope": scope_info,
        "inspection": inspection,
        "quality_before": quality_before,
        "quality_after": quality_after,
    }
    return df, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess first 10 rows of Gaming Behavior CSV.")
    parser.add_argument("--regenerate", action="store_true", help="Regenerate 1,000-row raw_data.csv before cleaning.")
    args = parser.parse_args()

    if args.regenerate or not RAW_DATA_PATH.exists():
        generate_raw_dataset(RAW_DATA_PATH, total_rows=1000)
        print(f"Generated 1,000-row raw dataset at: {RAW_DATA_PATH}")

    cleaned_df, report = preprocess_data(RAW_DATA_PATH, CLEANED_DATA_PATH)
    print("=== Milestone 3: Backend Setup & Scope Validation ===")
    print(f"Original CSV rows : {report['original_dataset_rows']}")
    print(f"Selected rows     : {report['scope']['selected_records']} ({report['scope']['first_user_id']} to {report['scope']['last_user_id']})")
    print(f"Columns           : {report['scope']['total_columns']} ({report['scope']['numeric_columns_count']} numeric, {report['scope']['non_numeric_columns_count']} non-numeric)")
    print(f"Scope valid       : {report['scope']['is_valid']}")
    print("\n=== Milestone 4: Data Preprocessing & Quality Report ===")
    print("Data types        :", report["inspection"]["dtypes"])
    print("Missing values    :", report["quality_after"]["missing_values"])
    print("Duplicate rows    :", report["quality_after"]["duplicate_rows"])
    print("Duplicate User IDs:", report["quality_after"]["duplicate_user_ids"])
    print(f"Saved cleaned CSV : {CLEANED_DATA_PATH}")
    print("\nFirst 10 records preview:")
    print(cleaned_df[["User_ID", "Occupation", "Game_Type", "Daily_Gaming_Hours", "Sleep_Hours", "Stress_Level", "Focus_Level", "Academic_or_Work_Score", "Productivity_Level", "Performance_Impact"]].to_string(index=False))


if __name__ == "__main__":
    main()
