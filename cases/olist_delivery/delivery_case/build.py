"""Additive report builder. Never writes to the original exports or warehouse."""
from pathlib import Path
import csv,sqlite3,datetime as dt,math,json,argparse
HERE=Path(__file__).resolve().parent
def check(cond,msg):
    if not cond:raise ValueError(msg)
def write(path,fields,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(rows)
def csvrows(path,cols):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        check(set(cols)<=set(reader.fieldnames or []),'Check missing columns in '+str(path))
        for row in reader:
            if 'is_late' in cols:
                v=row['is_late'].lower()
                row['is_late']={'true':'1','false':'0','1.0':'1','0.0':'0'}.get(v,v)
            yield tuple(row[c] or None for c in cols)
def wilson(k,n):
    z=1.96;p=k/n
    return (p+z*z/(2*n)-z*math.sqrt((p*(1-p)+z*z/(4*n))/n))/(1+z*z/n)
def ratio(a,b):return a/b if b else None
def build(folder,out,snapshot='2018-08-15',start='2018-05-01',stop='2018-08-22',demo=False):
    for v in [snapshot,start,stop]:dt.date.fromisoformat(v)
    check(start<=stop,'Start must precede end')
    paths=[folder/'bi/fact_orders.csv',folder/'bi/fact_order_items.csv',folder/'model_scores.csv']
    for f in paths:check(f.is_file(),'Missing '+str(f)+' • see START_HERE.md')
    d=sqlite3.connect(':memory:');d.row_factory=sqlite3.Row
    d.executescript("""
    CREATE TABLE params(snapshot TEXT,start TEXT,stop TEXT);
    CREATE TABLE orders(order_id TEXT PRIMARY KEY NOT NULL,customer_state TEXT NOT NULL,order_status TEXT,
       purchased_at TEXT NOT NULL,estimated_at TEXT,shipped_at TEXT,delivered_at TEXT,gmv REAL);
    CREATE TABLE items(order_id TEXT NOT NULL,seller_id TEXT NOT NULL);
    CREATE TABLE scores(order_id TEXT PRIMARY KEY NOT NULL,is_late INTEGER NOT NULL CHECK(is_late IN(0,1)),
       late_risk REAL NOT NULL CHECK(late_risk BETWEEN 0 AND 1));
    """)
    d.execute('INSERT INTO params VALUES(?,?,?)',(snapshot,start,stop))
    for table,path in zip(['orders','items','scores'],paths):
        cols=[r[1] for r in d.execute('PRAGMA table_info('+table+')')]
        d.executemany('INSERT INTO '+table+' VALUES('+','.join('?'*len(cols))+')',csvrows(path,cols))
    def one(q):return d.execute(q).fetchone()[0]
    for c in ['purchased_at','estimated_at','shipped_at','delivered_at']:
        check(not one(f'SELECT COUNT(*) FROM orders WHERE {c} IS NOT NULL AND date({c}) IS NULL'),'Invalid date in '+c)
    check(not one('SELECT COUNT(*) FROM items LEFT JOIN orders USING(order_id) WHERE orders.order_id IS NULL'),'Orphan item')
    check(not one("""SELECT COUNT(*) FROM scores s LEFT JOIN orders o USING(order_id)
     WHERE o.order_id IS NULL OR estimated_at IS NULL OR delivered_at IS NULL OR order_status<>'delivered'
     OR s.is_late<>(date(delivered_at)>date(estimated_at))"""),'Score labels or order IDs disagree with the mart')
    d.executescript((HERE/'analysis.sql').read_text(encoding='utf8'))
    out.mkdir(exist_ok=True,parents=True)
    def export(name,query):
        cur=d.execute(query);write(out/(name+'.csv'),[c[0] for c in cur.description],cur)
    export('Recovery','SELECT * FROM recovery ORDER BY queue_rank')
    export('Uncertain','SELECT * FROM candidates WHERE uncertain=1 ORDER BY order_id')
    export('Delivery','''SELECT delivered_day,customer_state,COUNT(*) orders,SUM(late) late_orders,
        ROUND(SUM(gmv),2) delivered_gmv FROM outcomes GROUP BY 1,2 ORDER BY 1,2''')
    sellers=[]
    for r in d.execute('SELECT * FROM seller_counts WHERE orders>=30 ORDER BY seller_id'):
        lower=wilson(r['late_orders'],r['orders'])
        action='Review' if lower>r['platform_rate'] else ('Watch' if r['late_rate']>r['platform_rate'] else 'Routine')
        sellers.append([*r,lower,r['late_rate']-r['expected_rate'],action])
    write(out/'Sellers.csv','seller_id orders late_orders late_rate expected_rate platform_rate lower95 mix_gap flag'.split(),sellers)
    check(one('SELECT COUNT(*) FROM scoring')>0,'No holdout scores inside the evaluation dates')
    byday=[];results=[]
    for percent in [5,10,20]:
        query="""WITH slots AS (SELECT *,CAST(n_day*? / 100 AS INTEGER) AS k FROM ranked)
        SELECT purchase_day,COUNT(*) n,SUM(is_late) late,MAX(k) k,
         SUM(CASE WHEN model_rank<=k THEN is_late ELSE 0 END) caught,
         SUM(CASE WHEN promise_rank<=k THEN is_late ELSE 0 END) simple
        FROM slots GROUP BY 1 ORDER BY 1"""
        rows=d.execute(query,(percent,)).fetchall()
        for day,n,late,k,caught,simple in rows:
            byday.append([percent,day,n,late,k,caught,simple,k*late/n])
        n,late,k,caught,simple=[sum(r[i] for r in rows) for i in range(1,6)]
        rand=sum(r[3]*r[2]/r[1] for r in rows)
        results.append([percent,n,late,k,caught,simple,rand,ratio(caught,k),ratio(caught,late),
                        ratio(caught,rand),caught-simple,sum(r[3]==0 for r in rows)])
    write(out/'PolicyDay.csv','capacity purchase_day orders late_orders slots model_hits promise_hits random_expected'.split(),byday)
    cols='capacity orders late_orders slots model_hits promise_hits random_expected precision recall lift_vs_random extra_vs_rule zero_slot_days'.split()
    write(out/'Policy.csv',cols,results)
    policy=[dict(zip(cols,r)) for r in results]
    rec=[dict(r) for r in d.execute('SELECT * FROM recovery ORDER BY queue_rank')]
    stats=dict(source='SYNTHETIC TEST ONLY' if demo else 'Olist archive • historical replay',
       snapshot=snapshot,start=start,stop=stop,all_orders=one('SELECT COUNT(*) FROM orders'),
       delivered=one('SELECT COUNT(*) FROM outcomes'),late=one('SELECT COALESCE(SUM(late),0) FROM outcomes'),
       no_estimate=one('SELECT COUNT(*) FROM orders WHERE estimated_at IS NULL'),
       uncertain=one('SELECT COUNT(*) FROM candidates WHERE uncertain=1'),
       unresolved=len(rec),older=sum(r['days_overdue']>14 for r in rec),
       seller_checks=sum(r['owner']=='Seller check' for r in rec),
       carrier_traces=sum(r['owner']=='Carrier trace' for r in rec),
       queue_gmv=round(sum(r['gmv'] or 0 for r in rec),2),missing_gmv=sum(r['gmv'] is None for r in rec),
       single_orders=one('SELECT COUNT(*) FROM single_orders'),
       eligible_sellers=len(sellers),review=sum(r[-1]=='Review' for r in sellers),
       holdout_delivered=one("""SELECT COUNT(*) FROM orders,params WHERE order_status='delivered'
          AND delivered_at IS NOT NULL AND estimated_at IS NOT NULL AND date(purchased_at) BETWEEN start AND stop"""),
       policy=policy)
    check(stats['unresolved']==stats['carrier_traces']+stats['seller_checks'],'Queue does not tie out')
    check(stats['holdout_delivered']>=policy[1]['orders'],'Scored population larger than eligible set')
    (out/'summary.json').write_text(json.dumps(stats,indent=2,allow_nan=False),encoding='utf8')
    payload=json.dumps([stats,rec,sellers],allow_nan=False,ensure_ascii=False).replace('<','\\u003c')
    (out/'dashboard.html').write_text((HERE/'dashboard.template').read_text(encoding='utf8').replace('PAYLOAD_HERE',payload),encoding='utf8')
    a=policy[1]
    md=f"""# Delivery reliability | {stats['source']}

## Recovery on {snapshot}
{len(rec):,} unresolved orders • {stats['seller_checks']:,} seller checks • {stats['carrier_traces']:,} carrier traces.
Orders over 14 days late — {stats['older']:,}. Additional candidates excluded by final canceled or unavailable status — {stats['uncertain']:,}. The included queue has BRL {stats['queue_gmv']:,.2f} in known item value and {stats['missing_gmv']} missing amounts. This measures exposure. Loss is unknown.

## Seller review
{stats['review']} of {len(sellers)} eligible single-seller merchants warrant investigation. The screening rule cannot establish fault.

## Prevention | {start} to {stop}
{a['orders']:,} scored purchases from {stats['holdout_delivered']:,} delivered orders with both dates. Daily floor of 10% selects {a['slots']:,} orders. The model finds {a['model_hits']:,} late outcomes versus {a['promise_hits']:,} for shortest promise and {a['random_expected']:.2f} expected at random. This is a retrospective comparison conditional on eventual delivery. No intervention was run.
"""
    (out/'findings.md').write_text(md,encoding='utf8')
    print(md);d.close();return stats
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--demo',action='store_true')
    p.add_argument('--snapshot',default='2018-08-15');p.add_argument('--start',default='2018-05-01');p.add_argument('--stop',default='2018-08-22')
    a=p.parse_args()
    build(HERE/'demo' if a.demo else HERE.parent/'outputs',HERE/('example' if a.demo else 'results'),a.snapshot,a.start,a.stop,a.demo)
