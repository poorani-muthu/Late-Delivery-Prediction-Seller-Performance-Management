from pathlib import Path
import pandas as pd,json
f=Path('delivery_case/results')
p=pd.read_csv(f/'PolicyDay.csv')
p['month']=p.purchase_day.str[:7]
monthly=p.groupby(['capacity','month'])[['orders','late_orders','slots','model_hits','promise_hits']].sum().reset_index()
monthly.to_csv(f/'Monthly.csv',index=False)
h=(f/'dashboard.html').read_text()
h=h.replace("Olist archive","Olist • 99,441 orders").replace('Which orders need attention?', 'Olist delivery reliability')
h=h.replace('<nav>',"""<div style="margin:18px 0;padding:16px;background:#e0efe9;border-left:5px solid #167264"><strong>Start with 144 recently overdue orders.</strong> Route 113 to carrier tracing and 31 to seller checks. Audit 1,627 older records separately. Only 19 of those have a later recorded arrival. Missing timestamps cannot establish loss.<br><small>Historical snapshot using final statuses. Excludes 1,120 canceled or unavailable candidates. Across the full dataset, 62.4% of reviewed late deliveries received 1–2 stars versus 9.3% of reviewed on-time deliveries.</small></div><nav>""")
h=h.replace('<option value="">All</option><option>1-3','<option value="recent" selected>1–14 days</option><option value="">All</option><option>1-3').replace("||r.age_band===", "||($('age').value==='recent'&&r.days_overdue<=14)||r.age_band===").replace("['15+ days',q.filter(r=>r.days_overdue>14).length]","['Carrier traces',q.filter(r=>r.owner==='Carrier trace').length]").replace("'Rank','Order'","'Overall rank','Order'")
h=h.replace('const [s,queue,sellers]', 'const monthly='+monthly.to_json(orient='records')+';const [s,queue,sellers]')
h=h.replace("+' scored days with zero capacity'", """+' scored days with zero capacity<h2>Monthly stability</h2>'+table(['Month','Orders','Late','Slots','Model','Short promise','Difference'],monthly.filter(x=>x.capacity===p.capacity).map(x=>[x.month,x.orders,x.late_orders,x.slots,x.model_hits,x.promise_hits,x.model_hits-x.promise_hits]))+'<p>August ends on the 22nd. The short-promise rule led in this partial month at every tested budget. Validate on a later period before deployment.</p>'""")
(f/'dashboard.html').write_text(h)
