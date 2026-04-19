{{ config(materialized='table') }}

select
    issue_id,
    cde_id,
    cde_name,
    risk_domain,
    regulation_reference,
    criticality,
    issue_type,
    source_system,
    owner_team,
    assigned_to,
    affected_report_name,
    business_impact,
    regulatory_impact,
    severity,
    impact_level,
    status,
    ownership_gap_flag,
    overdue_flag,
    detected_date,
    due_date,
    resolved_date,
    issue_summary
from {{ ref('int_issue_workflow') }}
order by
    case severity when 'High' then 1 when 'Medium' then 2 else 3 end,
    overdue_flag desc,
    detected_date desc
