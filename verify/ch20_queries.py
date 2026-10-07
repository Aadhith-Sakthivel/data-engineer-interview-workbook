# Chapter 20 SQL steps (full refresh with atomic replacement).
S = {}
T = {}
S["q239_setup"] = """
CREATE TABLE shop.country_revenue AS
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
GROUP BY ship_country;
"""
S["q239_build"] = """PG:
CREATE TABLE shop.country_revenue_new AS
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country;
|SPARK:
CREATE TABLE shop.country_revenue_new AS
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country;
"""
S["q239_guard"] = """
SELECT COUNT(*) AS new_rows,
       (SELECT COUNT(*) FROM shop.country_revenue) AS old_rows
FROM shop.country_revenue_new;
"""
S["q239_swap_pg"] = """PGONLY:
BEGIN;
ALTER TABLE shop.country_revenue
  RENAME TO country_revenue_old;
ALTER TABLE shop.country_revenue_new
  RENAME TO country_revenue;
COMMIT;
"""
S["q239_replace_spark"] = """SPARKONLY:
CREATE OR REPLACE TABLE shop.country_revenue AS
SELECT * FROM shop.country_revenue_new;
"""
S["q239_after"] = """
SELECT ship_country, revenue
FROM shop.country_revenue
ORDER BY ship_country;
"""
S["q239_history"] = """SPARKONLY:
SELECT ship_country, revenue
FROM shop.country_revenue VERSION AS OF 0
ORDER BY ship_country;
"""
T["q239"] = ["q239_setup", "q239_build", "q239_guard",
             "q239_swap_pg", "q239_replace_spark", "q239_after",
             "q239_history"]
