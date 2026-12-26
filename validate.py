"""Independent pandas recomputation of the 12 answers from raw files (no SQL)."""
import pandas as pd, json
R='data/raw/'; o=pd.read_csv(R+'orders.csv'); print('Q11',(o.source_system=='legacy_pos').sum()); raw=len(o)
o['ts']=pd.to_datetime(o.created_at.str.replace('T',' ').str.rstrip('Z'))
o.loc[o.created_at.str.endswith('Z'),'ts']+=pd.Timedelta(hours=5,minutes=30)
alias={'bombay':'mumbai','bangalore':'bengaluru','blr':'bengaluru','gurgaon':'gurugram','hyd':'hyderabad'}
o['city']=o.city.str.strip().str.lower().replace(alias).str.title()
o=o.drop_duplicates('order_id'); print('Q10',raw-len(o))
o=o[~o.is_test]; rf=o[o.status=='REFUNDED']; amt=(-rf.gmv).groupby(rf.order_id.str[:-2]).sum()
d=o[o.status=='DELIVERED'].copy(); d['ref']=d.order_id.map(amt).fillna(0); print('Q1',len(d))
p=d[d.ts>='2026-09-28'].copy(); p['night']=p.ts.dt.hour<4
print('Q2',(p.gmv-p.ref).groupby(p.city).sum().sort_values(ascending=False).round(2).to_dict())
g=p.groupby('night')
print('Q3',100*p.night.mean()); print('Q4',g.gmv.mean().round(2).to_dict())
p['ot']=p.delivered_minutes<=p.promised_minutes; print('Q5',(100*p.groupby('night').ot.mean()).round(2).to_dict())
cost=json.load(open(R+'cost_sheet.json')); rc=pd.read_csv(R+'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
p['v']=cost['gross_margin_on_goods']*(p.gmv-p.discount)+p.delivery_fee-p.ts.dt.hour.map(rc)-cost['packaging_cost_per_order']
s=pd.read_csv(R+'stores.csv'); s=s[s.night_enabled]; nights=(p.ts.max().normalize()-pd.Timestamp('2026-09-28')).days+1
store=cost['night_store_cost_per_store_per_night_inr']*nights
v=p.groupby('night').v.sum(); k=p.night.value_counts()
print('Q6 night',(v[True]-store*len(s))/k[True],'day',v[False]/k[False])
n=p[p.night]; print('Q7',((n.groupby('city').v.sum()-store*s.city.value_counts())/n.city.value_counts()).sort_values().round(2).to_dict())
c=n.customer_id.value_counts(); print('Q8',100*(c>=2).mean()); print('Q9',(100*g.ref.sum()/g.gmv.sum()).to_dict())
e=pd.read_csv(R+'experiment_assignment.csv'); per=n.customer_id.map(e.set_index('customer_id').experiment_group).value_counts()/e.experiment_group.value_counts()
print('Q12',per.to_dict(),'lift',100*(per['free_delivery']/per['control']-1))
