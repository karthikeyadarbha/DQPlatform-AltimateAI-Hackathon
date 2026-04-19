{{ config(materialized='view') }}

select
    report_id,
    report_name,
    regulatory_priority,
    report_type,
    reporting_frequency
from {{ source('raw_data', 'raw_regulatory_reports') }}
