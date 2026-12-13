"""Compact presentation of verified aggregate risk and retention evidence."""
import csv
import math
from html import escape
import streamlit as st
from runtime import find_project_root
from views_v2_compat11 import verified_path, read_registered_json, is_true
from views_v3_compat11 import render_chart_gallery
from views_v4_compat11 import RISK_CATEGORIES

CSS = '''<style>
.rr-head h1{font-size:25px;margin:0;padding:0;color:#f1f5f9;line-height:1.2}.rr-head p{font-size:12px;color:#94a3b8;margin:3px 0 0}.rr-wrap{display:grid;gap:8px;color:#e2e8f0;font-size:12px;line-height:1.35}.rr-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.rr-row{display:grid;grid-template-columns:1.25fr 1fr;gap:8px}.rr-panel{min-width:0;background:#1e293b;border:1px solid #334155;border-radius:6px;padding:10px 12px;overflow-wrap:anywhere}.rr-panel h2{font-size:14px;font-weight:600;margin:0 0 8px;padding:0;color:#f1f5f9}.rr-panel p{margin:4px 0;color:#aebbd0;font-size:11px}.rr-label{font-size:11px;color:#cbd5e1}.rr-value{font-size:23px;font-weight:600;color:#f1f5f9;line-height:1.2;margin:4px 0}.rr-bar{display:grid;grid-template-columns:68px minmax(0,1fr) 56px;align-items:center;gap:7px;margin:8px 0}.rr-track{height:10px;background:#334155;border-radius:2px;overflow:hidden}.rr-fill{display:block;height:100%;background:#79a9e4}.rr-pair{display:grid;grid-template-columns:1fr auto;gap:5px;margin:5px 0}.rr-bands{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}.rr-band{padding:7px 5px;border-radius:3px;color:#f1f5f9;text-align:center;font-size:11px}.rr-foot{font-size:10px;color:#aebbd0}.rr-table{width:100%;border-collapse:collapse;font-size:11px}.rr-table th,.rr-table td{text-align:left;padding:5px 4px;border-bottom:1px solid #334155}.rr-table th{color:#94a3b8;font-weight:500}.rr-table td{color:#e2e8f0}.rr-table tr:last-child td{border-bottom:0}
@media(max-width:850px){.rr-row{grid-template-columns:1fr}.rr-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(min-width:851px) and (max-height:680px){.rr-wrap,.rr-row,.rr-kpis{gap:5px}.rr-panel{padding:6px 9px}.rr-panel h2{margin-bottom:4px}.rr-bar{margin:5px 0}.rr-value{font-size:20px}.rr-head h1{font-size:22px}}
</style>'''
COLORS={'Low':'#426b60','Moderate':'#73643e','High':'#875a42','Critical':'#884f58'}

def load_table(root, manifest, name):
    entry=manifest['Tables'][name]
    if manifest.get('Aggregate_Only') is not True or entry.get('Contains_Individual_Records') is not False or entry.get('Public_Release_Approved') is not False:
        raise ValueError('Internal aggregate evidence required.')
    path=verified_path(root,entry['Artifact'])
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=entry['Columns'] or set(reader.fieldnames)&set(manifest['Forbidden_Columns']):
            raise ValueError('Registered aggregate schema mismatch.')
        rows=list(reader)
    if len(rows)!=entry['Rows'] or any(None in r or None in r.values() for r in rows): raise ValueError('Registered row mismatch.')
    keys=[tuple(r[k] for k in entry['Key_Columns']) for r in rows]
    if len(set(keys))!=len(keys): raise ValueError('Duplicate aggregate keys.')
    return rows

def number(row,key, gated=True):
    if gated and not is_true(row.get('Reporting_Eligible')): return None
    raw=row.get(key,'')
    if not str(raw).strip(): return None
    try: n=float(raw)
    except (ValueError,TypeError): return None
    return n if math.isfinite(n) else None

def fmt(n,kind='pct'):
    if n is None: return '—'
    if kind=='pct': return f'{n:.1%}'
    if kind=='count': return f'{n:,.0f}'
    return f'{n:.2f}×'

def card(label,value,desc):
    return f'<section class="rr-panel"><div class="rr-label">{escape(str(label))}</div><div class="rr-value">{escape(str(value))}</div><p>{escape(str(desc))}</p></section>'

def bar(label,n):
    width=max(0,min(100,n*100)) if n is not None else 0
    return f'<div class="rr-bar"><span>{escape(str(label))}</span><div class="rr-track"><i class="rr-fill" style="width:{width:.4f}%"></i></div><span>{fmt(n)}</span></div>'

