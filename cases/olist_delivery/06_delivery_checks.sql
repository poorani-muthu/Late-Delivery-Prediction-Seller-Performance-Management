SELECT COUNT(*) AS rows_seen, COUNT(DISTINCT order_id) AS ids,
  COUNT(*) FILTER (WHERE estimated_at IS NULL) AS no_promise,
  COUNT(*) FILTER (WHERE (delivered_at IS NULL OR estimated_at IS NULL)
                     AND is_late IS NOT NULL) AS invalid_labels,
  COUNT(*) FILTER (WHERE delivered_at IS NOT NULL AND estimated_at IS NOT NULL
    AND is_late IS DISTINCT FROM CAST(CAST(delivered_at AS DATE) >
        CAST(estimated_at AS DATE) AS INTEGER)) AS disagreements
FROM mart.fact_orders;
