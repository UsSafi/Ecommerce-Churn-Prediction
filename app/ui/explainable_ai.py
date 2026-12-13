"""Presentation only: verified historical aggregate explanation evidence."""
import csv
import math
from html import escape
import streamlit as st
from runtime import find_project_root
from views_v2_compat11 import read_registered_json, verified_path
from views_v3_compat11 import get_eligible_charts, XAI_CATEGORIES

CSS = """<style>
[data-testid="stMainBlockContainer"]:has(.c3-xai-head){max-width:none;padding:4rem 1rem .5rem!important;}
[data-testid="stMainBlockContainer"]:has(.c3-xai-head) [data-testid="stVerticalBlock"]{gap:.35rem!important;}
.c3-xai-head h1{font-size:24px;line-height:1.25;margin:0;padding:0;color:#f1f5f9}.c3-xai-head p,.c3-xai p{font-size:12px;line-height:1.4;margin:0;padding:0;color:#aebbd0}.c3-xai{display:grid;gap:8px;color:#f1f5f9;line-height:1.35}.c3-xai *{box-sizing:border-box}.xa-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.xa-panel{min-width:0;background:#1e293b;border:1px solid #334155;border-radius:6px;padding:9px 11px}.xa-value{font-size:clamp(19px,2vw,26px);font-weight:600;margin:3px 0}.xa-label{font-size:12px;color:#cbd5e1}.xa-row{display:grid;grid-template-columns:1.45fr 1fr;gap:8px}.c3-xai h2{font-size:14px;line-height:1.3;margin:0 0 7px;padding:0}.xa-bars{display:grid;gap:6px}.xa-bar{display:grid;grid-template-columns:minmax(100px,1.1fr) minmax(70px,1fr) 65px;gap:8px;align-items:center;font-size:11px}.xa-track{position:relative;height:10px;background:#334155;border-radius:2px}.xa-track i{position:absolute;height:10px;background:#79a9e4;border-radius:2px}.xa-track i.neg{background:#c46b6b}.xa-note{font-size:11px;color:#aebbd0;margin-top:7px}.xa-insight{font-size:12px;color:#cbd5e1;margin:5px 0}.xa-status{display:grid;grid-template-columns:1fr auto;gap:5px;font-size:12px;color:#cbd5e1}.xa-status strong{color:#f1f5f9}.xa-foot{font-size:10px;color:#aebbd0}
@media(max-width:950px){.xa-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.xa-row{grid-template-columns:1fr}}
@media(min-width:951px) and (max-height:680px){.xa-panel{padding:5px 8px}.c3-xai,.xa-row,.xa-kpis{gap:5px}.xa-bars{gap:3px}.xa-value{font-size:20px}.c3-xai-head h1{font-size:21px}}
</style>"""
METHODS={
 'Global SHAP':('global_shap_importance','Mean absolute SHAP contribution to positive-class base-model probability'),
 'Native importance':('native_importance','Normalized native model importance'),
 'Permutation · AP':('permutation_ap_importance','Mean decrease in average precision after shuffling'),
 'Permutation · ROC AUC':('permutation_roc_importance','Mean decrease in ROC AUC after shuffling'),
}

def load_table(root, manifest, name):
    entry=manifest['Tables'][name]
    if manifest.get('Aggregate_Only') is not True or entry.get('Contains_Individual_Records') is not False or entry.get('Public_Release_Approved') is not False:
        raise ValueError('Aggregate-only internal evidence required.')
    path=verified_path(root,entry['Artifact'])
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames != entry['Columns'] or set(reader.fieldnames)&set(manifest['Forbidden_Columns']):
            raise ValueError('Registered aggregate schema mismatch.')
        rows=list(reader)
    if len(rows)!=entry['Rows'] or any(None in r or None in r.values() for r in rows):
        raise ValueError('Registered aggregate row mismatch.')
    keys=[tuple(r[k] for k in entry['Key_Columns']) for r in rows]
    if len(set(keys))!=len(keys): raise ValueError('Duplicate aggregate keys.')
    return rows

