with compared as (

    -- start from orders, so orders without items or without payments are kept
    select
        orders.order_id,
        orders.order_status,
        orders.purchased_at,
        totals.item_count,
        payments.payment_count,
        payments.max_installments,
        coalesce(totals.order_total, 0) as order_total,
        coalesce(payments.total_paid, 0) as total_paid,
        coalesce(payments.total_paid, 0) - coalesce(totals.order_total, 0) as difference
    from {{ ref('stg_olist__orders') }} as orders
    left join {{ ref('int_order_totals') }} as totals
        on orders.order_id = totals.order_id
    left join {{ ref('int_order_payments') }} as payments
        on orders.order_id = payments.order_id

)

select
    order_id,
    -- the first matching line wins
    case
        when item_count is null then 'paid_without_items'
        when payment_count is null then 'no_payment'
        when difference < 0 then 'underpaid'
        when max_installments > 1 then 'overpaid_with_installments'
        else 'overpaid_other'
    end as reason_code,
    order_status,
    purchased_at,
    order_total,
    total_paid,
    difference,
    max_installments
from compared
where abs(difference) > {{ var('payment_tolerance') }}
