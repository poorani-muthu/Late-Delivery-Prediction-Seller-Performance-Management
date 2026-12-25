import csv
from pathlib import Path
folder = Path(__file__).resolve().parent / "results"
with (folder / "PolicyDay.csv").open() as f:
    days = [r for r in csv.DictReader(f) if r["capacity"] == "10"]
assert days
for r in days:
    assert int(r["slots"]) == int(r["orders"]) // 10
def total(key):
    return sum(int(r[key]) for r in days)
hits, slots = total("model_hits"), total("slots")
expected = sum(int(r["slots"]) * int(r["late_orders"]) /
               int(r["orders"]) for r in days)
print("Extra hits", hits - total("promise_hits"))
print("Precision", hits / slots if slots else None)
print("Recall", hits / total("late_orders") if total("late_orders") else None)
print("Lift", hits / expected if expected else None)
