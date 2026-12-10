"""Generate a synthetic HR dataset so the project runs without any private data."""

import numpy as np
import pandas as pd

DEPARTMENTS = ["Sales", "Engineering", "HR", "Finance", "Support"]
ROLES = {
    "Sales": ["Sales Executive", "Account Manager"],
    "Engineering": ["Developer", "Data Analyst", "QA Engineer"],
    "HR": ["HR Executive", "Recruiter"],
    "Finance": ["Accountant", "Financial Analyst"],
    "Support": ["Support Agent", "Team Lead"],
}


def generate_data(rows: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Return a synthetic employee DataFrame with an `attrition` Yes/No column."""
    if rows <= 0:
        raise ValueError("rows must be positive")
    rng = np.random.default_rng(seed)

    department = rng.choice(DEPARTMENTS, size=rows, p=[0.3, 0.3, 0.1, 0.15, 0.15])
    job_role = [rng.choice(ROLES[d]) for d in department]
    age = rng.integers(21, 60, size=rows)
    years = np.clip(rng.gamma(2.0, 2.5, size=rows), 0, 25).round(1)
    income = (20000 + years * 2500 + rng.normal(0, 6000, size=rows)).clip(15000).round(-2)
    overtime = rng.choice(["Yes", "No"], size=rows, p=[0.3, 0.7])
    satisfaction = rng.integers(1, 5, size=rows)  # 1 (low) - 4 (high)
    gender = rng.choice(["Male", "Female"], size=rows)

    # Attrition probability driven by overtime, low satisfaction, low pay, short tenure.
    logit = (
        -2.7
        + 1.1 * (overtime == "Yes")
        + 0.7 * (satisfaction <= 2)
        + 0.6 * (income < 30000)
        + 0.5 * (years < 2)
    )
    prob = 1 / (1 + np.exp(-logit))
    attrition = np.where(rng.random(rows) < prob, "Yes", "No")

    return pd.DataFrame(
        {
            "employee_id": np.arange(1, rows + 1),
            "department": department,
            "job_role": job_role,
            "gender": gender,
            "age": age,
            "years_at_company": years,
            "monthly_income": income,
            "overtime": overtime,
            "satisfaction": satisfaction,
            "attrition": attrition,
        }
    )
