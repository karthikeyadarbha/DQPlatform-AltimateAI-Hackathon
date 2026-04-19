{{ config(materialized='view') }}

select
    cde_id,
    source_system,
    source_object,
    transformation_layer,
    dashboard_asset,
    report_name
from {{ source('raw_data', 'raw_cde_lineage') }}
