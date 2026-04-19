import duckdb
import random
from datetime import datetime, timedelta

DB_PATH = 'risk_control_tower.duckdb'
conn = duckdb.connect(DB_PATH)

for table in [
    'raw_regulatory_reports',
    'raw_dq_issues',
    'raw_cde_lineage',
    'raw_cde_inventory',
    'raw_system_ownership'
]:
    conn.execute(f"DROP TABLE IF EXISTS {table}")

critical_data_elements = [
    ('cde_001', 'obligor_id', 'Credit Risk', 'Basel / BCBS239', 'High', 'Customer identifier used in exposure aggregation'),
    ('cde_002', 'facility_id', 'Credit Risk', 'Basel / BCBS239', 'High', 'Facility identifier used in loan and exposure tracking'),
    ('cde_003', 'exposure_at_default', 'Credit Risk', 'Basel', 'High', 'Exposure at default amount used in capital calculations'),
    ('cde_004', 'probability_of_default', 'Credit Risk', 'IFRS9 / Basel', 'High', 'PD metric used in risk and impairment views'),
    ('cde_005', 'loss_given_default', 'Credit Risk', 'IFRS9 / Basel', 'High', 'LGD metric used for expected loss calculations'),
    ('cde_006', 'collateral_value', 'Credit Risk', 'IFRS9', 'Medium', 'Collateral value used in secured lending assessment'),
    ('cde_007', 'reporting_entity', 'Regulatory Reporting', 'BCBS239', 'High', 'Legal entity used in regulatory aggregation'),
    ('cde_008', 'reporting_date', 'Regulatory Reporting', 'BCBS239', 'High', 'As-of date used in regulatory reports')
]

ownership = [
    ('loan_origination_system', 'Lending Operations', 'ops_lending@bank.local'),
    ('risk_engine', 'Risk Analytics', 'risk_analytics@bank.local'),
    ('finance_gl', 'Finance Control', 'finance_control@bank.local'),
    ('reg_reporting_hub', 'Regulatory Reporting', 'reg_reporting@bank.local')
]

lineage_rows = [
    ('cde_001', 'loan_origination_system', 'stg_counterparty_master', 'int_risk_exposure', 'mart_regulatory_risk_dashboard', 'Basel_Exposure_Report'),
    ('cde_002', 'loan_origination_system', 'stg_facility_master', 'int_risk_exposure', 'mart_regulatory_risk_dashboard', 'Basel_Exposure_Report'),
    ('cde_003', 'risk_engine', 'stg_exposure_feed', 'int_risk_metrics', 'mart_regulatory_risk_dashboard', 'Capital_Adequacy_Return'),
    ('cde_004', 'risk_engine', 'stg_pd_feed', 'int_risk_metrics', 'mart_regulatory_risk_dashboard', 'IFRS9_ECL_Report'),
    ('cde_005', 'risk_engine', 'stg_lgd_feed', 'int_risk_metrics', 'mart_regulatory_risk_dashboard', 'IFRS9_ECL_Report'),
    ('cde_006', 'loan_origination_system', 'stg_collateral_feed', 'int_collateral_enrichment', 'mart_operational_issue_dashboard', 'Secured_Lending_Control_Report'),
    ('cde_007', 'finance_gl', 'stg_legal_entity_map', 'int_regulatory_alignment', 'mart_regulatory_risk_dashboard', 'Regulatory_Submission_Pack'),
    ('cde_008', 'reg_reporting_hub', 'stg_reporting_calendar', 'int_regulatory_alignment', 'mart_regulatory_risk_dashboard', 'Regulatory_Submission_Pack')
]

reports = [
    ('rpt_001', 'Basel_Exposure_Report', 'High', 'Regulatory', 'Daily'),
    ('rpt_002', 'Capital_Adequacy_Return', 'High', 'Regulatory', 'Monthly'),
    ('rpt_003', 'IFRS9_ECL_Report', 'High', 'Finance/Risk', 'Monthly'),
    ('rpt_004', 'Regulatory_Submission_Pack', 'High', 'Regulatory', 'Monthly'),
    ('rpt_005', 'Secured_Lending_Control_Report', 'Medium', 'Control', 'Weekly')
]

issue_types = [
    'Completeness Failure',
    'Reconciliation Break',
    'Timeliness Delay',
    'Invalid Reference Mapping',
    'Ownership Unassigned'
]
statuses = ['Open', 'In Progress', 'Escalated', 'Resolved']
severities = ['High', 'Medium', 'Low']
impact_levels = ['High', 'Medium', 'Low']

