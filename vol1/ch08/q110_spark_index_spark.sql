-- Vol. 1, Chapter 8, Question 110. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
CREATE INDEX ix_sp_status ON shop.order_facts (status);
