{{ config(materialized='table') }}

with workflow_flags as (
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
        detected_date,
        due_date,
        resolved_date,
        issue_summary,
        case
            when owner_team is null
              or assigned_to is null
              or owner_team = 'UNASSIGNED'
              or assigned_to = 'UNASSIGNED'
            then 1 else 0
        end as ownership_gap_flag,
        case
            when status in ('Open', 'Escalated') and due_date < current_date then 1
            else 0
        end as overdue_flag
    from {{ ref('int_issue_enriched') }}
)

select *
from workflow_flags
