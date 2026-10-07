-- Vol. 1, Chapter 3, Question 40 (overlap)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT a.product_id,
       a.valid_from AS a_from, a.valid_to AS a_to,
       b.valid_from AS b_from, b.valid_to AS b_to
FROM shop.product_prices a
JOIN shop.product_prices b
  ON  b.product_id = a.product_id
  AND b.valid_from > a.valid_from
  AND b.valid_from < a.valid_to;
