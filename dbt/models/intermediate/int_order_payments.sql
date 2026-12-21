select
    order_id,
    count(*) as payment_count,
    max(installments) as max_installments,
    sum(payment_value) as total_paid
from {{ ref('stg_olist__order_payments') }}
group by order_id
