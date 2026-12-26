-- Q1
SELECT COUNT(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, ROUND(SUM(gmv-refund_amt),2) AS net_gmv FROM orders WHERE since_launch GROUP BY city ORDER BY net_gmv DESC;
-- Q3
SELECT ROUND(100.0*AVG((period='night')::INT),4) AS night_share_pct FROM orders WHERE since_launch;
-- Q4
SELECT period, ROUND(AVG(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY period ORDER BY period DESC;
-- Q5
SELECT period, ROUND(100.0*AVG((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY period ORDER BY period DESC;
-- Q6
WITH v AS (SELECT period, COUNT(*) AS n, SUM(net_revenue-rider_cost-packaging_cost) AS contrib FROM orders WHERE since_launch GROUP BY period)
SELECT period, ROUND((contrib - CASE WHEN period='night' THEN (SELECT SUM(store_cost) FROM store_nights) ELSE 0 END)/n,2) AS cm_per_order FROM v ORDER BY period DESC;
-- Q7
WITH v AS (SELECT city, COUNT(*) AS n, SUM(net_revenue-rider_cost-packaging_cost) AS contrib FROM orders WHERE since_launch AND period='night' GROUP BY city),
s AS (SELECT city, SUM(store_cost) AS store_cost FROM store_nights GROUP BY city)
SELECT city, ROUND((contrib-store_cost)/n,2) AS night_cm_per_order FROM v JOIN s USING(city) ORDER BY 2;
-- Q8
WITH c AS (SELECT customer_id, COUNT(*) AS n FROM orders WHERE since_launch AND period='night' GROUP BY 1)
SELECT COUNT(*) AS night_customers, COUNT(*) FILTER (n>=2) AS repeaters, ROUND(100.0*COUNT(*) FILTER (n>=2)/COUNT(*),2) AS repeat_pct FROM c;
-- Q9
SELECT period, ROUND(100.0*SUM(refund_amt)/SUM(gmv),3) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY period ORDER BY period DESC;
-- Q10
SELECT (SELECT COUNT(*) FROM raw)-(SELECT COUNT(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT COUNT(*) AS utc_rows FROM raw WHERE source_system='legacy_pos';
-- Q12
WITH a AS (SELECT experiment_group, COUNT(*) AS users FROM experiment GROUP BY 1),
o AS (SELECT experiment_group, COUNT(*) AS night_orders FROM orders WHERE since_launch AND period='night' GROUP BY 1),
x AS (SELECT experiment_group, users, night_orders, 1.0*night_orders/users AS per_user FROM a JOIN o USING(experiment_group))
SELECT *, ROUND(100*(per_user/(SELECT per_user FROM x WHERE experiment_group='control')-1),2) AS lift_pct FROM x ORDER BY experiment_group;
