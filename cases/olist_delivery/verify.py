import pandas as pd, numpy as np
from pathlib import Path
f=Path('delivery_case/results')
o=pd.read_csv('raw/olist_orders_dataset.csv').set_index('order_id')
dt=lambda x:pd.to_datetime(o[x]).dt.normalize()
day=pd.Timestamp('2018-08-15')
age=(day-dt('order_estimated_delivery_date')).dt.days
arr=dt('order_delivered_customer_date')
buy=dt('order_purchase_timestamp')
mask=(age>0)&(buy<=day)&(arr.isna()|(arr>day))&~o.order_status.isin(['canceled','unavailable'])
q=pd.read_csv(f/'Recovery.csv').set_index('order_id')
assert set(o[mask].index)==set(q.index)
assert abs(pd.read_csv('raw/olist_order_items_dataset.csv').query('order_id in @q.index').price.sum()-q.gmv.sum())<0.001
q['later_arrival']=arr.notna()
q['status']=o.order_status
print(q.groupby(['age_band','owner']).agg(n=('days_overdue','size'),amount=('gmv','sum'),later=('later_arrival','sum')))
print(pd.crosstab(q.age_band,q.status))
s=pd.read_csv('outputs/model_scores.csv').set_index('order_id')
s['date']=buy
s['promise']=dt('order_estimated_delivery_date')-buy
assert (s.is_late==(arr>dt('order_estimated_delivery_date')).loc[s.index]).all()
s=s.sort_index()
for cap in [5,10,20]:
    k=s.groupby('date').is_late.transform('size')*cap//100
    p=pd.read_csv(f/'PolicyDay.csv').query('capacity==@cap').copy()
    p.index=pd.to_datetime(p.purchase_day)
    for field,asc,ref in [('late_risk',False,'model_hits'),('promise',True,'promise_hits')]:
        selected=s.groupby('date')[field].rank(method='first',ascending=asc)<=k
        assert (s.is_late.where(selected,0).groupby(s.date).sum()==p[ref]).all()
    print(cap,p.groupby(p.index.month)[['orders','late_orders','slots','model_hits','promise_hits']].sum())
