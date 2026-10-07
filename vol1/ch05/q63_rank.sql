-- Vol. 1, Chapter 5, Question 63 (rank)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, discount_amount,
       ROW_NUMBER() OVER (ORDER BY discount_amount DESC,
                                   order_id) AS row_num,
       RANK()       OVER (ORDER BY discount_amount DESC)
         AS rnk,
       DENSE_RANK() OVER (ORDER BY discount_amount DESC)
         AS dense_rnk
FROM shop.orders
WHERE discount_amount IS NOT NULL
ORDER BY row_num;
