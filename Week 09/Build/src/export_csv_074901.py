import duckdb
p = "data/processed"

def save(name, query):
    df = duckdb.sql(query).df()
    df.to_csv(f"{name}.csv", index=False)
    print(name, len(df))

save("monthly_demand", f"""
    SELECT l.product_id, h.branch_id,
           date_trunc('month', h.order_date) AS month,
           SUM(l.quantity) AS qty
    FROM '{p}/sales_orders_lines.parquet' l
    JOIN '{p}/sales_orders_header.parquet' h USING (so_id)
    WHERE NOT h.is_cancelled
      AND h.order_date <= DATE '2024-12-31'
    GROUP BY ALL""")

save("stock_2024", f"""
    SELECT product_id, branch_id,
           arg_max(running_balance, movement_date) AS stock
    FROM '{p}/stock_ledger.parquet'
    WHERE movement_date <= DATE '2024-12-31'
    GROUP BY ALL""")

save("inventory_master",
     f"SELECT * FROM '{p}/inventory_master.parquet'")
