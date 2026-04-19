{{ config(materialized='view') }}

select
    cde_id,
    cde_name,
    risk_domain,
    regulation_reference,
    criticality,
    business_definition
from {{ source('raw_data', 'raw_cde_inventory') }}
