"""Helper utilities and Pandas configuration for Gaming Behavior and Productivity Analytics."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "backend" / "data"
RAW_DATA_PATH = DATA_DIR / "raw_data.csv"
CLEANED_DATA_PATH = DATA_DIR / "cleaned_data.csv"
CHARTS_OUTPUT_DIR = PROJECT_ROOT / "backend" / "visualization" / "output"

EXPECTED_COLUMNS = [
    "User_ID",
    "Age",
    "Gender",
    "Occupation",
    "Game_Type",
    "Daily_Gaming_Hours",
    "Weekly_Gaming_Hours",
    "Primary_Gaming_Time",
    "Sleep_Hours",
    "Stress_Level",
    "Focus_Level",
    "Academic_or_Work_Score",
    "Productivity_Level",
    "Performance_Impact",
]

# 8 numeric columns + 6 non-numeric columns = 14 total columns
NUMERIC_COLUMNS = [
    "Age",
    "Daily_Gaming_Hours",
    "Weekly_Gaming_Hours",
    "Sleep_Hours",
    "Stress_Level",
    "Focus_Level",
    "Academic_or_Work_Score",
    "Productivity_Level",
]

CATEGORICAL_COLUMNS = [
    "User_ID",
    "Gender",
    "Occupation",
    "Game_Type",
    "Primary_Gaming_Time",
    "Performance_Impact",
]


def configure_pandas() -> None:
    """Configure Pandas display options for inspection."""
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.width", 140)
    pd.set_option("display.precision", 2)


def ensure_directory(path: Path) -> Path:
    """Create directory if missing and return the Path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_dataset(csv_path: Path | str = CLEANED_DATA_PATH, nrows: int | None = None) -> pd.DataFrame:
    """Load CSV into a Pandas DataFrame, optionally limiting to the first nrows rows."""
    configure_pandas()
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return pd.read_csv(path, nrows=nrows)


def classify_gaming_bracket(daily_hours: float) -> str:
    """Categorize daily gaming hours into Light, Moderate, or Heavy brackets."""
    if pd.isna(daily_hours):
        return "Unknown"
    if daily_hours <= 2.0:
        return "Light (<=2h/day)"
    if daily_hours <= 4.0:
        return "Moderate (2-4h/day)"
    return "Heavy (>4h/day)"


def classify_sleep_bracket(sleep_hours: float) -> str:
    """Categorize nightly sleep duration into Insufficient, Borderline, or Healthy."""
    if pd.isna(sleep_hours):
        return "Unknown"
    if sleep_hours < 6.0:
        return "Insufficient (<6h)"
    if sleep_hours < 7.0:
        return "Borderline (6-7h)"
    return "Healthy (>=7h)"


def to_python_primitives(obj: Any) -> Any:
    """Recursively convert NumPy/Pandas scalars into JSON-serializable Python primitives."""
    if isinstance(obj, dict):
        return {str(k): to_python_primitives(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [to_python_primitives(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        val = float(obj)
        return None if np.isnan(val) else round(val, 4)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if pd.isna(obj):
        return None
    return obj
