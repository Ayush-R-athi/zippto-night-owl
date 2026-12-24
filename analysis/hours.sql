-- Run with reproduce.py after clean.sql.
-- Only local placement hours. Aggregate deliveries before touching calendar costs.
CREATE TEMP VIEW hourly_sales AS
SELECT city,store_id,event_date AS operating_date,event_hour AS hr,
       count(*) AS orders,sum(gmv) AS gross,sum(discount) AS discounts,
       sum(delivery_fee) AS fees,sum((gmv-discount)*rate) AS merchandise,
       sum(rider) AS rider_cost,sum(packaging) AS pack_cost,sum(variable_cm) AS variable_cm
FROM sales WHERE is_night AND event_hour BETWEEN 0 AND 3
GROUP BY city,store_id,event_date,event_hour;

-- Four slots per enabled date. Zero-order hours remain chargeable under equal allocation.
-- Preserve the exact pro rata fraction. Do not sum rounded per-order amounts.
CREATE TEMP VIEW slots AS
SELECT c.city,c.store_id,c.operating_date,h.hr,c.delivered_order_count AS night_orders,
       coalesce(s.orders,0) AS orders,coalesce(s.gross,0) AS gross,
       coalesce(s.discounts,0) AS discounts,coalesce(s.fees,0) AS fees,
       coalesce(s.merchandise,0) AS merchandise,coalesce(s.rider_cost,0) AS rider_cost,
       coalesce(s.pack_cost,0) AS pack_cost,coalesce(s.variable_cm,0) AS variable_cm,
       c.night_operating_cost*coalesce(s.orders,0) AS fixed_numerator,
       nullif(c.delivered_order_count,0) AS fixed_denominator,
       c.night_operating_cost*0.25 AS fixed_equal,
       CASE WHEN c.zero_order AND h.hr=0 THEN c.night_operating_cost ELSE 0 END AS unallocated
FROM store_night_calendar c CROSS JOIN range(4) AS h(hr)
LEFT JOIN hourly_sales s USING(city,store_id,operating_date,hr)
WHERE c.night_enabled AND c.operating_date>=DATE '2026-09-28'
  AND c.operating_date<DATE '2026-11-23';

-- The unallocated amount is a separate once-per-empty-night ledger entry,
-- never an hour 00 charge. There are no empty whole nights in this snapshot.
-- Aggregate fractions by denominator for deterministic display across both runs.
CREATE TEMP VIEW hourly_economics AS
WITH amounts AS (
 SELECT coalesce(city,'Network') AS region,hr,count(*) AS store_hours,
        count(DISTINCT store_id) FILTER (WHERE orders>0) AS active_stores,
        countif(orders=0) AS empty_slots,sum(orders) AS deliveries,
        sum(gross) AS gmv,sum(discounts) AS discount,sum(fees) AS delivery_fee,
        sum(merchandise) AS merchandise_revenue,sum(rider_cost) AS rider,
        sum(pack_cost) AS packaging,sum(variable_cm) AS variable_total,
        sum(fixed_equal) AS equal_charge,
        CASE WHEN grouping(hr)=1 THEN sum(unallocated) ELSE 0 END AS empty_night_ledger
 FROM slots GROUP BY GROUPING SETS ((city,hr),(hr),(city),())
), terms AS (
 SELECT coalesce(city,'Network') AS region,hr,fixed_denominator,
        sum(fixed_numerator) AS numerator
 FROM slots GROUP BY GROUPING SETS ((city,hr,fixed_denominator),(hr,fixed_denominator),
                                    (city,fixed_denominator),(fixed_denominator))
), shares AS (
 SELECT region,hr,coalesce(fsum(numerator/fixed_denominator ORDER BY fixed_denominator),0) AS order_charge
 FROM terms GROUP BY region,hr
)
SELECT a.*,s.order_charge,variable_total/nullif(deliveries,0) AS variable_per_order,
       variable_total-s.order_charge-empty_night_ledger AS order_cm,
       order_cm/nullif(deliveries,0) AS order_cm_per_delivery,
       variable_total-equal_charge AS equal_cm,
       equal_cm/nullif(deliveries,0) AS equal_cm_per_delivery,
       deliveries/store_hours AS orders_per_slot,
       CASE WHEN variable_total>0 THEN 575*deliveries/variable_total END AS break_even_per_slot
FROM amounts a JOIN shares s ON a.region=s.region AND a.hr IS NOT DISTINCT FROM s.hr;

-- Nightly utilization uses calendar keys, not distinct active stores or nonempty hours.
CREATE TEMP VIEW utilization AS
SELECT region,store_hours//4 AS eligible_nights,deliveries,
       deliveries/eligible_nights AS orders_per_night,variable_per_order,
       CASE WHEN variable_total>0 THEN 2300*deliveries/variable_total END AS break_even_per_night,
       CASE WHEN variable_total>0 THEN
         greatest(0,ceil((equal_charge-variable_total)*deliveries/variable_total)) END AS additional_orders
FROM hourly_economics WHERE hr IS NULL;

SELECT * FROM hourly_economics ORDER BY region,hr NULLS LAST;
SELECT * FROM utilization ORDER BY region;
