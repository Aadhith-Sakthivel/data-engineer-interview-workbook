-- Vol. 1, Chapter 1, Question 6 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT ship_country,
       orders_cancelled / orders_placed AS cancel_rate
FROM shop.daily_country_stats
WHERE ship_country <> 'AE';
