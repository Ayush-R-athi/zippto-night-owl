-- Run with reproduce.py after clean.sql.
SET TimeZone='Asia/Kolkata';
CREATE TEMP VIEW full_period AS
SELECT * FROM delivered_orders
WHERE status='DELIVERED' AND NOT is_test
  AND event_date >= DATE '2026-08-03' AND event_date < DATE '2026-11-23';

-- Refunds inherit the original purchase cohort, even across the closing boundary.
CREATE TEMP VIEW sales AS
WITH refunds AS (
  SELECT parent_order_id, sum(refund_amount) AS refunded
  FROM refund_events WHERE linkage='valid' GROUP BY parent_order_id
)
SELECT d.*, coalesce(r.refunded,0) AS refunded,
       p.gross_margin_on_goods AS rate,
       (d.gmv-d.discount)*p.gross_margin_on_goods+d.delivery_fee AS revenue,
       p.packaging_cost_per_order AS packaging, h.rider_cost_per_order AS rider,
       hc.rider_cost_per_order AS completion_rider,
       revenue-packaging-rider AS variable_cm
FROM full_period d CROSS JOIN cost_parameters p
LEFT JOIN refunds r ON r.parent_order_id=d.order_id
JOIN rider_cost_dimension h ON h.hour=d.event_hour
JOIN rider_cost_dimension hc ON hc.hour=hour(d.event_ist + cast(d.delivered_minutes*60 AS INTEGER)*INTERVAL '1 second')
WHERE d.event_date >= DATE '2026-09-28';

-- Only the calendar contributes expense. No join from order rows to charges.
CREATE TEMP VIEW fixed_city AS
SELECT city, count(*) AS nights, countif(zero_order) AS empty_nights,
       sum(night_operating_cost) AS fixed_cost,
       sum(if(zero_order,night_operating_cost,0)) AS empty_cost
FROM store_night_calendar
WHERE night_enabled AND operating_date >= DATE '2026-09-28' AND operating_date < DATE '2026-11-23'
GROUP BY city;

CREATE TEMP VIEW economics AS
WITH amounts AS (
 SELECT city, is_night, count(*) AS n, sum(gmv) AS gross, sum(discount) AS discounts,
        sum(delivery_fee) AS fees, sum(revenue) AS net_revenue, sum(rider) AS rider_cost,
        sum(packaging) AS pack_cost, sum(variable_cm) AS variable_total,
        sum(refunded) AS refunds, sum(rate*refunded) AS reversal,
        sum(rider-completion_rider) AS completion_delta
 FROM sales GROUP BY city,is_night
), grid AS (
 SELECT DISTINCT city,is_night FROM store_dimension CROSS JOIN (VALUES (true),(false)) b(is_night)
)
SELECT g.city,g.is_night,coalesce(a.n,0) AS orders,
       coalesce(gross,0) AS gmv,coalesce(discounts,0) AS discount,coalesce(fees,0) AS delivery_fee,
       coalesce(net_revenue,0) AS revenue,coalesce(rider_cost,0) AS rider,
       coalesce(pack_cost,0) AS packaging,coalesce(variable_total,0) AS variable_cm,
       coalesce(f.fixed_cost,0) AS fixed_inr, variable_cm-fixed_inr AS cm,
       coalesce(refunds,0) AS refund_inr, cm-coalesce(reversal,0) AS merchandise_cm,
       cm-refund_inr AS funded_cm, cm+coalesce(completion_delta,0) AS completion_cm
FROM grid g LEFT JOIN amounts a USING(city,is_night)
LEFT JOIN fixed_city f ON g.city=f.city AND g.is_night;

-- All assigned customers, including those without any order. Never filter the left join in WHERE.
CREATE TEMP VIEW users_itt AS
WITH u AS (
 SELECT customer_id,count(*) AS n,sum(gmv) AS gross,sum(variable_cm) AS contribution
 FROM sales WHERE is_night GROUP BY customer_id
)
SELECT a.customer_id,a.experiment_group,c.city,coalesce(n,0) AS n,
       coalesce(gross,0) AS gross,coalesce(contribution,0) AS contribution
FROM experiment_assignment a JOIN customer_dimension c USING(customer_id)
LEFT JOIN u USING(customer_id);

-- Q01
SELECT count(*) AS delivered FROM full_period;

-- Q02
WITH cities AS (
 SELECT city,sum(gmv) AS gross,sum(refund_inr) AS refunds,gross-refunds AS net_gmv
 FROM economics GROUP BY city
)
SELECT rank() OVER (ORDER BY net_gmv DESC) AS position,* FROM cities ORDER BY position,city;

