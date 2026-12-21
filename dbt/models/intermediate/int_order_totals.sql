select
    order_id,
    count(*) as item_count,
    sum(price) as items_total,
    sum(freight_value) as freight_total,
    sum(price + freight_value) as order_total
from {{ ref('stg_olist__order_items') }}
group by order_id
