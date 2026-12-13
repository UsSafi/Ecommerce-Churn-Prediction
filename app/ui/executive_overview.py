"""Executive overview: verified historical reports, presentation only."""
import base64
import csv
import io
import hashlib
from html import escape
from math import isfinite
import streamlit as st
from runtime import find_project_root
from views_v2_compat11 import read_registered_json

# SHA-256 fingerprints of the researcher-supplied analytical review files.
REPORTS = {'02_customer_eligibility_summary.csv': '1b93345ab788cedf0bb59ed142ba4ab3bc23f77691e9d07f1c53893c5fdd131e', '05_task04_monthly_growth_performance.csv': 'fc21dbcd580c5fd60a8607c9a6141fe0654cdd960a4a13e0ffba6090bc7e4526', '07_task10_class_imbalance.csv': '0a082588eba4bfe6e3bddf63cccdbd285f1cb46ab451060437fafd9c172d5810'}

def report(root, name):
    data = (root / 'reports' / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != REPORTS[name]:
        raise ValueError('Historical report fingerprint mismatch: ' + name)
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))

def metrics(root):
    customers = {r['Population_Category']: int(r['Unique_Customers']) for r in report(root, '02_customer_eligibility_summary.csv')}
    rows = report(root, '05_task04_monthly_growth_performance.csv')
    monthly = [(r['period_start'][:7], float(r['net_merchandise_value_gbp']), r['is_complete_period'].lower() == 'true') for r in rows]
    assert monthly and len({m[0] for m in monthly}) == len(monthly) and all(isfinite(m[1]) for m in monthly)
    monthly.sort()
    train, = [r for r in report(root, '07_task10_class_imbalance.csv') if r['Partition'] == 'Training']
    churn, non = int(train['Churn_Snapshots']), int(train['Non_Churn_Snapshots'])
    assert churn >= 0 and non >= 0 and churn + non == int(train['Total_Snapshots']) > 0
    return sum(customers.values()), customers['Purchase-Only Customers'] + customers['Purchase and Cancellation Customers'], monthly, churn, non

CSS = '''<style>
[data-testid="stMainBlockContainer"]:has(.c3-overview){max-width:none;padding:4rem 1rem .65rem!important;}
[data-testid="stMainBlockContainer"]:has(.c3-overview) [data-testid="stVerticalBlock"]{gap:.25rem!important;}
[data-testid="stMainBlockContainer"]:has(.c3-overview) [data-testid="stElementContainer"]:has(style):not(:has(.c3-overview)){margin:0;}
.c3-overview{display:grid;gap:clamp(5px,1vh,10px);color:#f1f5f9;font:inherit;line-height:1.25;}
.c3-overview *{box-sizing:border-box;}.c3-overview .c3-heading{position:static;background:transparent;min-height:0;}.c3-overview h1{font-size:24px;margin:0;padding:0;line-height:1.15}.c3-overview h2{font-size:14px;margin:0 0 4px;padding:0;line-height:1.2}.c3-overview p{font-size:11px;color:#aebbd0;margin:0;padding:0;line-height:1.3}.c3-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.c3-panel{min-width:0;background:#1e293b;border:1px solid #334155;border-radius:6px;padding:8px 10px;}.c3-value{font-size:clamp(19px,2.4vw,29px);font-weight:600;line-height:1.15;margin:4px 0}.c3-label{font-size:12px;color:#cbd5e1}.c3-row{display:grid;grid-template-columns:1.65fr 1fr;gap:8px}.c3-chart{height:clamp(145px,calc(100vh - 395px),310px);width:100%;display:block;object-fit:contain}.c3-model{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px;margin:6px 0}.c3-model strong{font-size:13px;display:block}.c3-footer{font-size:10px;color:#aebbd0}.c3-insight{font-size:11px;line-height:1.4;color:#cbd5e1;margin:2px 0}.c3-legend{font-size:11px;color:#cbd5e1;text-align:center;}
@media(max-width:900px){.c3-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.c3-row{grid-template-columns:1fr}.c3-chart{height:180px}.c3-model{grid-template-columns:repeat(2,1fr)}}
@media(min-width:901px) and (max-height:680px){.c3-overview h1{font-size:21px}.c3-panel{padding:5px 8px}.c3-overview{gap:5px}.c3-value{font-size:21px}.c3-chart{height:clamp(135px,calc(100vh - 390px),225px)}}
</style>'''

