{{ config(materialized='view') }}

select
    source_system,
    owner_team,
    owner_contact
from {{ source('raw_data', 'raw_system_ownership') }}