conn.execute('''
CREATE TABLE raw_cde_inventory (
    cde_id VARCHAR,
    cde_name VARCHAR,
    risk_domain VARCHAR,
    regulation_reference VARCHAR,
    criticality VARCHAR,
    business_definition VARCHAR
)
''')
for row in critical_data_elements:
    conn.execute(f"INSERT INTO raw_cde_inventory VALUES ('{row[0]}','{row[1]}','{row[2]}','{row[3]}','{row[4]}','{row[5]}')")

conn.execute('''
CREATE TABLE raw_system_ownership (
    source_system VARCHAR,
    owner_team VARCHAR,
    owner_contact VARCHAR
)
''')
for row in ownership:
    conn.execute(f"INSERT INTO raw_system_ownership VALUES ('{row[0]}','{row[1]}','{row[2]}')")

conn.execute('''
CREATE TABLE raw_cde_lineage (
    cde_id VARCHAR,
    source_system VARCHAR,
    source_object VARCHAR,
    transformation_layer VARCHAR,
    dashboard_asset VARCHAR,
    report_name VARCHAR
)
''')
for row in lineage_rows:
    conn.execute(f"INSERT INTO raw_cde_lineage VALUES ('{row[0]}','{row[1]}','{row[2]}','{row[3]}','{row[4]}','{row[5]}')")

conn.execute('''
CREATE TABLE raw_regulatory_reports (
    report_id VARCHAR,
    report_name VARCHAR,
    regulatory_priority VARCHAR,
    report_type VARCHAR,
    reporting_frequency VARCHAR
)
''')
for row in reports:
    conn.execute(f"INSERT INTO raw_regulatory_reports VALUES ('{row[0]}','{row[1]}','{row[2]}','{row[3]}','{row[4]}')")

conn.execute('''
CREATE TABLE raw_dq_issues (
    issue_id VARCHAR,
    cde_id VARCHAR,
    issue_type VARCHAR,
    source_system VARCHAR,
    affected_report_name VARCHAR,
    business_impact VARCHAR,
    regulatory_impact VARCHAR,
    severity VARCHAR,
    impact_level VARCHAR,
    status VARCHAR,
    owner_team VARCHAR,
    assigned_to VARCHAR,
    detected_date DATE,
    due_date DATE,
    resolved_date DATE,
    issue_summary VARCHAR
)
''')

for i in range(1, 31):
    cde = random.choice(critical_data_elements)
    lineage = [row for row in lineage_rows if row[0] == cde[0]][0]
    owner = next(row for row in ownership if row[0] == lineage[1])
    severity = random.choices(severities, weights=[0.4, 0.4, 0.2])[0]
    impact = 'High' if severity == 'High' else random.choice(impact_levels)
    status = random.choices(statuses, weights=[0.35, 0.30, 0.15, 0.20])[0]
    if i % 7 == 0:
        assigned_to = 'UNASSIGNED'
        owner_team = 'UNASSIGNED'
        status = 'Open'
    else:
        assigned_to = owner[2]
        owner_team = owner[1]
    detected = datetime(2026, 4, 18) - timedelta(days=random.randint(1, 40))
    due = detected + timedelta(days=random.randint(3, 12))
    resolved = 'NULL' if status != 'Resolved' else f"'{(detected + timedelta(days=random.randint(1, 8))).strftime('%Y-%m-%d')}'"
    business_impact = f"{cde[1]} issue impacts {lineage[5]}"
    regulatory_impact = f"Potential impact to {cde[3]} control expectations"
    summary = f"{cde[1]} has a {severity.lower()} severity data quality issue in {lineage[1]}"
    conn.execute(
        f"INSERT INTO raw_dq_issues VALUES ('ISSUE_{i:03d}','{cde[0]}','{random.choice(issue_types)}','{lineage[1]}','{lineage[5]}','{business_impact}','{regulatory_impact}','{severity}','{impact}','{status}','{owner_team}','{assigned_to}','{detected.strftime('%Y-%m-%d')}','{due.strftime('%Y-%m-%d')}',{resolved},'{summary}')"
    )

print('Created synthetic regulator-aligned banking risk dataset')
for table in ['raw_cde_inventory', 'raw_system_ownership', 'raw_cde_lineage', 'raw_regulatory_reports', 'raw_dq_issues']:
    count = conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
    print(f'{table}: {count} rows')

conn.close()
