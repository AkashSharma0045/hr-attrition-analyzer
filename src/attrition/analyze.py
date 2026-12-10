"""Core attrition analysis functions."""

import pandas as pd

REQUIRED_COLUMNS = {
    "employee_id",
    "department",
    "age",
    "years_at_company",
    "monthly_income",
    "overtime",
    "satisfaction",
    "attrition",
}


def validate(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    bad = set(df["attrition"].dropna().unique()) - {"Yes", "No"}
    if bad:
        raise ValueError(f"`attrition` must be Yes/No, found: {sorted(bad)}")


def add_bands(df: pd.DataFrame) -> pd.DataFrame:
    """Add age_band, tenure_band and income_band columns."""
    out = df.copy()
    out["age_band"] = pd.cut(
        out["age"], [0, 25, 35, 45, 200], labels=["<=25", "26-35", "36-45", "46+"]
    )
    out["tenure_band"] = pd.cut(
        out["years_at_company"],
        [-1, 2, 5, 10, 100],
        labels=["0-2 yrs", "2-5 yrs", "5-10 yrs", "10+ yrs"],
    )
    out["income_band"] = pd.cut(
        out["monthly_income"],
        [0, 30000, 45000, 60000, float("inf")],
        labels=["<30k", "30-45k", "45-60k", "60k+"],
    )
    return out


def attrition_rate(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Attrition rate (%) per group of column `by`, highest first."""
    left = df["attrition"].eq("Yes")
    grouped = left.groupby(df[by], observed=True).agg(employees="count", left="sum")
    grouped["rate_pct"] = (grouped["left"] / grouped["employees"] * 100).round(1)
    return grouped.reset_index().sort_values("rate_pct", ascending=False, ignore_index=True)


def summary(df: pd.DataFrame) -> dict:
    total = len(df)
    left = int(df["attrition"].eq("Yes").sum())
    return {
        "employees": total,
        "left": left,
        "rate_pct": round(left / total * 100, 1) if total else 0.0,
        "avg_income_stayed": round(df.loc[df["attrition"] == "No", "monthly_income"].mean(), 0),
        "avg_income_left": round(df.loc[df["attrition"] == "Yes", "monthly_income"].mean(), 0),
    }


DIMENSIONS = ["department", "overtime", "satisfaction", "age_band", "tenure_band", "income_band"]


def full_analysis(df: pd.DataFrame) -> dict:
    """Run every analysis; returns {'summary': dict, 'tables': {dim: DataFrame}}."""
    validate(df)
    banded = add_bands(df)
    return {
        "summary": summary(banded),
        "tables": {dim: attrition_rate(banded, dim) for dim in DIMENSIONS},
    }


def to_markdown_report(result: dict) -> str:
    s = result["summary"]
    lines = [
        "# HR Attrition Report",
        "",
        f"- Employees: **{s['employees']}**",
        f"- Left: **{s['left']}** ({s['rate_pct']}%)",
        f"- Avg monthly income, stayed: {s['avg_income_stayed']:,.0f}",
        f"- Avg monthly income, left: {s['avg_income_left']:,.0f}",
        "",
    ]
    for dim, table in result["tables"].items():
        top = table.iloc[0]
        lines += [
            f"## By {dim.replace('_', ' ')}",
            "",
            f"Highest attrition: **{top[dim]}** ({top['rate_pct']}%)",
            "",
            "| Group | Employees | Left | Rate % |",
            "|---|---|---|---|",
        ]
        lines += [
            f"| {r[dim]} | {r['employees']} | {r['left']} | {r['rate_pct']} |"
            for _, r in table.iterrows()
        ]
        lines.append("")
    return "\n".join(lines)
