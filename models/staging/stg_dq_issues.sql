{{ config(materialized='view') }}

select
    issue_id,
    cde_id,
    issue_type,
    source_system,
    affected_report_name,
    business_impact,
    regulatory_impact,
    severity,
    impact_level,
    status,
    owner_team,
    assigned_to,
    detected_date,
    due_date,
    resolved_date,
    issue_summary
from {{ source('raw_data', 'raw_dq_issues') }}
