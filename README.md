# HR Attrition Analyzer

A small Python CLI that finds **where and why employees leave**. It reads an employee CSV, computes attrition rate by department, overtime, satisfaction, age, tenure and income band, and writes a Markdown report plus CSV tables.

No private data needed: a built-in generator creates a realistic synthetic dataset.

## Setup

```bash
git clone https://github.com/AkashSharma0045/hr-attrition-analyzer.git
cd hr-attrition-analyzer
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Usage

```bash
# 1. create sample data (or put your own CSV in data/)
python -m attrition generate --rows 1000 --out data/employees.csv

# 2. analyze
python -m attrition analyze --input data/employees.csv --out-dir reports
```

Output: `reports/report.md` and one `attrition_by_<dimension>.csv` per dimension.

### Using your own CSV

Required columns: `employee_id, department, age, years_at_company, monthly_income, overtime (Yes/No), satisfaction (1-4), attrition (Yes/No)`.

## Tests

```bash
pytest
```

## Project structure

```
src/attrition/
  generate.py   synthetic data
  analyze.py    attrition calculations + report
  cli.py        command line interface
tests/          pytest suite
data/           input CSVs (git-ignored)
reports/        generated output (git-ignored)
```

## Ideas to extend

- Add a Power BI / Streamlit dashboard on top of the CSV outputs
- Train a logistic regression / random forest to predict attrition
- Add SQL scripts that reproduce the same tables

## License

MIT