def revenue_svg(monthly):
    w,h=600,200
    lo=min(0,min(m[1] for m in monthly)); hi=max(m[1] for m in monthly)*1.08
    if hi<=lo: hi=lo+1
    x=lambda i: 57+i*525/max(1,len(monthly)-1)
    y=lambda v: 165-(v-lo)/(hi-lo)*148
    grid=''.join(f'<path d="M57 {y(lo+(hi-lo)*i/4):.1f} H582" stroke="#334155"/><text x="51" y="{y(lo+(hi-lo)*i/4)+4:.1f}" text-anchor="end">£{(lo+(hi-lo)*i/4)/1e6:.1f}m</text>' for i in range(5))
    lines=''.join(f'<path d="M{x(i-1):.1f} {y(monthly[i-1][1]):.1f} L{x(i):.1f} {y(m[1]):.1f}" stroke="#79a9e4" stroke-width="2.5" {"stroke-dasharray=\"5 4\"" if not (m[2] and monthly[i-1][2]) else ""}/>' for i,m in enumerate(monthly) if i)
    labels=''.join(f'<text x="{x(i):.1f}" y="187" text-anchor="middle">{escape(monthly[i][0])}</text>' for i in range(0,len(monthly),max(1,(len(monthly)-1)//4)))
    return f'<svg width="{w}" height="{h}" class="c3-chart" viewBox="0 0 {w} {h}" role="img" aria-label="Monthly net merchandise value in pounds"><g fill="#aebbd0" font-size="11">{grid}{labels}</g><g fill="none">{lines}</g></svg>'

def churn_svg(churn, non):
    total=churn+non; rate=churn/total
    return f'<svg width="300" height="200" class="c3-chart" viewBox="0 0 300 200" role="img" aria-label="{churn} churn and {non} non-churn training snapshots"><circle cx="150" cy="95" r="67" fill="none" stroke="#4b8bdb" stroke-width="23"/><circle cx="150" cy="95" r="67" fill="none" stroke="#c46b6b" stroke-width="23" pathLength="100" stroke-dasharray="{rate*100:.6f} {(1-rate)*100:.6f}" transform="rotate(-90 150 95)"/><text x="150" y="94" fill="#f1f5f9" font-size="26" text-anchor="middle">{rate:.1%}</text><text x="150" y="112" fill="#aebbd0" font-size="11" text-anchor="middle">Churn snapshots</text><text x="150" y="190" fill="#cbd5e1" font-size="12" text-anchor="middle">{total:,} training snapshots</text></svg>'

def chart_image(svg, alt):
    encoded = base64.b64encode(svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1).encode('utf-8')).decode('ascii')
    return f'<img class="c3-chart" src="data:image/svg+xml;base64,{encoded}" alt="{escape(alt, quote=True)}">'

def render_executive_overview(config):
    root=find_project_root()
    try:
        inference=read_registered_json(root,config['application_inference_contract_artifact'])
        total,eligible,monthly,churn,non=metrics(root)
    except (OSError, ValueError, KeyError, AssertionError, TypeError) as exc:
        st.error('Executive Overview evidence could not be verified. No unverified metrics displayed.')
        st.caption(str(exc))
        return
    rate=churn/(churn+non); net=sum(m[1] for m in monthly); peak=max((m for m in monthly if m[2]),key=lambda m:m[1])
    cards=[('Recorded Customers',f'{total:,}','Unique identified customers'),('Training Churn Rate',f'{rate:.2%}','Customer snapshots, not unique customers'),('Net Merchandise Value',f'£{net/1e6:.2f}M','All reported months, after cancellations'),('Training Non-Churn Rate',f'{1-rate:.2%}','Customer snapshots, not retention cohort')]
    kpis=''.join(f'<section class="c3-panel"><div class="c3-label">{escape(a)}</div><div class="c3-value">{escape(b)}</div><p>{escape(c)}</p></section>' for a,b,c in cards)
    model=''.join(f'<div><p>{escape(a)}</p><strong>{escape(str(b))}</strong></div>' for a,b in [('Model',inference['Algorithm']),('Threshold',inference['Classification_Threshold']),('Observation',f"{inference['Observation_Window_Days']} days"),('Horizon',f"{inference['Prediction_Horizon_Days']} days")])
    status='Synthetic prediction enabled; real customer prediction disabled.' if config['model_inference_authorized'] else 'Model inference disabled.'
    body=f'''<div class="c3-overview"><div class="c3-heading"><h1>Executive Overview</h1><p>Historical business performance and customer churn intelligence · {monthly[0][0]} to {monthly[-1][0]}</p></div><div class="c3-kpis">{kpis}</div><div class="c3-row"><section class="c3-panel"><h2>Monthly Net Merchandise Value</h2>{chart_image(revenue_svg(monthly), "Monthly net merchandise value in GBP")}<p>GBP · Dashed segments connect incomplete months.</p></section><section class="c3-panel"><h2>Training Churn Distribution</h2>{chart_image(churn_svg(churn,non), "Training churn distribution")}<div class="c3-legend"><span style="color:#e39494">●</span> Churn {churn:,} &nbsp; <span style="color:#79a9e4">●</span> Non-churn {non:,}</div></section></div><div class="c3-row"><section class="c3-panel"><h2>Predictive Model Summary</h2><div class="c3-model">{model}</div><p>{escape(status)}</p></section><section class="c3-panel"><h2>Key Business Insights</h2><div class="c3-insight">{eligible:,} of {total:,} recorded customers had eligible purchases.</div><div class="c3-insight">Peak complete month: {peak[0]} (£{peak[1]/1e6:.2f}M net).</div><div class="c3-insight">{churn:,} training snapshots carry a churn label.</div></section></div><footer class="c3-footer">Local research · Public release not approved · Predictive evidence does not establish causal intervention effectiveness.</footer></div>'''
    st.html(CSS+body)
