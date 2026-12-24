-- Source CSVs are registered as text by reproduce.py. Preserve file order for tie breaking.
SET TimeZone='Asia/Kolkata';
CREATE TEMP TABLE raw_orders AS
SELECT row_number() OVER () AS seq, * FROM orders_input;

CREATE TEMP TABLE normalized AS
WITH repeated AS (
 SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY seq) AS occurrence,
 row_number() OVER (PARTITION BY order_id,customer_id,store_id,rider_id,city,created_at,
   source_system,status,gmv,discount,delivery_fee,promo_code,promised_minutes,delivered_minutes,is_test
   ORDER BY seq)>1 AS exact_copy
 FROM raw_orders
), parsed AS (
 SELECT * EXCLUDE (gmv,discount,delivery_fee,is_test,promised_minutes,delivered_minutes,city),
 city AS raw_city,
 CASE lower(trim(city))
   WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
   WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
   WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
   WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad'
   ELSE error('Unknown city') END AS city,
 CASE WHEN source_system='app' AND NOT ends_with(created_at,'Z')
      THEN strptime(created_at,'%Y-%m-%d %H:%M:%S')
      WHEN source_system='legacy_pos' AND ends_with(created_at,'Z')
      THEN timezone('Asia/Kolkata', timezone('UTC',strptime(created_at,'%Y-%m-%dT%H:%M:%SZ')))
      ELSE error('Unexpected timestamp format') END AS event_ist,
 gmv::DECIMAL(16,2) AS gmv,discount::DECIMAL(16,2) AS discount,
 delivery_fee::DECIMAL(16,2) AS delivery_fee,is_test::BOOLEAN AS is_test,
 promised_minutes::DECIMAL(10,2) AS promised_minutes,delivered_minutes::DECIMAL(10,2) AS delivered_minutes
 FROM repeated
)
SELECT *, event_ist::DATE AS event_date,hour(event_ist) AS event_hour,event_hour<4 AS is_night
FROM parsed;

SELECT CASE WHEN count(*)>0 THEN error('Conflicting duplicate IDs') END
FROM (SELECT order_id FROM normalized GROUP BY order_id
 HAVING count(DISTINCT (customer_id,store_id,rider_id,city,event_ist,status,gmv,discount,delivery_fee,
                         promo_code,promised_minutes,delivered_minutes,is_test))>1);

CREATE TEMP VIEW lineage AS SELECT *,if(occurrence>1,'duplicate','keep') AS decision FROM normalized;
CREATE TEMP VIEW eligible AS SELECT * FROM lineage WHERE decision='keep' AND NOT is_test;
CREATE TEMP TABLE delivered_orders AS SELECT * FROM eligible WHERE status='DELIVERED';
CREATE TEMP VIEW store_dimension AS SELECT store_id,city,night_enabled::BOOLEAN AS night_enabled FROM stores_input;
CREATE TEMP VIEW customer_dimension AS SELECT customer_id,city,signup_date::DATE AS signup_date FROM customers_input;
CREATE TEMP VIEW experiment_assignment AS SELECT * FROM experiment_assignment_input;
CREATE TEMP VIEW rider_cost_dimension AS SELECT hour::INTEGER AS hour,
 rider_cost_per_order::DECIMAL(12,2) AS rider_cost_per_order FROM cost_rider_by_hour_input;

CREATE TEMP TABLE refund_events AS
SELECT d.order_id AS parent_order_id,-r.gmv AS refund_amount,
 CASE WHEN ends_with(r.order_id,'-R') AND r.customer_id=d.customer_id AND r.store_id=d.store_id
       AND r.city=d.city AND r.rider_id=d.rider_id AND r.event_ist>=d.event_ist AND -r.gmv>0 AND -r.gmv<=d.gmv
 THEN 'valid' ELSE error('Invalid refund link') END AS linkage
FROM eligible r LEFT JOIN delivered_orders d ON regexp_replace(r.order_id,'-R$','')=d.order_id
WHERE r.status='REFUNDED';

-- Build coverage before joining sales so even empty nights incur one charge.
CREATE TEMP TABLE store_night_calendar AS
WITH volume AS (
 SELECT store_id,event_date AS operating_date,count(*) AS n FROM delivered_orders
 WHERE is_night GROUP BY store_id,event_date
)
SELECT s.*,day::DATE AS operating_date,coalesce(v.n,0) AS delivered_order_count,
 coalesce(v.n,0)=0 AS zero_order,p.night_store_cost_per_store_per_night_inr AS night_operating_cost
FROM store_dimension s CROSS JOIN range(DATE '2026-09-28',DATE '2026-11-23',INTERVAL '1 day') dates(day)
CROSS JOIN cost_parameters p LEFT JOIN volume v ON s.store_id=v.store_id AND v.operating_date=day
WHERE s.night_enabled;

SELECT CASE WHEN count(*)>0 THEN error('Broken store or customer reference') END
FROM eligible e LEFT JOIN store_dimension s USING(store_id)
LEFT JOIN customer_dimension c USING(customer_id)
WHERE e.city IS DISTINCT FROM s.city OR c.customer_id IS NULL OR (e.is_night AND e.status='DELIVERED' AND NOT s.night_enabled);
