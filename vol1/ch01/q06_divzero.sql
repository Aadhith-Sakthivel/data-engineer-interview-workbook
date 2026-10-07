-- Vol. 1, Chapter 1, Question 6 (divzero)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Fails on PostgreSQL and Spark 4.0 (division by zero); returns NULL on Spark 3.5.
SELECT ship_country,
       orders_cancelled / orders_placed AS cancel_rate
FROM shop.daily_country_stats;
