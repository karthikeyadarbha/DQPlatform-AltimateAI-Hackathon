{{ config(materialized='table') }}

with issue_base as (
    select
        i.issue_id,
        i.cde_id,
        c.cde_name,
        c.risk_domain,
        c.regulation_reference,
        c.criticality,
        i.issue_type,
        i.source_system,
        coalesce(i.owner_team, o.owner_team) as owner_team,
        coalesce(i.assigned_to, o.owner_contact) as assigned_to,
        i.affected_report_name,
        i.business_impact,
        i.regulatory_impact,
        i.severity,
        i.impact_level,
        i.status,
        i.detected_date,
        i.due_date,
        i.resolved_date,
        i.issue_summary
    from {{ ref('stg_dq_issues') }} i
    left join {{ ref('stg_cde_inventory') }} c
        on i.cde_id = c.cde_id
    left join {{ ref('stg_system_ownership') }} o
        on i.source_system = o.source_system
)

select *
from issue_base