def pair(label,value): return f'<div class="rr-pair"><span>{escape(str(label))}</span><strong>{escape(str(value))}</strong></div>'

def band_html(definitions):
    parts=[]
    for d in sorted(definitions,key=lambda x:x['Risk_Level']):
        label=d['Risk_Segment']; lo=float(d['Lower_Bound_Inclusive']); hi=float(d['Upper_Bound']); end=']' if d['Upper_Bound_Inclusive'] else ')'
        parts.append(f'<div class="rr-band" style="background:{COLORS.get(label,"#334155")}">{escape(label)}<br>[{lo:.0%}, {hi:.0%}{end}</div>')
    return '<div class="rr-bands">'+''.join(parts)+'</div>'

def overview_html(manifest,inference,rows):
    rows=sorted(rows,key=lambda r:int(r['Risk_Level']))
    eligible=[r for r in rows if is_true(r.get('Reporting_Eligible'))]
    total_values=[number(r,'Observations') for r in rows]; total=sum(total_values) if all(x is not None for x in total_values) else None
    hc=[number(r,'Population_Share') for r in rows if r['Risk_Segment'] in ('High','Critical')]; high=sum(hc) if len(hc)==2 and all(x is not None for x in hc) else None
    cards=''.join([card('Evaluated snapshots',fmt(total,'count'),'Development validation'),card('High + critical share',fmt(high),'Share of evaluated snapshots'),card('Decision threshold',fmt(float(inference['Classification_Threshold'])),'Binary classification'),card('Prediction horizon',f"{inference['Prediction_Horizon_Days']} days",inference['Algorithm'])])
    pop=''.join(bar(r['Risk_Segment'],number(r,'Population_Share')) for r in rows)
    churn=''.join(bar(r['Risk_Segment'],number(r,'Observed_Churn_Rate')) for r in rows)
    available=[(number(r,'Observed_Churn_Rate'),r['Risk_Segment']) for r in eligible if number(r,'Observed_Churn_Rate') is not None]
    insight='Observed rates unavailable or suppressed.'
    if available:
        v,name=max(available); insight=f'{name} has the highest reportable observed churn rate ({fmt(v)}).'
    return f'<div class="rr-wrap"><div class="rr-kpis">{cards}</div><div class="rr-row"><section class="rr-panel"><h2>Risk Segment Distribution</h2>{pop}<p>Population share · observations, not distinct customers.</p></section><section class="rr-panel"><h2>Observed Churn by Risk Segment</h2>{churn}<p>Historical observed churn rate within each band.</p></section></div><div class="rr-row"><section class="rr-panel"><h2>Registered Risk Bands</h2>{band_html(manifest["Risk_Definitions"])}<p>Probability ranges are distinct from the frozen binary decision threshold.</p></section><section class="rr-panel"><h2>Key Retention Insights</h2><div>{escape(insight)}</div><p>Prioritization is historical evidence, not proof of intervention effectiveness.</p></section></div><footer class="rr-foot">Development validation · aggregate research only · suppressed values remain missing · no automated treatment or production approval.</footer></div>'

def targeting_html(row,policy=None):
    if policy is None:
        metrics=[('Selected snapshots','Selected_Observations','count'),('Observed churn captured','Observed_Churn_Captured','count'),('Cumulative gain','Observed_Churn_Gain','pct'),('Observed lift','Observed_Lift','lift')]
        rates=[('Actual selected share','Actual_Selected_Fraction'),('Observed gain','Observed_Churn_Gain'),('Expected gain','Expected_Churn_Gain')]
    else:
        metrics=[('Allocated contacts','Allocated_Contacts','count'),('Observed churn captured','Observed_Churn_Captured','count'),('Capture rate','Observed_Churn_Capture_Rate','pct'),('Targeting lift','Observed_Targeting_Lift','lift')]
        rates=[('Capacity utilization','Capacity_Utilization'),('Observed capture rate','Observed_Churn_Capture_Rate'),('Expected capture rate','Expected_Churn_Capture_Rate')]
    cards=''.join(card(a,fmt(number(row,b),c),'Registered historical scenario') for a,b,c in metrics)
    bars=''.join(bar(a,number(row,b)) for a,b in rates)
    return f'<div class="rr-wrap"><div class="rr-kpis">{cards}</div><div class="rr-row"><section class="rr-panel"><h2>Targeting Performance</h2>{bars}</section><section class="rr-panel"><h2>Interpretation</h2><p>Gain is the proportion of observed churn captured. Lift compares targeting with the registered reference benchmark. Capture is not prevention.</p><p>Contact capacity is a historical planning constraint, not authorization to contact customers.</p></section></div><footer class="rr-foot">Historical aggregate evidence · random benchmark is an expectation · no treatment effect established.</footer></div>'

