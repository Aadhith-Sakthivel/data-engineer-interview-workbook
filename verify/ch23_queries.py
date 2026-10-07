# Chapter 23 SQL steps. PostgreSQL only: role and grant
# behavior is engine-specific; Spark SQL was not tested.
S = {}
T = {}
S["q275_roles"] = """
DROP ROLE IF EXISTS ch23_analyst;
DROP ROLE IF EXISTS ch23_loader;
CREATE ROLE ch23_loader NOLOGIN;
CREATE ROLE ch23_analyst NOLOGIN;
GRANT USAGE ON SCHEMA shop TO ch23_loader, ch23_analyst;
GRANT INSERT ON shop.orders TO ch23_loader;
GRANT SELECT ON shop.orders TO ch23_analyst;
"""
S["q275_matrix"] = """
SELECT r.role_name, t.table_name,
       has_table_privilege(r.role_name, t.table_name,
                           'SELECT') AS can_select,
       has_table_privilege(r.role_name, t.table_name,
                           'INSERT') AS can_insert
FROM (VALUES ('ch23_loader'), ('ch23_analyst')) r(role_name)
CROSS JOIN (VALUES ('shop.orders'), ('shop.customers'))
     t(table_name)
ORDER BY 1, 2;
"""
S["q275_denied"] = """
SET ROLE ch23_analyst;
SELECT COUNT(*) FROM shop.customers;
"""
T["q275"] = ["q275_roles", "q275_matrix", "q275_denied"]

S["q278_view"] = """
CREATE VIEW shop.customers_masked AS
SELECT customer_id, country_code, loyalty_tier,
       CASE WHEN email IS NULL THEN NULL
            ELSE '***@' || split_part(email, '@', 2)
       END AS email_masked
FROM shop.customers;
GRANT SELECT ON shop.customers_masked TO ch23_analyst;
"""
S["q278_read"] = """
SET ROLE ch23_analyst;
SELECT customer_id, email_masked
FROM shop.customers_masked
WHERE customer_id IN (101, 103)
ORDER BY customer_id;
"""
S["q278_rls"] = """
ALTER TABLE shop.orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY analyst_in_only ON shop.orders
  FOR SELECT TO ch23_analyst
  USING (ship_country = 'IN');
CREATE POLICY loader_insert ON shop.orders
  FOR INSERT TO ch23_loader
  WITH CHECK (true);
"""
S["q278_rls_read"] = """
SET ROLE ch23_analyst;
SELECT ship_country, COUNT(*) AS orders
FROM shop.orders
GROUP BY ship_country;
"""
S["q278_loader"] = """
SET ROLE ch23_loader;
INSERT INTO shop.orders (order_id, customer_id, status)
VALUES (5099, 101, 'PLACED');
"""
S["q278_loader_nopolicy"] = """
DROP POLICY loader_insert ON shop.orders;
SET ROLE ch23_loader;
INSERT INTO shop.orders (order_id, customer_id, status)
VALUES (5098, 101, 'PLACED');
"""
T["q278"] = ["q275_roles", "q278_view", "q278_read", "q278_rls",
             "q278_rls_read", "q278_loader", "q278_loader_nopolicy"]

S["q279_comment"] = """
COMMENT ON TABLE shop.customers IS
  'owner=crm-data; contains=email (PII); retention=36 months';
"""
S["q279_read"] = """
SELECT obj_description('shop.customers'::regclass, 'pg_class')
       AS table_comment;
"""
T["q279"] = ["q279_comment", "q279_read"]
