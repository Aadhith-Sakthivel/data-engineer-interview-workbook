-- Vol. 1, Chapter 8, Question 114. Printed in the chapter.
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT (SELECT SUM(customers)
        FROM shop.daily_store_sales
        WHERE order_date >= DATE '2026-03-01'
          AND order_date <  DATE '2026-04-01') AS summed,
       (SELECT COUNT(DISTINCT customer_id)
        FROM shop.order_facts
        WHERE status <> 'CANCELLED'
          AND order_date >= DATE '2026-03-01'
          AND order_date <  DATE '2026-04-01') AS actual;
