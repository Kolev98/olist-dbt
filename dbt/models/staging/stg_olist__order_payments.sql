select
    order_id,
    -- counts 1, 2, 3... within each order: one order can be paid in several parts
    payment_sequential::int as payment_number,
    payment_type,
    payment_installments::int as installments,
    payment_value::numeric(10, 2) as payment_value
from {{ source('olist', 'order_payments') }}
