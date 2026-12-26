-- Run from project root; raw CSVs go in data/raw/
CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('data/raw/orders.csv', header=true, types={'created_at':'VARCHAR'});
CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv('data/raw/stores.csv');
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv('data/raw/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE experiment AS SELECT * FROM read_csv('data/raw/experiment_assignment.csv');
-- legacy_pos is UTC ('...Z'); app is already IST
CREATE OR REPLACE TABLE std AS
SELECT order_id, customer_id, store_id, rider_id,
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  replace(replace(created_at,'T',' '),'Z','')::TIMESTAMP
    + CASE WHEN source_system='legacy_pos' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts_ist,
  status, gmv, discount, delivery_fee, promo_code, promised_minutes, delivered_minutes, is_test
FROM raw;
CREATE OR REPLACE TABLE dedup AS SELECT DISTINCT ON (order_id) * FROM std ORDER BY order_id, ts_ist;
CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, SUM(-gmv) AS refund_amt
FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;
-- one row per delivered order; a refund inherits its ORIGINAL order's time and city
CREATE OR REPLACE TABLE orders AS
SELECT d.*, COALESCE(r.refund_amt,0) AS refund_amt,
  hour(d.ts_ist) AS hr, d.ts_ist::DATE AS order_date,
  CASE WHEN hour(d.ts_ist)<4 THEN 'night' ELSE 'day' END AS period,
  d.ts_ist >= TIMESTAMP '2026-09-28' AS since_launch,
  1 + date_diff('day', DATE '2026-08-03', d.ts_ist::DATE)//7 AS week,
  e.experiment_group,
  0.22*(d.gmv-d.discount)+d.delivery_fee AS net_revenue,
  c.rider_cost_per_order AS rider_cost, 7.0 AS packaging_cost
FROM dedup d LEFT JOIN refunds r USING(order_id)
LEFT JOIN experiment e USING(customer_id)
LEFT JOIN rider_cost c ON c.hour=hour(d.ts_ist)
WHERE d.status='DELIVERED' AND NOT d.is_test;
-- every night-enabled store x every night since launch, including zero-order ones
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, n.d::DATE AS order_date, 2300.0 AS store_cost
FROM stores s CROSS JOIN generate_series(DATE '2026-09-28', (SELECT max(order_date) FROM orders), INTERVAL 1 DAY) n(d)
WHERE s.night_enabled;