def ranked(rows):
    results=[]
    for r in rows:
        if not r['Importance'].strip(): continue
        n=float(r['Importance']); rank=int(float(r['Rank']))
        if not math.isfinite(n) or rank<1: raise ValueError('Invalid importance or rank.')
        results.append((rank,r['Feature'],n))
    return sorted(results,key=lambda x:x[0])

def cards_html(config,s):
    cards=[('Frozen model',config['frozen_champion_algorithm'],'Historical model'),('Approved predictors',len(config['approved_predictor_names']),'Original feature space'),('Supported features',s['Consistently_Supported_Features'],'Consistent evidence across methods'),('Explanation experiments',s['Verified_Explanation_Experiments'],'Verified experiments')]
    return '<div class="xa-kpis">'+''.join(f'<section class="xa-panel"><div class="xa-label">{escape(str(a))}</div><div class="xa-value">{escape(str(b))}</div><p>{escape(c)}</p></section>' for a,b,c in cards)+'</div>'

def bars_html(items):
    if not items: return '<p>No unsuppressed importance values available.</p>'
    lo=min(0,min(x[2] for x in items)); hi=max(0,max(x[2] for x in items)); span=hi-lo or 1
    zero=-lo/span*100
    return '<div class="xa-bars">'+''.join(f'<div class="xa-bar"><span>{escape(feature)}</span><div class="xa-track"><i class="{"neg" if val<0 else ""}" style="left:{min(zero,(val-lo)/span*100):.5f}%;width:{abs(val)/span*100:.5f}%"></i></div><span>{val:.4g}</span></div>' for _,feature,val in items)+'</div>'

def overview_html(config,manifest,method,rows):
    s=manifest['Reliability_Summary']; items=ranked(rows)[:8]; unit=METHODS[method][1]
    if method in ('Global SHAP','Native importance') and any(v<0 for _,_,v in ranked(rows)): raise ValueError('Unexpected negative absolute importance.')
    leading=f'{items[0][1]} ranks first in this registered method ({items[0][2]:.4g}).' if items else 'No unsuppressed ranked values available.'
    findings=s['Finding_Counts']; status=''.join(f'<span>{escape(k)}</span><strong>{int(v)}</strong>' for k,v in findings.items())
    return f'<div class="c3-xai">{cards_html(config,s)}<div class="xa-row"><section class="xa-panel"><h2>Top 8 Predictive Features · {escape(method)}</h2>{bars_html(items)}<div class="xa-note">{escape(unit)} · registered rank order · missing values omitted.</div></section><section class="xa-panel"><h2>Explanation Reliability</h2><div class="xa-status">{status}</div><div class="xa-note">{escape(s["Reliability_Status"])}</div><div class="xa-insight">{int(s["Mandatory_Technical_Gates"])} mandatory technical gates · {int(s["Verified_Attribution_Levels"])} verified attribution levels.</div><div class="xa-insight">Active explainer: {escape(s["Active_Explainer"])}</div></section></div><div class="xa-row"><section class="xa-panel"><h2>Key Explanation Insights</h2><div class="xa-insight">{escape(leading)}</div><div class="xa-insight">{int(s["Consistently_Supported_Features"])} predictors have consistent cross-method support.</div><p>Importance is not direction of effect, nor a causal intervention effect.</p></section><section class="xa-panel"><h2>Responsible Interpretation</h2><p>Development validation · aggregate evidence only. SHAP uses the base-model probability scale. Robustness review required; formal fairness not certified.</p></section></div><footer class="xa-foot">Internal research · no individual explanations or new held-out test access · public release and production deployment not approved.</footer></div>'

