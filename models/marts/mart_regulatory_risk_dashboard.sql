{{ config(materialized='table') }}

with report_issue_summary as (
    select
        affected_report_name,
        count(*) as total_issues,
        sum(case when severity = 'High' then 1 else 0 end) as high_severity_issues,
        sum(case when status = 'Escalated' then 1 else 0 end) as escalated_issues,
        sum(case when ownership_gap_flag = 1 then 1 else 0 end) as ownership_gap_issues,
        sum(case when overdue_flag = 1 then 1 else 0 end) as overdue_issues
    from {{ ref('int_issue_workflow') }}
    group by affected_report_name
)

select
    r.report_name,
    r.regulatory_priority,
    r.report_type,
    r.reporting_frequency,
    coalesce(s.total_issues, 0) as total_issues,
    coalesce(s.high_severity_issues, 0) as high_severity_issues,
    coalesce(s.escalated_issues, 0) as escalated_issues,
    coalesce(s.ownership_gap_issues, 0) as ownership_gap_issues,
    coalesce(s.overdue_issues, 0) as overdue_issues,
    case
        when coalesce(s.high_severity_issues, 0) > 0 then 'At Risk'
        when coalesce(s.total_issues, 0) > 0 then 'Watch'
        else 'Healthy'
    end as report_health_status
from {{ ref('stg_regulatory_reports') }} r
left join report_issue_summary s
    on r.report_name = s.affected_report_name
order by high_severity_issues desc, total_issues desc
