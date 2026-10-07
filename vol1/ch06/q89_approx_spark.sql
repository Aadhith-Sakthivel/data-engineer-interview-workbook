-- Vol. 1, Chapter 6, Question 89
-- Spark SQL only. APPROXIMATE percentile (returns 260; exact median is 345).
SELECT percentile_approx(order_total, 0.5) AS approx_median FROM shop.orders WHERE status <> 'CANCELLED';