-- Q03
SELECT countif(is_night) AS night_orders,count(*) AS orders,
       100.0*night_orders/nullif(orders,0) AS night_pct FROM sales;

-- Q04
SELECT is_night,sum(gmv) AS gross,count(*) AS orders,gross/nullif(orders,0) AS aov
FROM sales GROUP BY is_night ORDER BY is_night DESC;

-- Q05
SELECT is_night,countif(delivered_minutes<=promised_minutes) AS on_time,count(*) AS orders,
       100.0*on_time/nullif(orders,0) AS on_time_pct
FROM sales GROUP BY is_night ORDER BY is_night DESC;

-- Q06
SELECT is_night,sum(orders) AS n,sum(gmv) AS gross,sum(discount) AS discounts,
       sum(delivery_fee) AS fees,sum(revenue) AS net_revenue,sum(rider) AS rider_cost,
       sum(packaging) AS packaging_cost,sum(variable_cm) AS variable_total,
       sum(fixed_inr) AS fixed_cost,sum(cm) AS total_cm,total_cm/nullif(n,0) AS cm_per_order
FROM economics GROUP BY is_night ORDER BY is_night DESC;

-- Q07
-- Return the entire ranking so ties, nonnegative minima and empty cities remain visible.
WITH city AS (
 SELECT city,orders,variable_cm,fixed_inr,cm,cm/nullif(orders,0) AS cm_per_order
 FROM economics WHERE is_night
)
SELECT *,CASE WHEN orders>0 THEN rank() OVER (ORDER BY cm_per_order NULLS LAST) END AS worst_rank
FROM city ORDER BY worst_rank NULLS LAST,city;

-- Q08
WITH customers AS (SELECT customer_id,count(*) AS n FROM sales WHERE is_night GROUP BY customer_id)
SELECT countif(n>=2) AS repeaters,count(*) AS active_users,
       100.0*repeaters/nullif(active_users,0) AS repeat_pct FROM customers;

-- Q09
SELECT is_night,sum(refunded) AS refunds,sum(gmv) AS gross,
       100.0*refunds/nullif(gross,0) AS refund_pct FROM sales GROUP BY is_night ORDER BY is_night DESC;

-- Q10
-- Test and exact flags overlap the status breakdown.
SELECT count(*) AS removed,countif(exact_copy) AS exact_copies,countif(is_test) AS test_copies,
       countif(status='DELIVERED') AS delivered,countif(status='CANCELLED') AS cancelled,
       countif(status='REFUNDED') AS refunded,countif(status='DELIVERED' AND NOT is_test) AS real_delivered
FROM lineage WHERE decision='duplicate';

-- Q11
SELECT count(*) AS raw_rows,countif(source_system='legacy_pos' AND ends_with(created_at,'Z')) AS utc_rows
FROM raw_orders;

-- Q12
WITH arms AS (
 SELECT experiment_group,count(*) AS assigned,countif(n>0) AS active_users,sum(n) AS orders,
        sum(n)/nullif(count(*),0) AS orders_per_user,100.0*countif(n>0)/nullif(count(*),0) AS conversion_pct,
        sum(n)/nullif(countif(n>0),0) AS frequency,sum(gross) AS gmv,sum(gross)/nullif(sum(n),0) AS aov,
        sum(gross)/nullif(count(*),0) AS gmv_per_user,sum(contribution) AS variable_total,
        sum(contribution)/nullif(count(*),0) AS variable_per_user
 FROM users_itt GROUP BY experiment_group
), means AS (
 SELECT *,max(orders_per_user) FILTER (WHERE experiment_group='control') OVER () AS baseline FROM arms
)
SELECT *,orders_per_user-baseline AS difference,100.0*(orders_per_user-baseline)/nullif(baseline,0) AS lift_pct
FROM means ORDER BY experiment_group;

-- Fixed
SELECT * FROM fixed_city ORDER BY city;

-- Sensitivity
-- Each alternative changes just one assumption. Totals and per-order results are separate from Q06.
SELECT is_night, CASE WHEN grouping(city)=1 THEN 'Network' ELSE city END AS scope,
       sum(orders) AS n,sum(merchandise_cm) AS merchandise,sum(funded_cm) AS funded,
       sum(completion_cm) AS completion, merchandise/nullif(n,0) AS merchandise_per_order,
       funded/nullif(n,0) AS funded_per_order, completion/nullif(n,0) AS completion_per_order
FROM economics GROUP BY GROUPING SETS ((is_night),(is_night,city))
ORDER BY is_night DESC,scope;
