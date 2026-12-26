import duckdb, pandas as pd
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
S=getSampleStyleSheet(); story=[]
def H(t): story.append(Paragraph(t,S['Heading2']))
def P(*t): story.extend(Paragraph(x,S['BodyText']) for x in t)
def cell(c): return c if isinstance(c,Flowable) else Paragraph(str(c),S['BodyText'])
def T(rows,w=None):
    t=Table([[cell(c) for c in r] for r in rows],colWidths=w,repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,'grey'),('BACKGROUND',(0,0),(-1,0),'#dde6f0'),('VALIGN',(0,0),(-1,-1),'TOP')])); story.append(t)
def img(n): story.append(Image(f'visuals/{n}.png',width=440,height=200))
story.append(Paragraph('CFO memo: Zippto night delivery',S['Title']))
H('Decision: MODIFY. Do not expand, and do not keep the service as it is.')
P('1. End night free delivery. 2. Keep nights in Bengaluru and Mumbai with a delivery fee. 3. Stop, or sharply shrink, nights in Gurugram and Hyderabad. Review after 4 weeks.')
H('Evidence (28 Sep to 22 Nov 2026)')
P('<b>1. Nights lose money.</b> Contribution is -Rs 21.52 per night order against +Rs 97.17 by day; total night loss about Rs 6.32 lakh. A night order earns Rs 48.71 before store cost, but store cost is Rs 70.23. Break-even needs about 47 orders per store per night; the actual average is 33.',
 '<b>2. The loss is concentrated.</b> Gurugram (-Rs 50.65) and Hyderabad (-Rs 52.14) per night order make up about Rs 5.29 lakh of the Rs 6.32 lakh. Bengaluru (-Rs 1.77) and Mumbai (-Rs 9.41) are closer to break-even.',
 '<b>3. Free delivery buys orders at a cost, and the effect faded.</b> Night orders per user rose 14.85%, but night contribution per user (before store cost) fell 31%. Weekly lift fell from 36.6% in week 9 to about 0% in week 16.')
H('Financial impact (estimate, per 8 weeks)')
P('Charging everyone and behaving like the control group, Bengaluru is about +Rs 75,000 and Mumbai about -Rs 6,000. Closing Gurugram and Hyderabad nights avoids about Rs 5.29 lakh of loss. Together: from -Rs 6.32 lakh to roughly +Rs 69,000. This assumes demand stays like the control group and that closed stores carry no exit cost.')
H('Risks and next steps')
P('Losing night customers may hurt brand or later habit (not testable here: day ordering did not differ meaningfully). City closures were not tested. Store cost assumed fully avoidable. Eight weeks is short.',
 'Next: remove the free-delivery offer; set a 47 orders per store-night threshold; test fewer night stores in one loss-making city before full closure.')
