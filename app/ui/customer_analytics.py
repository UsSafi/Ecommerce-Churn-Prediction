"""Customer Analytics: read-only, fingerprint-verified historical evidence."""
import base64
import csv
import hashlib
import io
from html import escape
from math import isfinite

import streamlit as st
from runtime import find_project_root
from views_v2_compat11 import CATEGORIES, get_customer_charts, verified_path

REPORTS = {'05_task09_rfm_customer_segmentation_summary.md': '13a5d705030145e3c99b9293cd82ef4f94dfd4f13bf566fd36093ac1f50ee948', '05_task10_cohort_customer_retention_summary.md': '5e9bb78b4f92c1024a76eb7d3917a22e354ff4f05a986632d58f94e420fc1ef9', '05_task04_monthly_growth_performance.csv': 'fc21dbcd580c5fd60a8607c9a6141fe0654cdd960a4a13e0ffba6090bc7e4526'}


def read_report(root, name):
    data = (root / 'reports' / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != REPORTS[name]:
        raise ValueError(f'Report fingerprint mismatch: {name}')
    return data.decode('utf-8-sig')


def table_rows(text, heading):
    section = text.split('## ' + heading + '\n', 1)[1].split('\n## ', 1)[0]
    return [[c.strip() for c in line.strip().strip('|').split('|')]
            for line in section.splitlines() if line.startswith('|')][2:]


def number(value):
    return float(value.replace('GBP', '').replace(',', '').replace('%', '').strip())


def load_data(root):
    rfm = read_report(root, '05_task09_rfm_customer_segmentation_summary.md')
    cohort = read_report(root, '05_task10_cohort_customer_retention_summary.md')
    r = {a: number(b) for a,b,_ in table_rows(rfm,'RFM KPIs')}
    c = {a: number(b) for a,b,_ in table_rows(cohort,'Cohort KPIs')}
    segments = [(a,int(number(b)),number(e)) for a,b,_,_,e in table_rows(rfm,'Observed Segment Performance')]
    retention = [(a,int(number(b)),int(number(d)),number(e)) for a,b,d,e in table_rows(cohort,'Weighted Monthly Retention Reference')]
    monthly = [(row['period_start'][:7],int(row['eligible_purchasing_customers']),row['is_complete_period'].lower()=='true') for row in csv.DictReader(io.StringIO(read_report(root,'05_task04_monthly_growth_performance.csv')))]
    monthly.sort()
    n=int(r['Eligible RFM Customers'])
    if n <= 0 or sum(x[1] for x in segments)!=n or n!=c['Eligible Purchasing Customers'] or c['Repeat-Purchase Customers']+c['Single-Purchase Customers']!=n:
        raise ValueError('Customer population reconciliation failed')
    if not monthly or len({m[0] for m in monthly})!=len(monthly) or not all(m[1]>=0 for m in monthly):
        raise ValueError('Monthly data validation failed')
    if not all(0<=active<=eligible and abs(active/eligible*100-rate)<.011 for _,eligible,active,rate in retention):
        raise ValueError('Retention reconciliation failed')
    if not all(isfinite(v) for v in list(r.values())+list(c.values())):
        raise ValueError('Non-finite summary value')
    return r,c,segments,retention,monthly


CSS = '''<style>
[data-testid="stMainBlockContainer"]:has(.c3-ca-head){max-width:none;padding:4rem 1rem .5rem!important;}
[data-testid="stMainBlockContainer"]:has(.c3-ca-head) [data-testid="stVerticalBlock"]{gap:.3rem!important;}
.c3-ca-head h1{font-size:24px;line-height:1.2;margin:0;padding:0;color:#f1f5f9}.c3-ca-head p,.c3-ca p{font-size:11px;line-height:1.35;margin:0;color:#aebbd0;padding:0}.c3-ca{display:grid;gap:7px;color:#f1f5f9;line-height:1.3}.c3-ca *{box-sizing:border-box}.ca-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}.ca-panel{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:8px 10px;min-width:0}.ca-label{font-size:12px;color:#cbd5e1}.ca-value{font-size:clamp(19px,2vw,26px);font-weight:600;margin:3px 0}.ca-row{display:grid;grid-template-columns:1fr 1.1fr;gap:7px}.c3-ca h2{font-size:14px;line-height:1.25;margin:0 0 4px;padding:0}.ca-chart{width:100%;height:clamp(150px,calc(100vh - 410px),270px);object-fit:contain;display:block}.ca-retention{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:6px 0}.ca-retention strong{font-size:17px;display:block}.ca-track{height:4px;background:#334155;border-radius:2px;margin:4px 0}.ca-track i{display:block;height:4px;background:#79a9e4;border-radius:2px}.ca-insight{font-size:11px;line-height:1.45;color:#cbd5e1;margin:2px 0}.ca-footer{font-size:10px;color:#aebbd0}.ca-library-img{width:100%;height:clamp(210px,calc(100vh - 340px),620px);object-fit:contain;display:block;background:#111827;border-radius:4px}
@media(max-width:950px){.ca-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.ca-row{grid-template-columns:1fr}.ca-chart{height:225px}}
@media(min-width:951px) and (max-height:680px){.ca-panel{padding:5px 8px}.ca-chart{height:clamp(145px,calc(100vh - 405px),225px)}.ca-value{font-size:20px}.c3-ca{gap:5px}.c3-ca-head h1{font-size:21px}}
</style>'''


def svg_image(svg, alt):
    payload=base64.b64encode(svg.encode('utf-8')).decode('ascii')
    return f'<img class="ca-chart" src="data:image/svg+xml;base64,{payload}" alt="{escape(alt,quote=True)}">'


def monthly_chart(monthly):
    w,h=570,235
    ymax=max(m[1] for m in monthly)*1.1 or 1
    x=lambda i: 45+i*505/max(1,len(monthly)-1)
    y=lambda v: 202-180*v/ymax
    grid=''.join(f'<path d="M45 {y(ymax*i/4):.1f} H550" stroke="#334155"/><text x="39" y="{y(ymax*i/4)+4:.1f}" text-anchor="end">{ymax*i/4:,.0f}</text>' for i in range(5))
    lines=''.join(f'<path d="M{x(i-1):.1f} {y(monthly[i-1][1]):.1f} L{x(i):.1f} {y(m[1]):.1f}" stroke="#79a9e4" stroke-width="2.4" '+('stroke-dasharray="5 4"' if not(m[2] and monthly[i-1][2]) else '')+'/>' for i,m in enumerate(monthly) if i)
    indices=sorted(set([0,len(monthly)-1,*range(6,len(monthly)-1,6)]))
    labels=''.join(f'<text x="{x(i):.1f}" y="221" text-anchor="middle">{escape(monthly[i][0])}</text>' for i in indices)
    return svg_image(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><g font-size="11" fill="#aebbd0">{grid}{labels}</g><g fill="none">{lines}</g></svg>', 'Monthly eligible purchasing customers; incomplete months dashed')


def segment_chart(segments):
    ordered=sorted(segments,key=lambda t:t[1],reverse=True); mx=max(t[1] for t in ordered)
    bars=''
    for i,(label,count,share) in enumerate(ordered):
        y=10+i*27
        short=label.replace('Recent Single-Purchase Customers','Recent single-purchase')
        bars+=f'<text x="5" y="{y+14}" fill="#cbd5e1">{escape(short)}</text><rect x="189" y="{y}" width="{count/mx*235:.1f}" height="17" rx="2" fill="'+('#79a9e4' if label=='Champions' else '#4b8bdb')+f'"/><text x="{194+count/mx*235:.1f}" y="{y+14}" fill="#f1f5f9">{count:,}</text>'
    return svg_image(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 495 235"><g font-size="12">{bars}</g></svg>', 'RFM customer segments by customer count')


def dashboard_html(data):
    r,c,segments,retention,monthly=data
    cards=[('RFM Customers',f"{r['Eligible RFM Customers']:,.0f}",'Eligible segmentation population'),('Repeat Purchase Rate',f"{c['Observed Repeat-Purchase Percentage']:.2f}%",'At least two purchase events'),('Median Recency',f"{r['Median Recency']:,.0f} days",'Since last eligible purchase'),('Median Customer Value',f"£{r['Median Customer Monetary Value']:,.2f}",'Gross eligible purchase value')]
    kpis=''.join(f'<section class="ca-panel"><div class="ca-label">{escape(a)}</div><div class="ca-value">{escape(b)}</div><p>{escape(d)}</p></section>' for a,b,d in cards)
    ret=''.join(f'<div><p>{escape(a)}</p><strong>{rate:.2f}%</strong><div class="ca-track"><i style="width:{rate}%"></i></div><p>{active:,} / {eligible:,}</p></div>' for a,eligible,active,rate in retention)
    biggest=max(segments,key=lambda t:t[1]); champ=next(x for x in segments if x[0]=='Champions')
    return f'''<div class="c3-ca"><div class="ca-kpis">{kpis}</div><div class="ca-row"><section class="ca-panel"><h2>Monthly Purchasing Customers</h2>{monthly_chart(monthly)}<p>Unique within each month · incomplete months dashed.</p></section><section class="ca-panel"><h2>RFM Customer Segments</h2>{segment_chart(segments)}<p>Historical descriptive segments, not predicted risk.</p></section></div><div class="ca-row"><section class="ca-panel"><h2>Weighted Cohort Purchase Retention</h2><div class="ca-retention">{ret}</div><p>Eligible complete cohorts differ by age; first observed purchase is not necessarily acquisition.</p></section><section class="ca-panel"><h2>Key Customer Insights</h2><div class="ca-insight">{escape(biggest[0])} is the largest segment ({biggest[1]:,} customers).</div><div class="ca-insight">Champions contribute {champ[2]:.2f}% of eligible gross purchase value.</div><div class="ca-insight">{c['Single-Purchase Customers']:,.0f} customers made only one purchase; {r['Exploratory Reactivation Customers']:,.0f} are in exploratory reactivation segments.</div></section></div><footer class="ca-footer">Historical reports · RFM/cohort scope: 2009-12-02 to 2011-12-09 (exclusive) · Public release not approved · No causal retention claims.</footer></div>'''


def render_library(root,config):
    try:
        charts=get_customer_charts(root,config)
        if not charts:
            st.warning('No historical charts satisfy the current provenance checks.'); return
        categories=[key for key in CATEGORIES if any(x['Operation_ID']==key for x in charts)]
        a,b=st.columns([1,2])
        category=a.selectbox('Analysis category',categories,format_func=lambda k:CATEGORIES[k],key='ca_library_category')
        by_id={x['Export_ID']:x for x in charts if x['Operation_ID']==category}
        selected=b.selectbox('Visualization',list(by_id),format_func=lambda k:by_id[k]['Title'],key='ca_library_chart_'+category)
        chart=by_id[selected]
        path=verified_path(root,chart['Artifact'])
        payload=base64.b64encode(path.read_bytes()).decode('ascii')
        title=escape(str(chart['Title']),quote=True)
        st.html(f'<div class="c3-ca"><section class="ca-panel"><h2>{title}</h2><img class="ca-library-img" src="data:image/png;base64,{payload}" alt="{title}"><p>Original verified export · {len(charts)} eligible charts in library.</p></section></div>')
        with st.expander('Analytical source and provenance'):
            for label,key in [('Operation','Operation_ID'),('Figure ID','Figure_ID'),('Partition','Analytical_Partition'),('Units','Measurement_Units')]:
                st.write(label+':',chart[key])
            st.caption('Historical aggregate evidence. Public release not approved. Selection does not recalculate analysis; metadata checks do not replace manual visual or disclosure review.')
    except (OSError,ValueError,KeyError,TypeError) as exc:
        st.error('Chart evidence could not be verified.'); st.caption(str(exc))


def render_customer_analytics(config):
    root=find_project_root()
    st.html(CSS+'<div class="c3-ca-head"><h1>Customer Analytics</h1><p>Historical purchasing behavior, segmentation and cohort retention</p></div>')
    view=st.segmented_control('Customer analytics view',['Overview','Chart library'],default='Overview',selection_mode='single',key='ca_view',label_visibility='collapsed')
    if view=='Chart library':
        render_library(root,config)
    else:
        try:
            st.html(dashboard_html(load_data(root)))
        except (OSError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as exc:
            st.error('Customer analytics evidence could not be verified. No unverified metrics displayed.')
            st.caption(str(exc))
