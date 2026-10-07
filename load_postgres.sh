#!/bin/bash
# Load dataset scripts into PostgreSQL, in order.
# Usage: ./load_postgres.sh <database> [script ...]
# Default: every datasets/shop/shop_ch*.sql script except Spark-only ones, in chapter order.
set -e
DB=${1:?database name}; shift
SCRIPTS=("$@")
[ ${#SCRIPTS[@]} -eq 0 ] && SCRIPTS=($(ls datasets/shop/shop_ch*.sql | grep -v "_spark.sql$" | sort))
for s in "${SCRIPTS[@]}"; do psql -v ON_ERROR_STOP=1 -d "$DB" -f "$s"; done
