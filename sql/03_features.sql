CREATE SCHEMA IF NOT EXISTS feat;

-- RFM includes every delivered purchase. Only late_share requires valid dates.
CREATE OR REPLACE TABLE feat.customer AS
WITH snap AS (
  SELECT MAX(purchased_at) + INTERVAL 1 DAY AS snapshot_at
  FROM mart.fact_orders
  WHERE order_status = 'delivered'
), base AS (
  SELECT o.customer_unique_id,
         DATE_DIFF('day', MAX(o.purchased_at), s.snapshot_at) AS recency_days,
         COUNT(*) AS frequency,
         SUM(o.gmv) AS monetary,
         AVG(o.review_score) AS avg_review,
         AVG(o.is_late) FILTER (
           WHERE o.delivered_at IS NOT NULL
             AND o.estimated_at IS NOT NULL
             AND o.is_late IS NOT NULL
         ) AS late_share
  FROM mart.fact_orders o
  CROSS JOIN snap s
  WHERE o.order_status = 'delivered'
  GROUP BY o.customer_unique_id, s.snapshot_at
), scored AS (
  SELECT *,
         NTILE(5) OVER (ORDER BY recency_days DESC, customer_unique_id) AS r_score,
         NTILE(5) OVER (ORDER BY monetary, customer_unique_id) AS m_score
  FROM base
)
SELECT *,
  CASE WHEN frequency >= 2 AND r_score >= 3 THEN 'Loyal'
       WHEN frequency >= 2 THEN 'Lapsing repeat'
       WHEN r_score >= 4 AND m_score >= 4 THEN 'New high value'
       WHEN r_score >= 4 THEN 'New'
       WHEN m_score >= 4 THEN 'At risk high value'
       ELSE 'Dormant' END AS segment
FROM scored;

-- delivered_at and is_late are for evaluation and historical cutoffs only.
CREATE OR REPLACE TABLE feat.order_delivery AS
WITH item AS (
  SELECT i.order_id,
         ARG_MAX(i.seller_id, i.price) AS seller_id,
         ARG_MAX(p.category, i.price) AS category,
         SUM(p.weight_g) AS weight_g,
         SUM(p.volume_cm3) AS volume_cm3
  FROM raw.order_items i JOIN stg.products p USING (product_id)
  GROUP BY i.order_id
), base AS (
  SELECT o.order_id, o.purchased_at, o.delivered_at, o.is_late,
         o.customer_state, s.seller_state, item.seller_id, item.category,
         CAST(o.customer_state = s.seller_state AS INT) AS same_state,
         o.n_items, o.n_sellers, o.gmv, o.freight,
         item.weight_g, item.volume_cm3,
         DATE_DIFF('day', o.purchased_at, o.estimated_at) AS promised_days,
         MONTH(o.purchased_at) AS month, ISODOW(o.purchased_at) AS weekday,
         HOUR(o.purchased_at) AS hour
  FROM mart.fact_orders o
  JOIN item USING (order_id)
  JOIN mart.dim_seller s ON s.seller_id = item.seller_id
  WHERE o.order_status = 'delivered'
    AND o.delivered_at IS NOT NULL
    AND o.estimated_at IS NOT NULL
    AND o.is_late IS NOT NULL
)
SELECT b.*, h.seller_prior_orders, h.seller_prior_late_rate
FROM base b
LEFT JOIN LATERAL (
  SELECT COUNT(*) AS seller_prior_orders, AVG(x.is_late) AS seller_prior_late_rate
  FROM base x
  WHERE x.seller_id = b.seller_id
    AND x.delivered_at < b.purchased_at
    AND x.is_late IS NOT NULL
) h ON TRUE;
