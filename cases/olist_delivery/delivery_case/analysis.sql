-- SQLite 3.25+ over the existing DuckDB CSV exports, executed by build.py.
-- One dated worklist, with ambiguous final statuses kept for a sensitivity check.
CREATE VIEW candidates AS
SELECT o.order_id, p.snapshot, o.customer_state, date(o.purchased_at) purchased,
 date(o.estimated_at) promised, o.gmv,
 CAST(julianday(p.snapshot)-julianday(date(o.estimated_at)) AS INTEGER) days_overdue,
 CASE WHEN date(o.shipped_at)<=p.snapshot THEN 'Carrier trace'
      ELSE 'Seller check' END AS owner,
 CASE WHEN o.order_status IN ('canceled','unavailable') THEN 1 ELSE 0 END AS uncertain
FROM orders o CROSS JOIN params p
WHERE date(o.purchased_at)<=p.snapshot AND date(o.estimated_at)<p.snapshot
 AND (o.delivered_at IS NULL OR date(o.delivered_at)>p.snapshot);

CREATE VIEW recovery AS
SELECT *, CASE WHEN days_overdue<=3 THEN '1-3'
               WHEN days_overdue<=7 THEN '4-7'
               WHEN days_overdue<=14 THEN '8-14' ELSE '15+' END age_band,
 ROW_NUMBER() OVER (ORDER BY days_overdue DESC,gmv DESC,order_id) queue_rank
FROM candidates WHERE uncertain=0;

-- Reconstruct the headline outcome from both dates. Same-day arrivals are on time.
CREATE VIEW outcomes AS
SELECT o.*,date(delivered_at)>date(estimated_at) late,
 date(delivered_at) delivered_day
FROM orders o,params p WHERE order_status='delivered' AND delivered_at IS NOT NULL
 AND estimated_at IS NOT NULL AND date(delivered_at)<=p.snapshot AND date(purchased_at)<=p.snapshot;

-- Count seller-order relationships only once. Avoid attributing a whole delay to multiple sellers.
CREATE VIEW ownership AS
SELECT order_id,MIN(seller_id) seller_id,COUNT(DISTINCT seller_id) seller_count
FROM items GROUP BY order_id;

CREATE VIEW single_orders AS
SELECT o.*,s.seller_id FROM outcomes o JOIN ownership s USING(order_id) WHERE s.seller_count=1;

CREATE VIEW seller_counts AS
WITH by_state AS (
 SELECT customer_state,AVG(late) state_rate FROM single_orders GROUP BY customer_state
)
SELECT x.seller_id,COUNT(*) orders,SUM(x.late) late_orders,AVG(x.late) late_rate,
 AVG(b.state_rate) expected_rate,
 (SELECT AVG(late) FROM single_orders) platform_rate
FROM single_orders x JOIN by_state b USING(customer_state) GROUP BY x.seller_id;

-- Only the retrospective model evaluation joins labels. No future outcomes enter ranking.
CREATE VIEW scoring AS
SELECT s.order_id,date(o.purchased_at) purchase_day,s.late_risk,s.is_late,
 CAST(julianday(date(o.estimated_at))-julianday(date(o.purchased_at)) AS INTEGER) promised_days
FROM scores s JOIN orders o USING(order_id) CROSS JOIN params p
WHERE date(o.purchased_at)>=p.start AND date(o.purchased_at)<=p.stop;

CREATE VIEW ranked AS
SELECT *,
 COUNT(*) OVER (PARTITION BY purchase_day) n_day,
 ROW_NUMBER() OVER (PARTITION BY purchase_day ORDER BY late_risk DESC,order_id) model_rank,
 ROW_NUMBER() OVER (PARTITION BY purchase_day ORDER BY promised_days,order_id) promise_rank
FROM scoring;
