{{ config(materialized='table') }}

select
    cde_id,
    cde_name,
    risk_domain,
    regulation_reference,
    criticality,
    source_system,
    source_object,
    transformation_layer,
    dashboard_asset,
    report_name,
    owner_team,
    owner_contact
from {{ ref('int_lineage_traceability') }}
order by case criticality when 'High' then 1 when 'Medium' then 2 else 3 end, cde_name
