"""Milestone 2 & 5: Python and Pandas analytical functions for U0001-U0010."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.functions.helper_functions import (
    CATEGORICAL_COLUMNS,
    CLEANED_DATA_PATH,
    NUMERIC_COLUMNS,
    classify_gaming_bracket,
    classify_sleep_bracket,
    load_dataset,
    to_python_primitives,
)


def filter_dataset(
    df: pd.DataFrame,
    occupation: str | None = None,
    game_type: str | None = None,
    gaming_time: str | None = None,
    impact: str | None = None,
) -> pd.DataFrame:
    """Filter the cleaned 10-row dataset by optional categorical dimensions."""
    filtered = df.copy()
    if occupation and occupation != "All":
        filtered = filtered[filtered["Occupation"] == occupation]
    if game_type and game_type != "All":
        filtered = filtered[filtered["Game_Type"] == game_type]
    if gaming_time and gaming_time != "All":
        filtered = filtered[filtered["Primary_Gaming_Time"] == gaming_time]
    if impact and impact != "All":
        filtered = filtered[filtered["Performance_Impact"] == impact]
    return filtered


def get_filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    """Return sorted filter dropdown options."""
    return {
        "occupations": sorted(df["Occupation"].dropna().unique().tolist()),
        "game_types": sorted(df["Game_Type"].dropna().unique().tolist()),
        "gaming_times": sorted(df["Primary_Gaming_Time"].dropna().unique().tolist()),
        "performance_impacts": sorted(df["Performance_Impact"].dropna().unique().tolist()),
    }


def get_overview_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute baseline KPI metrics matching Milestone 2 initial findings."""
    if df.empty:
        return {
            "selected_records": 0,
            "avg_daily_gaming_hours": 0.0,
            "avg_weekly_gaming_hours": 0.0,
            "avg_sleep_hours": 0.0,
            "avg_stress_level": 0.0,
            "avg_focus_level": 0.0,
            "avg_score": 0.0,
            "avg_productivity": 0.0,
        }

    return to_python_primitives({
        "selected_records": int(len(df)),
        "avg_daily_gaming_hours": round(float(df["Daily_Gaming_Hours"].mean()), 2),
        "avg_weekly_gaming_hours": round(float(df["Weekly_Gaming_Hours"].mean()), 1),
        "avg_sleep_hours": round(float(df["Sleep_Hours"].mean()), 2),
        "avg_stress_level": round(float(df["Stress_Level"].mean()), 1),
        "avg_focus_level": round(float(df["Focus_Level"].mean()), 1),
        "avg_score": round(float(df["Academic_or_Work_Score"].mean()), 1),
        "avg_productivity": round(float(df["Productivity_Level"].mean()), 1),
    })