def safe_table(rows):
    # Never show non-reportable numerical evidence in aggregate tables.
    return [r if 'Reporting_Eligible' not in r or is_true(r['Reporting_Eligible']) else {k:(v if k in {'Reporting_Eligible','Reporting_Status','Risk_Segment','Risk_Level','Cutoff','Policy','Scenario_ID','Capacity_Fraction','Nominal_Capacity_Fraction'} else None) for k,v in r.items()} for r in rows]

def render_risk_retention(config):
    st.html(CSS+'<div class="rr-head"><h1>Risk and Retention</h1><p>Historical risk segmentation · targeting performance · retention planning</p><p style="font-size:10px;color:#94a3b8">Risk dashboard · redesigned interface</p></div>')
    view=st.segmented_control('Risk view',['Overview','Targeting','Strategies','Chart library'],default='Overview',key='rr_view',label_visibility='collapsed') or 'Overview'
    try:
        root=find_project_root()
        manifest=read_registered_json(root,config['phase8_dependencies']['Aggregate_Manifest'])
        inference=read_registered_json(root,config['application_inference_contract_artifact'])
        if manifest.get('Aggregate_Only') is not True or manifest.get('Public_Release_Approved') is not False: raise ValueError('Internal aggregate manifest required.')
        if view=='Overview':
            st.html(overview_html(manifest,inference,load_table(root,manifest,'risk_segments')))
        elif view=='Targeting':
            mode=st.segmented_control('Targeting mode',['Gains and lift','Policy capacity','Temporal evidence'],default='Gains and lift',key='rr_mode',label_visibility='collapsed') or 'Gains and lift'
            if mode=='Temporal evidence':
                choices={'Risk by cutoff':'temporal_risk','Risk bands by cutoff':'temporal_risk_segments','Policy capacity by cutoff':'temporal_capacity'}
                choice=st.selectbox('Evidence',list(choices),key='rr_temporal'); st.dataframe(safe_table(load_table(root,manifest,choices[choice])),hide_index=True,width='stretch',height=280); return
            name='capacity_gains_lift' if mode=='Gains and lift' else 'policy_capacity'; rows=load_table(root,manifest,name)
            if mode=='Policy capacity':
                policy=st.selectbox('Policy',list(dict.fromkeys(r['Policy'] for r in rows)),key='rr_policy'); rows=[r for r in rows if r['Policy']==policy]
            else: policy=None
            key='Nominal_Capacity_Fraction' if policy is None else 'Capacity_Fraction'
            choices={r[key]:r for r in rows}
            selected=st.selectbox('Contact capacity',list(choices),format_func=lambda x:fmt(float(x)),key='rr_capacity_'+name)
            st.html(targeting_html(choices[selected],policy))
            with st.expander('Registered scenario details'): st.dataframe(safe_table(rows),hide_index=True,width='stretch',height=240)
        elif view=='Strategies':
            rows=load_table(root,manifest,'retention_strategies'); parts=[]
            for r in rows:
                parts.append('<section class="rr-panel"><h2>'+escape(r['Risk_Segment'])+' · '+escape(r['Strategy'])+'</h2>'+pair('Suggested channel',r['Suggested_Channel'])+pair('Relative effort',r['Relative_Effort'])+'<p>'+escape(r['Suggested_Action'])+'</p><p>Objective: '+escape(r['Business_Objective'])+'</p></section>')
            st.html('<div class="rr-wrap"><div class="rr-row">'+''.join(parts[:2])+'</div><div class="rr-row">'+''.join(parts[2:])+'</div><footer class="rr-foot">Hypothetical strategies · effectiveness not validated · automatic treatment not authorized.</footer></div>')
            with st.expander('Registered policy definitions and business-use rules'):
                st.dataframe(load_table(root,manifest,'retention_policies'),hide_index=True,width='stretch',height=220)
                st.dataframe(load_table(root,manifest,'business_use_policy'),hide_index=True,width='stretch',height=220)
        else:
            render_chart_gallery(root,config,RISK_CATEGORIES,'rr_library')
            st.caption('Historical targeting does not establish actual churn prevention. Financial assumptions remain hypothetical.')
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        st.error('Registered risk evidence could not be loaded or verified. No unverified results displayed.')
        st.caption(str(exc))
