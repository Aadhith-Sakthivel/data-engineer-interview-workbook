import os
from airflow.sdk import Connection

# Normally injected by the deployment or a secrets backend,
# never written in DAG code. The values here are fake.
os.environ["AIRFLOW_CONN_WAREHOUSE"] = (
    "postgresql://loader:not-a-real-secret"
    "@wh.example.com:5432/dw")

conn = Connection.get("warehouse")
print(conn.conn_type, conn.host, conn.port, conn.schema)
print("login:", conn.login,
      "| password set:", bool(conn.password))