def render_library(root,config):
    charts=get_eligible_charts(root,config,XAI_CATEGORIES)
    if not charts: st.info('No eligible registered XAI charts.'); return
    ops=[k for k in XAI_CATEGORIES if any(c['Operation_ID']==k for c in charts)]
    a,b=st.columns([1,2]); op=a.selectbox('Analysis category',ops,format_func=XAI_CATEGORIES.get,key='xa_category')
    choices={c['Export_ID']:c for c in charts if c['Operation_ID']==op}; key=b.selectbox('Visualization',list(choices),format_func=lambda k:choices[k]['Title'],key='xa_chart_'+op)
    chart=choices[key]; path=verified_path(root,chart['Artifact'])
    import base64
    title=escape(str(chart['Title'])); payload=base64.b64encode(path.read_bytes()).decode('ascii')
    st.html(f'<div class="c3-xai"><section class="xa-panel"><h2>{title}</h2><img alt="{title}" src="data:image/png;base64,{payload}" style="display:block;width:100%;height:clamp(170px,calc(100vh - 350px),520px);object-fit:contain;background:#111827"><p>{len(charts)} eligible registered charts · original export.</p></section></div>')
    with st.expander('Analytical source and provenance'):
        for label,k in [('Figure ID','Figure_ID'),('Operation','Operation_ID'),('Partition','Analytical_Partition'),('Units','Measurement_Units')]: st.write(label+':',chart[k])
        st.caption('Internal aggregate evidence; public release not approved.')

def render_explainable_ai(config):
    root=find_project_root()
    st.html(CSS+'<div class="c3-xai-head"><h1>Explainable AI</h1><p>Historical predictive drivers · feature importance, SHAP and explanation reliability</p></div>')
    view=st.segmented_control('Explanation view',['Feature importance','Reliability','Chart library','Methods'],default='Feature importance',key='xa_view',label_visibility='collapsed')
    try:
        if view=='Chart library': render_library(root,config); return
        if view=='Methods':
            st.html('<div class="c3-xai"><section class="xa-panel"><h2>Native importance</h2><p>Importance derived from the model.</p></section><section class="xa-panel"><h2>Permutation importance</h2><p>Change in predictive performance when a feature is shuffled; negative decreases are possible.</p></section><section class="xa-panel"><h2>SHAP</h2><p>Feature contributions relative to a reference prediction, on the positive-class base-model probability scale. Mean absolute contributions measure magnitude, not direction.</p></section><section class="xa-panel"><h2>Limitations</h2><p>Historical aggregate explanations do not establish causal effects. Individual explanations and synthetic local examples are excluded. Deferred analyses remain applicable; robustness review required.</p></section></div>'); return
        manifest=read_registered_json(root,config['phase8_dependencies']['Aggregate_Manifest'])
        if manifest.get('Aggregate_Only') is not True or manifest.get('Public_Release_Approved') is not False: raise ValueError('Internal aggregate manifest required.')
        if view=='Reliability':
            s=manifest['Reliability_Summary']; st.html('<div class="c3-xai">'+cards_html(config,s)+'<section class="xa-panel"><h2>'+escape(s['Reliability_Status'])+'</h2><p>Technical validation passed; unresolved limitations remain. No formal fairness or production certification.</p></section></div>')
            choices={'Driver agreement':'driver_reliability','Ranking stability':'explanation_stability','Review findings':'reliability_findings','Business use policy':'business_use_policy','Business groups':'business_group_importance','Subgroup performance':'subgroup_performance'}
            name=st.selectbox('Registered evidence',list(choices),key='xa_reliability')
            st.dataframe(load_table(root,manifest,choices[name]),hide_index=True,width='stretch',height=240)
            st.caption('Original registered fields · blank values remain missing · scroll within table for details.'); return
        method=st.segmented_control('Importance method',list(METHODS),default='Global SHAP',key='xa_method',label_visibility='collapsed') or 'Global SHAP'
        rows=load_table(root,manifest,METHODS[method][0]); st.html(overview_html(config,manifest,method,rows))
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        st.error('Registered explanation evidence could not be loaded or verified. No unverified results displayed.'); st.caption(str(exc))
