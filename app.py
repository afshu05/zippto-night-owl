from pathlib import Path
import pandas as pd, streamlit as st, plotly.express as px
D=Path(__file__).resolve().parent.parent/'data'
st.set_page_config('Zippto Night Owl',layout='wide')
@st.cache_data
def load():
    o=pd.read_parquet(D/'orders_clean.parquet'); sn=pd.read_parquet(D/'store_nights.parquet')
    o['order_date']=pd.to_datetime(o.order_date); sn['order_date']=pd.to_datetime(sn.order_date)
    k=o[(o.period=='night')&o.since_launch].groupby(['store_id','order_date']).size().rename('k').reset_index()
    o=o.merge(k,on=['store_id','order_date'],how='left')
    o['store_cost']=(2300/o.k).where((o.period=='night')&o.since_launch,0)
    o['cm']=o.net_revenue-o.rider_cost-o.packaging_cost-o.store_cost
    o['on_time']=o.delivered_minutes<=o.promised_minutes
    return o,sn
o,sn=load()
st.title('Zippto Night Owl: are late-night orders making money?')
s=st.sidebar; s.header('Filters (empty = all)')
f=o
for col,label in [('city','City'),('week','Week'),('hr','Hour (IST)'),('period','Day / night'),('experiment_group','Experiment group')]:
    pick=s.multiselect(label,sorted(o[col].unique()))
    if pick: f=f[f[col].isin(pick)]
if s.checkbox('Since night launch only (weeks 9-16)',True): f=f[f.since_launch]
if f.empty: st.warning('No orders match these filters.'); st.stop()
n=f[f.period=='night']; cnt=n.customer_id.value_counts()
kpi=[('Orders',f'{len(f):,}'),('GMV',f'₹{f.gmv.sum()/1e7:.2f} Cr'),('Net revenue',f'₹{f.net_revenue.sum()/1e7:.2f} Cr'),('AOV',f'₹{f.gmv.mean():.0f}'),
     ('Contribution margin',f'₹{f.cm.sum()/1e5:,.2f} L'),('CM per order',f'₹{f.cm.mean():.2f}'),('Night repeat rate',f'{100*(cnt>=2).mean():.1f}%' if len(cnt) else 'n/a'),('On-time',f'{100*f.on_time.mean():.1f}%')]
for row in (kpi[:4],kpi[4:]):
    for c,(a,b) in zip(st.columns(4),row): c.metric(a,b)
def agg(by,d=f):
    g=d.groupby(by).agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),cm=('cm','sum'),cm_per_order=('cm','mean'),on_time=('on_time','mean'),refunds=('refund_amt','sum')).reset_index()
    g['on_time']*=100; g['refund_pct']=100*g.refunds/g.gmv; return g
def bar(d,x,y,title): st.plotly_chart(px.bar(d,x=x,y=y,title=title),width='stretch')
t1,t2,t3,t4=st.tabs(['Night vs day','City drill-down','Hours and weeks','Experiment'])
with t1:
    g=agg('period'); a,b=st.columns(2)
    with a: bar(g,'period','cm_per_order','Contribution per order (₹)'); bar(g,'period','on_time','On-time %')
    with b: bar(g,'period','aov','AOV (₹)'); bar(g,'period','refund_pct','Refund rate %')
    st.dataframe(g.round(2),hide_index=True)
with t2:
    g=agg('city'); a,b=st.columns(2)
    with a: bar(g,'city','gmv','GMV by city')
    with b: bar(g,'city','cm','Contribution margin by city')
    city=st.selectbox('Drill into city',sorted(f.city.unique()))
    st.dataframe(agg(['store_id','period'],f[f.city==city]).round(2),hide_index=True)
    st.caption(f'Store cost is included in CM. Night store-nights in data: {len(sn)}.')
with t3:
    h=agg('hr'); bar(h,'hr','orders','Orders by hour'); bar(h,'hr','cm_per_order','CM per order by hour')
    w=agg(['week','period']); st.plotly_chart(px.line(w,x='week',y='orders',color='period',markers=True,title='Weekly demand'),width='stretch')
    hr=st.selectbox('Drill into hour',sorted(f.hr.unique())); st.dataframe(agg('city',f[f.hr==hr]).round(2),hide_index=True)
with t4:
    users={'control':20902,'free_delivery':21098}
    x=o[(o.period=='night')&o.since_launch]
    w=x.groupby(['week','experiment_group']).size().rename('orders').reset_index(); w['per_user']=w.orders/w.experiment_group.map(users)
    st.plotly_chart(px.line(w,x='week',y='per_user',color='experiment_group',markers=True,title='Night orders per assigned user (all cities, not filtered)'),width='stretch')
    t=x.groupby('experiment_group').agg(night_orders=('gmv','size'),aov=('gmv','mean'),net_revenue=('net_revenue','sum'))
    t['per_user']=t.night_orders/pd.Series(users)
    t['cm_before_store_cost_per_user']=(x.net_revenue-x.rider_cost-x.packaging_cost).groupby(x.experiment_group).sum()/pd.Series(users)
    st.dataframe(t.round(3))

st.divider(); st.subheader('Ask the data')
st.caption('Rule-based, not AI. Ask about orders, GMV, AOV, margin, on-time or refunds, by city, hour or day/night. Uses the filters on the left.')
q=st.text_input('Question',placeholder='margin by city at night').lower()
if q:
    words={'margin':'cm_per_order','aov':'aov','gmv':'gmv','on-time':'on_time','on time':'on_time','refund':'refund_pct','order':'orders'}
    metric=next((v for k,v in words.items() if k in q),None)
    by=[c for k,c in [('city','city'),('hour','hr'),('week','week')] if k in q]
    if metric is None: st.info('I can answer: orders, GMV, AOV, margin, on-time, refunds.')
    else:
        d=f
        for name in o.city.unique():
            if name.lower() in q: d=d[d.city==name]; by=by or ['city']
        if 'night' in q and 'day' not in q: d=d[d.period=='night']
        if d.empty: st.info('No orders match.')
        else: st.dataframe(agg(by or ['period'],d)[(by or ['period'])+[metric]].round(2),hide_index=True)
