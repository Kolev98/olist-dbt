# CI sample

28 real orders from the Olist dataset, with their items, payments, reviews, customers, products and sellers. CI loads them on every push. The rows are exact copies; nothing was made up or edited.

Each order is here for a reason. Where several orders fit, the lowest unused `order_id` was taken.

| Order | Why it's here | Expected reason code |
|---|---|---|
| **Payments match** | | |
| `00010242fe8c5a6d1ba2dd792cb16214` | One item, one credit card payment | |
| `00143d0f86d6fbd9f9b38ab440ac16f5` | Three items | |
| `0016dfedd97fc2950e388d2971d718c7` | Credit card and voucher together | |
| `00048cc3ae777c65dbb7d2a0634bc1ea` | Paid by boleto (bank slip) | |
| `002f16b7bc4530031b7d90f791b12d8a` | Paid by debit card | |
| `000576fe39319847cbb9d288c5617fa6` | 10 installments | |
| `00259a44fcad3fc0474329e925d14fc3` | Review with a line break, so lines and rows differ | |
| `00404fa7a687c8c44ca69d42695aae73` | Free freight | |
| **Close to the 0.05 limit** | | |
| `005d9a5423d47281ac463a968b3936fb` | 0.01 over, allowed as rounding | |
| `04993613aee4046caf92ea17b316dcfb` | 0.04 under, the largest rounding difference in the data | |
| `8272b63d03f5f79c56e9e4120aec44ef` | 0.06 under, just past the limit | `underpaid` |
| **Clear mismatches** | | |
| `00789ce015e7e5791c7914f32bb4fad4` | 21.98 over, 10 installments | `overpaid_with_installments` |
| `05d5a67b06f86425711075939a164657` | 0.61 over, no installments | `overpaid_other` |
| `051fcda88d997d3ff86012da2a556342` | 4.90 under | `underpaid` |
| `bfbd0f9bdef84302105ad712db648a6c` | Items but no payment | `no_payment` |
| `0010dedd556712d7bb69a19cb7bbd37a` | Payment but no items, `unavailable` | `paid_without_items` |
| `00d0ffd14774da775ac832ba8520510f` | Payment but no items, `canceled` | `paid_without_items` |
| **Data oddities** | | |
| `0d3268bad9b086af767785e3f0fc0133` | Delivered, but no delivery date | |
| `1950d777989f6a877539f53795b4c3c3` | Canceled, but has a delivery date | |
| `00b1cb0320190ca0daa2c88b35206009` | No items, and a payment of 0 of type `not_defined` | |
| `45ed6e85398a87c253db47c2d9f48216` | Includes a voucher payment of 0 | |
| `1a57108394169c0b47d8f876acc9ba2d` | Credit card payment with 0 installments | |
| `13bdf405f961a6deec817d817f5c6624` | Shipping deadline in 2020 | |
| **Remaining order statuses** | | |
| `35de4050331c6c644cddc86f4f2d0d64` | `created` | `paid_without_items` |
| `132f1e724165a07f6362532bfb97486e` | `approved` | |
| `015fb6b5f739788434fa690540f90f19` | `invoiced` | |
| `042ce41927758767ec2aa0de06486b4c` | `processing` | |
| `002f19a65a2ddd70a090297872e6d64e` | `shipped` | |

`expected_payment_mismatches.csv` lists the 8 orders that must end up in `exc_payment_mismatches`, with their reason and amount. CI fails if the table contains anything else. The category translation file is complete, because it has only 71 rows.

## License

These files are a subset of the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and stay under its license, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The MIT license of this repository doesn't cover them.