def calculate_numeric_summary(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Calculate count, mean, median, std, min, and max for all 8 numeric columns."""
    if df.empty:
        return []
    rows = []
    for col in NUMERIC_COLUMNS:
        series = df[col].dropna()
        rows.append({
            "metric": col,
            "count": int(series.count()),
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "std": round(float(series.std(ddof=1)) if len(series) > 1 else 0.0, 2),
            "min": round(float(series.min()), 2),
            "max": round(float(series.max()), 2),
        })
    return to_python_primitives(rows)


def calculate_category_counts(df: pd.DataFrame) -> dict[str, list[dict[str, Any]]]:
    """Calculate frequency counts for non-numeric categorical columns."""
    if df.empty:
        return {}
    result: dict[str, list[dict[str, Any]]] = {}
    for col in CATEGORICAL_COLUMNS:
        if col == "User_ID":
            continue
        counts = df[col].value_counts().reset_index()
        counts.columns = ["category", "count"]
        result[col] = counts.to_dict(orient="records")
    return to_python_primitives(result)


def get_gaming_rankings(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Rank users from most to least daily gaming hours."""
    if df.empty:
        return []
    ranked = df.sort_values("Daily_Gaming_Hours", ascending=False).copy()
    ranked["Rank"] = range(1, len(ranked) + 1)
    cols = [
        "Rank", "User_ID", "Occupation", "Game_Type", "Daily_Gaming_Hours",
        "Sleep_Hours", "Focus_Level", "Academic_or_Work_Score",
        "Productivity_Level", "Performance_Impact",
    ]
    return to_python_primitives(ranked[cols].to_dict(orient="records"))


def analyze_relationship(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze associations between gaming hours, sleep, stress, focus, score, and productivity."""
    if df.empty:
        return {"by_gaming_bracket": [], "by_sleep_bracket": [], "by_impact": [], "correlations": []}

    temp = df.copy()
    temp["Gaming_Bracket"] = temp["Daily_Gaming_Hours"].apply(classify_gaming_bracket)
    temp["Sleep_Bracket"] = temp["Sleep_Hours"].apply(classify_sleep_bracket)

    g_order = ["Light (<=2h/day)", "Moderate (2-4h/day)", "Heavy (>4h/day)"]
    by_gaming = (
        temp.groupby("Gaming_Bracket", as_index=False)
        .agg(
            users=("User_ID", "count"),
            avg_daily_hours=("Daily_Gaming_Hours", lambda s: round(float(s.mean()), 2)),
            avg_sleep=("Sleep_Hours", lambda s: round(float(s.mean()), 2)),
            avg_stress=("Stress_Level", lambda s: round(float(s.mean()), 1)),
            avg_focus=("Focus_Level", lambda s: round(float(s.mean()), 1)),
            avg_score=("Academic_or_Work_Score", lambda s: round(float(s.mean()), 1)),
            avg_productivity=("Productivity_Level", lambda s: round(float(s.mean()), 1)),
        )
    )
    by_gaming["_o"] = by_gaming["Gaming_Bracket"].map(lambda x: g_order.index(x) if x in g_order else 99)
    by_gaming = by_gaming.sort_values("_o").drop(columns=["_o"])

    s_order = ["Insufficient (<6h)", "Borderline (6-7h)", "Healthy (>=7h)"]
    by_sleep = (
        temp.groupby("Sleep_Bracket", as_index=False)
        .agg(
            users=("User_ID", "count"),
            avg_sleep=("Sleep_Hours", lambda s: round(float(s.mean()), 2)),
            avg_gaming_hours=("Daily_Gaming_Hours", lambda s: round(float(s.mean()), 2)),
            avg_stress=("Stress_Level", lambda s: round(float(s.mean()), 1)),
            avg_focus=("Focus_Level", lambda s: round(float(s.mean()), 1)),
            avg_score=("Academic_or_Work_Score", lambda s: round(float(s.mean()), 1)),
            avg_productivity=("Productivity_Level", lambda s: round(float(s.mean()), 1)),
        )
    )
    by_sleep["_o"] = by_sleep["Sleep_Bracket"].map(lambda x: s_order.index(x) if x in s_order else 99)
    by_sleep = by_sleep.sort_values("_o").drop(columns=["_o"])

    i_order = ["Positive", "Neutral", "Negative"]
    by_impact = (
        temp.groupby("Performance_Impact", as_index=False)
        .agg(
            users=("User_ID", "count"),
            avg_daily_gaming=("Daily_Gaming_Hours", lambda s: round(float(s.mean()), 2)),
            avg_sleep=("Sleep_Hours", lambda s: round(float(s.mean()), 2)),
            avg_score=("Academic_or_Work_Score", lambda s: round(float(s.mean()), 1)),
            avg_productivity=("Productivity_Level", lambda s: round(float(s.mean()), 1)),
        )
    )
    by_impact["_o"] = by_impact["Performance_Impact"].map(lambda x: i_order.index(x) if x in i_order else 99)
    by_impact = by_impact.sort_values("_o").drop(columns=["_o"])

    cols = [
        "Daily_Gaming_Hours", "Sleep_Hours", "Stress_Level",
        "Focus_Level", "Academic_or_Work_Score", "Productivity_Level",
    ]
    correlations: list[dict[str, Any]] = []
    if len(df) >= 3:
        corr = df[cols].corr().round(3)
        pairs = [
            ("Daily_Gaming_Hours", "Sleep_Hours", "Observed negative association between daily gaming time and sleep hours in U0001-U0010."),
            ("Daily_Gaming_Hours", "Academic_or_Work_Score", "Observed negative association between daily gaming time and performance scores in U0001-U0010."),
            ("Daily_Gaming_Hours", "Productivity_Level", "Observed negative association between daily gaming time and productivity scores in U0001-U0010."),
            ("Daily_Gaming_Hours", "Stress_Level", "Observed positive association between daily gaming time and stress level in U0001-U0010."),
            ("Sleep_Hours", "Focus_Level", "Observed positive association between sleep duration and focus score in U0001-U0010."),
            ("Focus_Level", "Academic_or_Work_Score", "Observed positive association between focus score and academic/work score in U0001-U0010."),
        ]
        for c1, c2, desc in pairs:
            val = float(corr.loc[c1, c2])
            correlations.append({
                "pair": f"{c1} vs {c2}",
                "correlation": 0.0 if pd.isna(val) else val,
                "interpretation": desc,
            })

    return to_python_primitives({
        "by_gaming_bracket": by_gaming.to_dict(orient="records"),
        "by_sleep_bracket": by_sleep.to_dict(orient="records"),
        "by_impact": by_impact.to_dict(orient="records"),
        "correlations": correlations,
    })


def answer_problem_statements(df: pd.DataFrame) -> list[dict[str, str]]:
    """Answer P01-P10 strictly for rows U0001-U0010 without assuming causation."""
    if df.empty:
        return []

    ov = get_overview_kpis(df)
    cats = calculate_category_counts(df)
    rel = analyze_relationship(df)
    rankings = get_gaming_rankings(df)
    corr_map = {c["pair"]: c["correlation"] for c in rel["correlations"]}

    game_freq = ", ".join(f"{x['category']} ({x['count']})" for x in cats.get("Game_Type", []))
    most_common_games = [x["category"] for x in cats.get("Game_Type", []) if x["count"] == cats["Game_Type"][0]["count"]]
    impact_dist = ", ".join(f"{x['Performance_Impact']}: {x['users']}" for x in rel["by_impact"])
    most_user = rankings[0]
    least_user = rankings[-1]

    problems = [
        {
            "id": "P01",
            "statement": "What is the average daily gaming time?",
            "expected": "Average hours",
            "result": f"{ov['avg_daily_gaming_hours']:.2f} hrs/day (weekly average: {ov['avg_weekly_gaming_hours']:.1f} hrs) across the {len(df)} records.",
        },
        {
            "id": "P02",
            "statement": "Which game type is most common?",
            "expected": "Game-type frequency",
            "result": f"Top frequency ({cats['Game_Type'][0]['count']} each): {', '.join(most_common_games)}. Full counts: {game_freq}.",
        },
        {
            "id": "P03",
            "statement": "How many hours do users sleep?",
            "expected": "Average sleep hours",
            "result": f"Average sleep is {ov['avg_sleep_hours']:.2f} hrs/night (range {df['Sleep_Hours'].min():.1f} to {df['Sleep_Hours'].max():.1f} hrs).",
        },
        {
            "id": "P04",
            "statement": "How does stress vary?",
            "expected": "Stress summary",
            "result": f"Stress_Level ranges from {int(df['Stress_Level'].min())} to {int(df['Stress_Level'].max())} (mean {ov['avg_stress_level']:.1f}, std {df['Stress_Level'].std(ddof=1) if len(df) > 1 else 0.0:.2f}).",
        },
        {
            "id": "P05",
            "statement": "How does focus vary?",
            "expected": "Focus summary",
            "result": f"Focus_Level ranges from {int(df['Focus_Level'].min())} to {int(df['Focus_Level'].max())} (mean {ov['avg_focus_level']:.1f}, std {df['Focus_Level'].std(ddof=1) if len(df) > 1 else 0.0:.2f}).",
        },
        {
            "id": "P06",
            "statement": "Is gaming time associated with sleep?",
            "expected": "Comparison chart",
            "result": f"Observed association r = {corr_map.get('Daily_Gaming_Hours vs Sleep_Hours', 0.0):.3f} in U0001-U0010 (non-causal).",
        },
        {
            "id": "P07",
            "statement": "Is gaming time associated with performance scores?",
            "expected": "Scatter plot",
            "result": f"Observed association r = {corr_map.get('Daily_Gaming_Hours vs Academic_or_Work_Score', 0.0):.3f} across scores (mean {ov['avg_score']:.1f}).",
        },
        {
            "id": "P08",
            "statement": "Is gaming time associated with productivity?",
            "expected": "Comparison chart",
            "result": f"Observed association r = {corr_map.get('Daily_Gaming_Hours vs Productivity_Level', 0.0):.3f} across productivity (mean {ov['avg_productivity']:.1f}).",
        },
        {
            "id": "P09",
            "statement": "Who spends the most and least time gaming?",
            "expected": "User ranking",
            "result": f"Most: {most_user['User_ID']} ({most_user['Daily_Gaming_Hours']:.1f}h/day, {most_user['Game_Type']}); Least: {least_user['User_ID']} ({least_user['Daily_Gaming_Hours']:.1f}h/day, {least_user['Game_Type']}).",
        },
        {
            "id": "P10",
            "statement": "What performance impacts are recorded?",
            "expected": "Category distribution",
            "result": f"Recorded distribution: {impact_dist}.",
        },
    ]
    return to_python_primitives(problems)


def get_user_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Return selected user rows as JSON-serializable records."""
    if df.empty:
        return []
    return to_python_primitives(df.to_dict(orient="records"))


def run_full_analysis(csv_path: Path | str = CLEANED_DATA_PATH) -> dict[str, Any]:
    """Run all Milestone 2 & 5 analytical functions on the 10-row dataset."""
    df = load_dataset(csv_path)
    return {
        "overview": get_overview_kpis(df),
        "filters": get_filter_options(df),
        "numeric_summary": calculate_numeric_summary(df),
        "category_counts": calculate_category_counts(df),
        "relationships": analyze_relationship(df),
        "rankings": get_gaming_rankings(df),
        "problem_statements": answer_problem_statements(df),
        "records": get_user_records(df),
    }


if __name__ == "__main__":
    results = run_full_analysis()
    print("Overview KPIs:", results["overview"])
    for p in results["problem_statements"]:
        print(f"{p['id']}: {p['result']}")