story.append(PageBreak())
story.append(Paragraph('Analysis report',S['Title']))
H('1. Executive summary and business problem'); P('The CFO believes nights burn cash; Growth believes they build a habit. On contribution margin the CFO is right today. We found no evidence that free delivery raises daytime ordering.')
H('2. Dataset'); P('340,249 raw order rows, 3 Aug to 22 Nov 2026 (16 weeks); 42,000 customers; 28 stores (16 night-enabled); 240 riders; experiment assignment; cost files.')
H('3. Data quality and cleaning')
T([['Issue','Rows affected','Fix'],['Duplicate order_id rows (only 1,133 + 42 were exact copies)','3,702 (3,579 orders, 123 refunds)','Keep one per order_id after IST conversion'],['City spellings (13 variants)','102,359 raw rows','Trim, lower-case, map to 4 cities'],['UTC timestamps (legacy_pos)','102,224 raw rows','Add 5h30m'],['Test orders (C_TEST_QA, GMV Rs 1)','900 after dedup','Exclude'],['Cancelled orders','8,661','Exclude'],['Refunds as negative rows (ID ends -R)','10,005 after dedup','Link to the original order; use its time and city'],['Missing delivered_minutes','Cancelled and refund rows only','No imputation'],['Missing promo_code','Orders without a promo','Left blank']],[210,125,160])
story.append(Spacer(1,6)); P('Row bridge: 340,249 raw - 3,702 duplicates = 336,547; - 900 test - 8,661 cancelled - 10,005 refund rows = <b>316,981</b> delivered orders.')
P('<b>Data flow</b>')
T([['1. Raw CSVs','2. SQL cleaning (IST, cities, duplicates)','3. Delivered orders + costs','4. Answers, experiment, dashboard, report']],[120,125,120,130])
H('4. Method and unit economics'); P('Net revenue = 22% x (GMV - discount) + delivery fee (as defined in cost_sheet.json). Contribution = net revenue - rider cost (by IST hour) - Rs 7 packaging - night store cost. Store cost = Rs 2,300 x 16 stores x 56 nights = Rs 20,60,800. No night-enabled store had a zero-order night. Refunds are not in the cost sheet formula, so they are excluded from the headline.')
T([['Per order (Rs)','Day','Night'],['GMV','575.30','475.08'],['Discount','11.73','10.84'],['Net revenue','138.99','113.71'],['Rider cost','34.81','58.00'],['Packaging','7.00','7.00'],['Store cost','0.00','70.23'],['Contribution','97.17','-21.52']],[200,80,80])
P('Refund sensitivity: if the whole refunded amount is also deducted, night is -34.44 and day 86.76. If only the 22% margin is deducted, night is -24.36 and day 94.88. The conclusion does not change. Every night hour (00-03) is negative, between -21.2 and -21.8.')
for n in ['night_vs_day','city_night_cm','hourly_cm']: img(n)
P('<b>Margin per order (Rs) by hour band and city</b>, since launch:')
h=pd.read_csv('reports/margin_by_hourband_city.csv')
T([list(h.columns)]+[[r[0]]+[f'{v:.2f}' for v in r[1:]] for r in h.values.tolist()],[120,90,90,90,90])
H('5. The 12 questions')
ans=['316,981','Bengaluru Rs 3,21,23,772; Mumbai Rs 2,91,64,027; Gurugram Rs 1,70,17,373; Hyderabad Rs 1,68,15,853','16.89%','Night Rs 475.08; day Rs 575.30','Night 80.31%; day 66.58%','Night -Rs 21.52; day Rs 97.17','Hyderabad (-Rs 52.14)','85.72% (7,687 of 8,968)','Night 2.719%; day 1.810%','3,702','102,224','Control 0.6501; free 0.7467; lift +14.85%']
qs=['Delivered orders','Net GMV by city','Night share','AOV','On-time %','Contribution per order','Worst night city','Night repeat rate','Refund rate','Duplicates removed','UTC rows','Experiment']
qq=[q.strip().replace('-- ','') for q in open('sql/02_questions.sql').read().split(';') if q.strip()]
P('Run sql/01_clean.sql first. Each row carries the query that produced the answer.')
import re
T([['#','Question and answer','Query']]+[[i+1,f'<b>{q}</b><br/>{ans[i]}',Preformatted(re.sub(r'^Q\d+\n','',qq[i]),S['Code'],maxLineLength=52)] for i,q in enumerate(qs)],[28,146,321])
H('6. Experiment')
e=pd.read_csv('reports/experiment.csv')
P('Users: control 20,902, free delivery 21,098 (sample ratio p=0.34). City mix p=0.49; pre-launch orders per user p=0.83. Welch t-tests, 95% CI for the difference (free minus control), per assigned user unless noted.')
T([['Metric','Control','Free','Lift %','95% CI of difference','p']]+[[r.metric,f'{r.control:.3f}',f'{r.free:.3f}',f'{r.lift_pct:.1f}',f'{r.ci_low:.3f} to {r.ci_high:.3f}',f'{r.p:.3g}'] for r in e.itertuples()],[140,55,55,40,135,70])
P('Conversion did not move significantly; the extra volume came from users ordering more often (orders per converter is descriptive, because converters are a post-treatment group). Weekly lift decayed, consistent with novelty, though eight weeks cannot prove the long-run effect. Night metrics use contribution before fixed store cost. total_cm also excludes store cost.')
img('experiment_weekly')
H('7. Dashboard'); P('Streamlit app (dashboard/app.py): KPI cards, filters for city, week, hour, day/night and group, city/store and hour drill-downs, and a rule-based ask-the-data box (keyword matching, not a language model).')
from pathlib import Path
for f in sorted(Path('visuals').glob('dash_*.png')): story.append(Image(str(f),width=460,height=288))
P('')
H('8. AI judgment'); P('AI (Claude) wrote the SQL, Python, dashboard and this report, and ran the analysis. Check: the 12 answers were recomputed by a second pandas script from raw files (src/validate.py) and matched. Both were written by the same AI, so this does not catch a wrong business definition.',
 '<b>Where AI was wrong:</b> its first refund check matched refunds to orders on identical order_id and reported all 10,128 refund rows as orphans. Refund IDs carry a -R suffix. After stripping it, every refund linked to a delivered order. Uncorrected, net GMV and refund rates would have been wrong.')
H('9. Bonus'); P('Night users placed 3.44 day orders each since launch, the same as other users (3.44), so there is no sign night users are heavier daytime users.','4-week night forecast (linear trend on the last 6 weeks): 3,491, 3,458, 3,425, 3,393 orders per week. It assumes no price or store changes and is only indicative.')
H('10. Limitations'); P('Synthetic or competition data may not reflect real behaviour. Contribution excludes fixed overheads other than night stores. Delivery-fee and closure estimates are scenarios, not experimental results. Randomisation was by user; the fee effect on revenue combines fee loss and behaviour.')
SimpleDocTemplate('reports/Zippto_Night_Owl_Report.pdf',pagesize=A4,leftMargin=50,rightMargin=50,topMargin=40,bottomMargin=40).build(story)
