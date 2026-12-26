import duckdb, pandas as pd, numpy as np, re, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import stats
c=duckdb.connect(); c.execute(open('sql/01_clean.sql').read())
for i,q in enumerate([q for q in open('sql/02_questions.sql').read().split(';') if q.strip()],1):
    print(f'\nQ{i}\n',c.execute(q).df().to_string(index=False))
o=c.execute('select * from orders').df(); sn=c.execute('select * from store_nights').df()
e=c.execute('select * from experiment').df()
p=o[o.since_launch].copy(); p['var_cm']=p.net_revenue-p.rider_cost-p.packaging_cost
n=p[p.period=='night']
print('\nQUALITY', c.execute("select (select count(*) from raw) raw,(select count(*) from dedup) dedup,(select count(*) from dedup where is_test) test,(select count(*) from dedup where status='CANCELLED' and not is_test) cancelled,(select count(*) from dedup where status='REFUNDED') refunds,(select count(*) from raw where trim(city)<>city or city not in('Mumbai','Bengaluru','Gurugram','Hyderabad')) citybad").df().to_dict('records'))
# unit economics
w=p.groupby('period')[['gmv','discount','net_revenue','rider_cost','packaging_cost','var_cm','refund_amt','delivery_fee']].sum()
w['orders']=p.period.value_counts(); w['store_cost']=0.0; w.loc['night','store_cost']=sn.store_cost.sum(); w['cm']=w.var_cm-w.store_cost
print('\nWATERFALL\n',w.T.round(0).to_string(),'\nper order\n',(w.T/w.orders).round(2).to_string())
print('refund sensitivity cm/order: full',((w.cm-w.refund_amt)/w.orders).round(2).to_dict(),'margin only',((w.cm-.22*w.refund_amt)/w.orders).round(2).to_dict())
# allocate store-night cost to its orders
k=n.groupby(['store_id','order_date']).size().rename('k').reset_index(); k['order_date']=pd.to_datetime(k.order_date)
sn['order_date']=pd.to_datetime(sn.order_date); p['order_date']=pd.to_datetime(p.order_date)
p=p.merge(k,on=['store_id','order_date'],how='left'); p['alloc']=np.where(p.period=='night',2300/p.k,0); p['cm']=p.var_cm-p.alloc
print('zero-order store-nights',len(sn)-len(k),'of',len(sn),'store cost/night order',round(sn.store_cost.sum()/len(n),2))
hb=p.groupby('hr')[['var_cm','cm']].mean().round(2); print('\nHOUR\n',hb.T.to_string())
city=n.groupby('city').agg(orders=('gmv','size'),var=('var_cm','sum')).join(sn.groupby('city').store_cost.sum()); city['cm_po']=(city['var']-city.store_cost)/city.orders; print(city.round(2))
print('breakeven orders/store-night',round(2300/n.var_cm.mean(),1),'actual',round(len(n)/len(sn),1))
# experiment: per assigned user
u=e.set_index('customer_id')[['experiment_group']].copy()
def add(name,df,col=None):
    g=df.groupby('customer_id'); u[name]=(g[col].sum() if col else g.size()); u[name]=u[name].fillna(0)
night=p[p.period=='night']; day=p[p.period=='day']; pre=o[~o.since_launch]
add('pre_orders',pre); add('night_orders',night); add('day_orders',day); add('all_orders',p)
u['converted']=(u.night_orders>0).astype(float)
add('night_rev',night,'net_revenue'); add('night_cm',night,'var_cm'); add('total_cm',p,'var_cm')
a=u[u.experiment_group=='control']; b=u[u.experiment_group=='free_delivery']
res=[]
def test(m,x,y):
    d=y.mean()-x.mean(); se=np.sqrt(x.var()/len(x)+y.var()/len(y)); pv=stats.ttest_ind(y,x,equal_var=False).pvalue
    res.append((m,x.mean(),y.mean(),100*d/x.mean(),d-1.96*se,d+1.96*se,pv))
for m in ['pre_orders','night_orders','converted','night_rev','night_cm','day_orders','all_orders','total_cm']: test(m,a[m],b[m])
test('aov_night(per order)',night[night.experiment_group=='control'].gmv,night[night.experiment_group=='free_delivery'].gmv)
test('night_orders_per_converter',a[a.night_orders>0].night_orders,b[b.night_orders>0].night_orders)
res=pd.DataFrame(res,columns=['metric','control','free','lift_pct','ci_low','ci_high','p']); print('\nEXPERIMENT\n',res.to_string(index=False)); res.to_csv('reports/experiment.csv',index=False)
print('users',len(a),len(b),'SRM p',stats.chisquare([len(a),len(b)]).pvalue)
cust=pd.read_csv('data/raw/customers.csv').set_index('customer_id')
print('city balance p',stats.chi2_contingency(pd.crosstab(u.experiment_group,cust.city))[1])
nw=night.groupby(['week','experiment_group']).size().unstack(); nw['control']/=len(a); nw['free_delivery']/=len(b); nw['lift']=100*(nw.free_delivery/nw.control-1); print('\nWEEKLY\n',nw.round(4).to_string())
# bonus
nu=set(night.customer_id); pre_u=pre.groupby('customer_id').size()
idx=u.index; isn=idx.isin(nu)
print('BONUS day orders/user night-users vs others since launch',u.day_orders[isn].mean(),u.day_orders[~isn].mean(),'pre',u.pre_orders[isn].mean(),u.pre_orders[~isn].mean())
wk=night.groupby('week').size(); t=np.array(wk.index); s,i=np.polyfit(t[-6:],wk.values[-6:],1); fc=[s*x+i for x in range(17,21)]; print('weekly night',wk.to_dict(),'forecast',np.round(fc))
def save(name): plt.tight_layout(); plt.savefig(f'visuals/{name}.png',dpi=130); plt.close()
(w.T/w.orders).T[['net_revenue','var_cm','cm']].plot.bar(figsize=(7,3.2),rot=0,title='Per order (INR)'); plt.axhline(0,c='k',lw=.8); save('night_vs_day')
city.cm_po.sort_values().plot.bar(figsize=(7,3),rot=0,title='Night contribution per order by city (INR)'); save('city_night_cm')
hb.cm.plot.bar(figsize=(7,3),rot=0,title='Contribution per order by hour (INR)'); plt.axhline(0,c='k',lw=.8); save('hourly_cm')
nw[['control','free_delivery']].plot(figsize=(7,3),marker='o',title='Night orders per assigned user, by week'); plt.ylim(0); save('experiment_weekly')
keep=['order_id','customer_id','city','week','hr','period','since_launch','experiment_group','gmv','discount','refund_amt','net_revenue','rider_cost','packaging_cost','promised_minutes','delivered_minutes','store_id','order_date']
o[keep].to_parquet('data/orders_clean.parquet',index=False,compression='zstd')
sn.to_parquet('data/store_nights.parquet',index=False)

# M2: contribution margin per order, hour band x city (night includes allocated store cost)
p['hour_band']=pd.cut(p.hr,[-1,3,11,17,21,23],labels=['00-04 night','04-12 morning','12-18 afternoon','18-22 evening','22-24 late'])
hc=p.pivot_table(index='hour_band',columns='city',values='cm',aggfunc='mean',observed=True).round(2)
hc.to_csv('reports/margin_by_hourband_city.csv'); print('\nHOUR BAND x CITY\n',hc.to_string())
