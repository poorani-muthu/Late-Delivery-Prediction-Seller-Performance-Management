import pandas as pd
import numpy as np
import runpy

print("\n========== PAGE 8: SELLER ANALYSIS ==========\n")

f = 'delivery_case/results/'

s = pd.read_csv(f+'Sellers.csv')

n = s.orders
p = s.late_orders/n
z = 1.96

lo = (
    p+z*z/(2*n)
    -z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
)/(1+z*z/n)

flag = np.where(
    lo>s.platform_rate,
    'Review',
    np.where(
        p>s.platform_rate,
        'Watch',
        'Routine'
    )
)

assert s.seller_id.is_unique, "Duplicate sellers"
assert n.min()>=30, "Minimum volume failure"
assert np.allclose(lo,s.lower95), "Wilson calculation mismatch"
assert (flag==s.flag).all(), "Seller classification mismatch"

assert s.flag.value_counts().to_dict()=={
    'Review':80,
    'Watch':152,
    'Routine':357
}

print("Eligible sellers:",len(s))
print("\nSeller classification:")
print(s.flag.value_counts())

print("\nPAGE 8 PASSED SUCCESSFULLY")

print("\n========== PAGE 9: MODEL VALIDATION ==========\n")

runpy.run_path('verify.py')

d = pd.read_csv(f+'PolicyDay.csv')

assert (d.slots==d.orders*d.capacity//100).all()

totals = d.groupby('capacity')[
    ['orders','late_orders','slots','model_hits','promise_hits']
].sum()

print("\nMODEL PERFORMANCE")
print(totals)

assert totals.index.tolist()==[5,10,20]

assert totals.values.tolist()==[
    [24856,1112,1189,141,111],
    [24856,1112,2434,251,199],
    [24856,1112,4918,436,343]
]

runpy.run_path('delivery_case/check_policy.py')

print("\nPAGE 9 PASSED SUCCESSFULLY")

print("\n===================================")
print("SELLER AND MODEL VALIDATION COMPLETE")
print("===================================")
