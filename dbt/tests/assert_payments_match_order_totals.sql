-- Business rule: the payments for an order add up to its items plus freight.
--
-- Warns instead of failing, because the source data has known mismatches.
-- They are listed with a reason in exc_payment_mismatches.
--
-- Works from staging and does not read the exceptions model, so it would still
-- notice a mismatch if that model had a bug.
{{ config(severity='warn') }}

with amounts as (

    select order_id, price + freight_value as amount
    from {{ ref('stg_olist__order_items') }}

    union all

    select order_id, -payment_value as amount
    from {{ ref('stg_olist__order_payments') }}

)

select
    order_id,
    sum(amount) as unpaid_amount
from amounts
group by order_id
having abs(sum(amount)) > {{ var('payment_tolerance') }}
