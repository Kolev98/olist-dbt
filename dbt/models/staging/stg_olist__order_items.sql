select
    order_id,
    -- not a global id: it counts 1, 2, 3... within each order
    order_item_id::int as order_item_number,
    product_id,
    seller_id,
    shipping_limit_date::timestamp as shipping_limit_at,
    price::numeric(10, 2) as price,
    freight_value::numeric(10, 2) as freight_value
from {{ source('olist', 'order_items') }}
