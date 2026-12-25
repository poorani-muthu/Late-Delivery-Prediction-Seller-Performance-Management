"""Regenerate the full-period review summary and validate this specific archive."""
from pathlib import Path
import pandas as pd
import json,runpy
f=Path("delivery_case/results")
d=pd.read_csv("outputs/bi/fact_orders.csv")
d=d.loc[d.order_status.eq("delivered") & d.delivered_at.notna() & d.estimated_at.notna()].copy()
d['cohort']=(d.delivered_at.str[:10]>d.estimated_at.str[:10]).map({True:'Late',False:'On time'})
r=pd.read_csv("raw/olist_order_reviews_dataset.csv").sort_values(['review_answer_timestamp','review_id']).drop_duplicates('order_id',keep='last')
d=d.merge(r[['order_id','review_score']],on='order_id',how='left',validate='1:1')
d['poor']=d.review_score.le(2)
a=d.groupby('cohort').agg(orders=('order_id','size'),reviewed=('review_score','count'),poor_reviews=('poor','sum')).reset_index()
assert a.values.tolist()==[['Late',6534,6381,3983],['On time',89936,89443,8289]]
s=json.loads((f/'summary.json').read_text())
assert (s['unresolved'],s['older'],s['review'],s['delivered'],s['late'])==(1771,1627,80,92024,6179)
assert [p['model_hits'] for p in s['policy']]==[141,251,436]
a.to_csv(f/'Reviews.csv',index=False)
runpy.run_path('enhance.py')
print(a)
