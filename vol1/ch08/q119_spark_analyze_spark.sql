-- Vol. 1, Chapter 8, Question 119. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
ANALYZE TABLE shop.order_facts COMPUTE STATISTICS;
DESCRIBE EXTENDED shop.order_facts;
