{{ config(materialized='table') }}

select
    l.cde_id,
    c.cde_name,
    l.source_system,
    l.source_object,
    l.transformation_layer,
    l.dashboard_asset,
    l.report_name,
    c.risk_domain,
    c.regulation_reference,
    c.criticality,
    o.owner_team,
    o.owner_contact
from {{ ref('stg_cde_lineage') }} l
left join {{ ref('stg_cde_inventory') }} c
    on l.cde_id = c.cde_id
left join {{ ref('stg_system_ownership') }} o
    on l.source_system = o.source_system
