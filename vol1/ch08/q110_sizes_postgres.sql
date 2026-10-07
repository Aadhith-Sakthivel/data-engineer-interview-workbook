-- Vol. 1, Chapter 8, Question 110. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
SELECT relname, relpages, reltuples
FROM pg_class
WHERE relname IN ('order_facts', 'ix_of_status')
ORDER BY relname;
