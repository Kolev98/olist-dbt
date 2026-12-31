# Olist data quality with dbt and PostgreSQL

[![CI](https://github.com/Kolev98/olist-dbt/actions/workflows/ci.yml/badge.svg)](https://github.com/Kolev98/olist-dbt/actions/workflows/ci.yml)

This project loads about 100,000 real e-commerce orders into PostgreSQL, cleans them with dbt, and checks one business rule: **do the payments for each order add up to what the order cost?**

For 1,033 of the 99,441 orders they don't. Those orders are kept in a table of their own, each with a reason, instead of being filtered out.

## How it works

```mermaid
flowchart LR
    csv["8 CSV files"] -->|"load_raw.py<br>checks row counts"| raw["raw<br>text, as delivered"]
    raw --> stg["staging<br>clear names, real types"]
    stg --> int["intermediate<br>totals per order"]
    stg --> exc
    int --> exc["exceptions<br>problem orders with a reason"]
    stg --> rule{{"payment rule test"}}
```

| Layer | Models | Checks |
|---|---|---|
| raw | 8 tables | Row counts match the CSVs, or nothing is saved |
| staging | `stg_olist__orders`, `stg_olist__order_items`, `stg_olist__order_payments` | Unique keys, required values, allowed statuses and payment types, every item and payment belongs to an order |
| intermediate | `int_order_totals`, `int_order_payments` | One row per order |
| exceptions | `exc_payment_mismatches` | One row per order, known reason codes only |

## What the checks found

### Payments that don't match the order

98,665 orders have both items and payments. Of these, 98,089 (99.4%) match to the cent. The rule allows a difference of up to 0.05 and flags everything above it:

| Reason code | Orders | Paid minus order total |
|---|---:|---:|
| `paid_without_items` | 772 | +162,591.95 |
| `overpaid_with_installments` | 235 | +3,063.40 |
| `underpaid` | 19 | -198.63 |
| `overpaid_other` | 6 | +6.25 |
| `no_payment` | 1 | -143.46 |
| **Total** | **1,033** | |

Amounts are in Brazilian reais. The codes describe what the data shows, not a proven cause.

- **Paid without items:** 764 of the 772 orders are `unavailable` or `canceled`. The other 8 are `created`, `invoiced` or `shipped`.
- **Overpaid with installments:** this looks like installment interest. For orders paid with one credit card payment, the typical extra grows from about 3.5% of the order at 2 installments (9 orders) to 13% at 10 (34 orders). The data has no interest field, and over 99% of installment orders match, so this is a likely cause and not a confirmed one.
- **Underpaid:** no clear cause. 16 of the 19 orders are from July to September 2018.

**Why 0.05?** 316 orders differ by 0.01 to 0.04. All of them have two or more items, and none of the 88,863 single-item orders does, which points to rounding. The limit sits just above that. The exact value matters little: among orders with both items and payments, 0.02 would flag 267, 0.05 flags 260 and 0.10 would flag 259.

### Other oddities

None of these were changed or removed.

- 8 orders are `delivered` but have no delivery date, and 6 are `canceled` but have one.
- 9 payments are for 0: 6 vouchers and 3 with the type `not_defined`.
- 4 items have a shipping deadline in 2020, although the orders end in 2018.
- The reviews file has 104,720 lines but only 99,224 rows, because some comments contain line breaks. The loader therefore compares parsed rows, not lines.

## Testing approach

- **Error or warning:** tests on keys, required values and allowed values are errors, because a failure means an assumption is broken. The payment rule is a warning, because its mismatches are known and come from the source data.
- **The payment rule is calculated twice.** The test works from staging and doesn't read the exceptions table. If that table missed orders, the test would still report them.
- **One transaction for the load.** If any row count is wrong, the whole load is rolled back.

A normal run ends with 36 passes, 1 warning (the payment rule) and no errors.

### CI

On every push and pull request, GitHub Actions starts an empty PostgreSQL, loads [28 real orders](tests/fixtures/README.md) and runs all models and tests on them. The orders were chosen to cover every reason code, order status and payment type.

CI then compares `exc_payment_mismatches` with a list of the 8 orders that should be in it. The dbt tests can't do this: with a deliberate bug that made the model miss 3 of the 8, dbt still ended with 36 passes and 1 warning.

You can load the same sample without a Kaggle account. It replaces whatever is in the `raw` tables:

```powershell
.\.venv\Scripts\python.exe scripts/load_raw.py --data-dir tests/fixtures
```

## Run it yourself

You need Docker, Python 3.13 and a free Kaggle account. The commands are for Windows PowerShell.

1. Clone this repository and open a terminal in its folder.
2. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and unzip the CSV files into `data/raw/`.
3. Create your settings file, then change the password in it:
   ```powershell
   Copy-Item .env.example .env
   ```
4. Start PostgreSQL:
   ```powershell
   docker compose up -d --wait postgres
   ```
5. Install the Python packages:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
6. Load the data, then build and test the models:
   ```powershell
   .\.venv\Scripts\python.exe scripts/load_raw.py
   cd dbt
   ..\.venv\Scripts\dbt.exe build
   ```

The problem orders are then in `analytics.exc_payment_mismatches`.

## Not included yet

- The geolocation file isn't loaded. It has 1,000,163 rows and no model needs it.
- The Compose file also contains Metabase, but there are no dashboards yet.
- Customers, products, sellers and reviews are loaded but not modeled yet.

## Credits and license

The data is the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), published on Kaggle under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This repository contains only a 28-order sample of it, in `tests/fixtures/`, under the same license.

The code is under the [MIT license](LICENSE). That covers the code only; the data, including the sample, keeps its own license.

I built this project with Claude Code as an AI pair programmer. I set the goals, made the decisions, and reviewed and tested the work.
