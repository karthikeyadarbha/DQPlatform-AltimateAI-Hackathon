# Risk Control Tower

A dbt + DuckDB experiment for banking risk data quality oversight.

## Purpose

This project is a synthetic, regulator-aligned prototype focused on three problems:
- fragmented data quality checks across systems and teams
- weak linkage between defects and business or regulatory impact
- unclear ownership for remediation

The primary outcome is better visibility to reduce audit and compliance risk.

## What is in the project

### Data layers
- `models/staging/` - source-aligned views over raw banking risk tables
- `models/intermediate/` - enriched issue workflow and lineage models
- `models/marts/` - executive, operational, and lineage dashboard marts

### Key assets
- `risk_control_tower.duckdb` - DuckDB database used by dbt and the dashboard
- `load_risk_data.py` - loads synthetic banking risk source data
- `dashboard/generate_control_tower_html.py` - generates the HTML dashboard
- `dashboard/control_tower_dashboard.html` - generated dashboard output

## Current marts

### Executive dashboard mart
- `mart_regulatory_risk_dashboard`
- current validated row count: **5**

### Operational dashboard mart
- `mart_operational_issue_dashboard`
- current validated row count: **30**

### Lineage mart
- `mart_lineage_traceability`
- current validated row count: **8**

## Local setup

### Install dependencies
```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dbt.txt
```

## How to run the project

### 1. Load synthetic banking risk data
```cmd
.venv\Scripts\python.exe load_risk_data.py
```

### 2. Install dbt packages
```cmd
.venv\Scripts\dbt.exe deps --profiles-dir .
```

### 3. Run the full dbt build
```cmd
.venv\Scripts\dbt.exe build --profiles-dir .
```

### 4. Regenerate the dashboard
```cmd
.venv\Scripts\python.exe dashboard\generate_control_tower_html.py
```

Then open:
- `dashboard/control_tower_dashboard.html`

## Notes
- This is an experiment-mode implementation, not an enterprise production stack.
- The old taxi project was archived and is not part of the active workflow.
