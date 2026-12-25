"""Independent reproduction from the original Kaggle CSVs. Run from the project folder."""
import os
os.environ['OMP_NUM_THREADS']='2'
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score,average_precision_score
from delivery_case.build import build
out=Path('outputs')
(out/'bi').mkdir(parents=True,exist_ok=True)
def read(name):
    return pd.read_csv('raw/olist_'+name+'_dataset.csv')
orders=read('orders').rename(columns=dict(order_purchase_timestamp='purchased_at',order_delivered_carrier_date='shipped_at',order_delivered_customer_date='delivered_at',order_estimated_delivery_date='estimated_at'))
for c in ['purchased_at','delivered_at','estimated_at','shipped_at']:
    orders[c]=pd.to_datetime(orders[c])
items=read('order_items')
assert orders.order_id.is_unique and not items.duplicated(['order_id','order_item_id']).any()
product=read('products')
product['volume']=product.product_length_cm*product.product_height_cm*product.product_width_cm
lines=items.merge(product,validate='m:1',how='left')
agg=lines.groupby('order_id').agg(gmv=('price','sum'),freight=('freight_value','sum'),n_items=('order_item_id','size'),n_sellers=('seller_id','nunique'),weight=('product_weight_g','sum'),volume=('volume','sum'))
primary=lines.sort_values(['price','order_item_id'],ascending=[False,True]).drop_duplicates('order_id')[['order_id','seller_id','product_category_name']].merge(read('sellers')[['seller_id','seller_state']],how='left',validate='m:1')
o=orders.merge(read('customers')[['customer_id','customer_state']],how='left',validate='1:1').merge(agg,on='order_id',how='left',validate='1:1').merge(primary,on='order_id',how='left',validate='1:1')
o['gmv']=o.gmv.round(2)
assert abs(o.gmv.sum()-items.price.sum())<0.01
o['order_id customer_state order_status purchased_at estimated_at shipped_at delivered_at gmv'.split()].to_csv(out/'bi/fact_orders.csv',index=False)
items[['order_id','seller_id']].to_csv(out/'bi/fact_order_items.csv',index=False)
d=o[(o.order_status=='delivered')&o.delivered_at.notna()&o.estimated_at.notna()].copy()
d['is_late']=(d.delivered_at.dt.normalize()>d.estimated_at.dt.normalize()).astype(int)
d['promised_days']=(d.estimated_at.dt.normalize()-d.purchased_at.dt.normalize()).dt.days
d['same_state']=(d.customer_state==d.seller_state).astype(int)
d['weekday']=d.purchased_at.dt.weekday
d['month']=d.purchased_at.dt.month
d['hour']=d.purchased_at.dt.hour
history=d.sort_values(['delivered_at','order_id'])[['delivered_at','seller_id','is_late']].copy()
history['prior_orders']=history.groupby('seller_id').cumcount()+1
history['prior_rate']=history.groupby('seller_id').is_late.cumsum()/history.prior_orders
d=pd.merge_asof(d.sort_values('purchased_at'),history.drop(columns='is_late').rename(columns={'delivered_at':'previous_arrival'}),by='seller_id',left_on='purchased_at',right_on='previous_arrival',allow_exact_matches=False)
assert (d.previous_arrival.isna()|(d.previous_arrival<d.purchased_at)).all()
d['prior_orders']=d.prior_orders.fillna(0)
train=d.delivered_at<'2018-05-01'
test=(d.purchased_at>='2018-05-01')&(d.purchased_at<'2018-08-23')
assert not (train&test).any()
features='same_state n_items n_sellers gmv freight weight volume promised_days weekday month hour prior_orders prior_rate customer_state seller_state product_category_name'.split()
for col in features[-3:]:
    d[col]=pd.Categorical(d[col],categories=sorted(d.loc[train,col].dropna().unique()))
clf=HistGradientBoostingClassifier(max_iter=125,max_leaf_nodes=15,learning_rate=.06,l2_regularization=2,early_stopping=False,random_state=42,categorical_features='from_dtype')
clf.fit(d.loc[train,features],d.loc[train,'is_late'])
s=d.loc[test,['order_id','is_late']].copy()
s['late_risk']=clf.predict_proba(d.loc[test,features])[:,1]
s.to_csv(out/'model_scores.csv',index=False)
print('Train, test, ROC AUC, AP',train.sum(),test.sum(),roc_auc_score(s.is_late,s.late_risk),average_precision_score(s.is_late,s.late_risk))
print('all,items,sellers,products,dated,late',len(o),len(items),items.seller_id.nunique(),items.product_id.nunique(),len(d),d.is_late.sum())
reviews=read('order_reviews').sort_values(['review_answer_timestamp','review_id']).drop_duplicates('order_id',keep='last')
r=d.merge(reviews[['order_id','review_score']],on='order_id',how='left')
r['poor']=r.review_score.le(2).where(r.review_score.notna())
print(r.groupby('is_late').agg(total=('order_id','size'),reviewed=('review_score','count'),poor=('poor','sum'),share=('poor','mean')))
build(out,Path('delivery_case/results'))
