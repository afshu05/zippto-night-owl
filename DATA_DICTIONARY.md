# Data dictionary
## Raw files
| File | Column | Meaning |
|---|---|---|
| orders.csv (340,249 rows) | order_id | Order key; refund rows end in `-R`; test rows start with `T` |
| | customer_id, store_id, rider_id | Links to customers, stores, riders |
| | city | Order city (13 spellings before cleaning) |
| | created_at | Timestamp; UTC for `legacy_pos`, IST for `app` |
| | source_system | `app` or `legacy_pos` |
| | status | DELIVERED, CANCELLED, REFUNDED |
| | gmv | Order value in INR; negative on refund rows |
| | discount, delivery_fee | INR |
| | promo_code | SAVE15, NIGHT15 or blank |
| | promised_minutes, delivered_minutes | Delivery time; delivered is blank for cancelled and refund rows |
| | is_test | Test order flag |
| customers.csv | customer_id, city, signup_date | Customer master |
| stores.csv | store_id, city, night_enabled | Store master |
| riders.csv | rider_id, city | Rider master |
| experiment_assignment.csv | customer_id, experiment_group, assigned_at | `free_delivery` or `control` |
| cost_rider_by_hour.csv | hour, rider_cost_per_order | INR by IST hour |
| cost_sheet.json | gross_margin_on_goods, packaging_cost_per_order, night_store_cost_per_store_per_night_inr, notes | 0.22, INR 7, INR 2,300 |

## Relationships
orders.customer_id → customers, experiment_assignment; orders.store_id → stores; orders.rider_id → riders; hour of IST time → rider cost.

## Derived columns (data/orders_clean.parquet)
| Column | Definition |
|---|---|
| hr, order_date, week | From IST time; week 1 starts 3 Aug 2026 |
| period | night = 00:00 to 03:59 IST, else day |
| since_launch | IST time on or after 28 Sep 2026 |
| refund_amt | Refunded INR linked to the order |
| net_revenue | 0.22 × (gmv − discount) + delivery_fee |
| rider_cost, packaging_cost | From cost files |
