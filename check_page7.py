import duckdb
import pandas as pd
from pathlib import Path

print("\n========== PAGE 7 VALIDATION ==========\n")

db = Path("data/warehouse/olist.duckdb")
folder = Path("cases/olist_delivery/delivery_case/results")

con = duckdb.connect(str(db), read_only=True)

query = """
WITH candidates AS (
    SELECT
        order_id,
        customer_state,
        gmv,
        DATE_DIFF(
            'day',
            CAST(estimated_at AS DATE),
            DATE '2018-08-15'
        ) AS days_overdue,

        CASE
            WHEN CAST(shipped_at AS DATE) <= DATE '2018-08-15'
            THEN 'Carrier trace'
            ELSE 'Seller check'
        END AS owner

    FROM mart.fact_orders

    WHERE CAST(purchased_at AS DATE) <= DATE '2018-08-15'
      AND CAST(estimated_at AS DATE) < DATE '2018-08-15'
      AND (
          delivered_at IS NULL
          OR CAST(delivered_at AS DATE) > DATE '2018-08-15'
      )
      AND order_status NOT IN ('canceled','unavailable')
)

SELECT *,
    CASE
        WHEN days_overdue <= 3 THEN '1-3'
        WHEN days_overdue <= 7 THEN '4-7'
        WHEN days_overdue <= 14 THEN '8-14'
        ELSE '15+'
    END AS age_band

FROM candidates
ORDER BY days_overdue DESC, gmv DESC, order_id
"""

df = con.execute(query).fetchdf()

recent = df[df["days_overdue"] <= 14]
older = df[df["days_overdue"] > 14]

print("TOTAL OVERDUE ORDERS:", len(df))
print("RECENT OVERDUE ORDERS:", len(recent))
print("OLDER ORDERS:", len(older))

print("\nRECENT ORDER RESPONSIBILITY")
print(recent["owner"].value_counts())

print("\nAGEING ANALYSIS")
print(pd.crosstab(df["age_band"], df["owner"]))

print("\nRECENT GMV:", round(recent["gmv"].sum(), 2))
print("OLDER GMV:", round(older["gmv"].sum(), 2))
print("TOTAL GMV:", round(df["gmv"].sum(), 2))

recovery = pd.read_csv(folder / "Recovery.csv")
uncertain = pd.read_csv(folder / "Uncertain.csv")

print("\nUNCERTAIN ORDERS:", len(uncertain))

assert len(df) == 1771, "Total count mismatch"
assert len(recent) == 144, "Recent count mismatch"
assert len(older) == 1627, "Older count mismatch"

assert df["order_id"].is_unique, "Duplicate warehouse IDs"
assert recovery["order_id"].is_unique, "Duplicate recovery IDs"

assert set(df["order_id"]) == set(recovery["order_id"]), \
    "Order ID mismatch"

assert len(uncertain) == 1120, "Uncertain count mismatch"

assert (recent["owner"] == "Carrier trace").sum() == 113
assert (recent["owner"] == "Seller check").sum() == 31

assert abs(recent["gmv"].sum() - 20218.39) < 0.01

output = Path("outputs/page7")
output.mkdir(parents=True, exist_ok=True)

recent.to_csv(output / "recent_orders.csv", index=False)
older.to_csv(output / "older_orders.csv", index=False)

summary = df.groupby(["age_band", "owner"]).agg(
    orders=("order_id", "count"),
    merchandise_value=("gmv", "sum")
).reset_index()

summary.to_csv(output / "recovery_summary.csv", index=False)

print("\n======================================")
print("PAGE 7 WAREHOUSE VALIDATION PASSED")
print("======================================")

con.close()
