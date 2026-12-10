import pandas as pd
import pytest

from attrition.analyze import attrition_rate, full_analysis, summary, validate
from attrition.cli import main
from attrition.generate import generate_data


@pytest.fixture
def small_df():
    return pd.DataFrame(
        {
            "employee_id": [1, 2, 3, 4],
            "department": ["A", "A", "B", "B"],
            "age": [25, 30, 40, 50],
            "years_at_company": [1, 3, 6, 12],
            "monthly_income": [25000, 40000, 50000, 70000],
            "overtime": ["Yes", "No", "Yes", "No"],
            "satisfaction": [1, 2, 3, 4],
            "attrition": ["Yes", "No", "Yes", "No"],
        }
    )


def test_attrition_rate(small_df):
    t = attrition_rate(small_df, "department").set_index("department")
    assert t.loc["A", "rate_pct"] == 50.0
    assert t.loc["B", "employees"] == 2


def test_summary(small_df):
    s = summary(small_df)
    assert s["employees"] == 4 and s["left"] == 2 and s["rate_pct"] == 50.0


def test_validate_missing_column(small_df):
    with pytest.raises(ValueError, match="Missing"):
        validate(small_df.drop(columns=["overtime"]))


def test_validate_bad_values(small_df):
    small_df.loc[0, "attrition"] = "Maybe"
    with pytest.raises(ValueError, match="Yes/No"):
        validate(small_df)


def test_generate_is_reproducible():
    pd.testing.assert_frame_equal(generate_data(200, 1), generate_data(200, 1))


def test_overtime_raises_attrition():
    t = attrition_rate(generate_data(5000, 7), "overtime").set_index("overtime")
    assert t.loc["Yes", "rate_pct"] > t.loc["No", "rate_pct"]


def test_full_analysis_tables():
    result = full_analysis(generate_data(300, 3))
    assert set(result["tables"]) >= {"department", "overtime", "tenure_band"}


def test_cli_end_to_end(tmp_path):
    csv = tmp_path / "e.csv"
    out = tmp_path / "reports"
    assert main(["generate", "--rows", "100", "--out", str(csv)]) == 0
    assert main(["analyze", "--input", str(csv), "--out-dir", str(out)]) == 0
    assert (out / "report.md").exists()


def test_cli_missing_file(tmp_path):
    assert main(["analyze", "--input", str(tmp_path / "nope.csv")]) == 1
