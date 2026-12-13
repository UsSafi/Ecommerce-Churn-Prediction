"""Compact project documentation; existing registered guidance remains authoritative."""
from html import escape
import streamlit as st
from runtime import find_project_root
from views_v2_compat11 import read_registered_json
from views_v10_compat11 import (
    PAGE_GUIDANCE, RESPONSIBLE_USE, APPLICATION_LIMITATIONS, FAQ,
    get_application_summary, load_registered_limitations, get_page_guidance,
)

CSS = '''<style>
[data-testid="stMainBlockContainer"]:has(.ab-head){max-width:none;padding:3.5rem 1rem .5rem!important;}
[data-testid="stMainBlockContainer"]:has(.ab-head) [data-testid="stVerticalBlock"]{gap:.45rem!important;}
.ab-head h1{font-size:25px;line-height:1.2;padding:0;margin:0;color:#f1f5f9}
.ab-head p,.ab-note{font-size:12px;color:#aebbd0;margin:4px 0;line-height:1.4}
.ab-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:8px 0}
.ab-card,.ab-panel{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:10px 12px;min-width:0;overflow-wrap:anywhere}
.ab-card span,.ab-panel small{font-size:11px;color:#94a3b8}.ab-card strong{display:block;font-size:20px;line-height:1.3;color:#f1f5f9;font-weight:600}
.ab-panels{display:grid;grid-template-columns:1.1fr 1fr;gap:8px}.ab-panel h3{font-size:14px;color:#f1f5f9;margin:0 0 7px;padding:0}.ab-panel p{font-size:12px;color:#cbd5e1;line-height:1.45;margin:5px 0}.ab-row{display:flex;justify-content:space-between;align-items:baseline;gap:8px;border-bottom:1px solid #334155;padding:5px 0;font-size:12px;color:#cbd5e1}.ab-row:last-child{border:0}.ab-row strong{font-size:12px;font-weight:600;text-align:right}.ab-banner{border-left:3px solid #c5a36d;background:#1e293b;padding:7px 10px;color:#e2e8f0;font-size:12px;margin:8px 0;line-height:1.4}.ab-guide{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.ab-guide h3{font-size:13px}.ab-guide p{margin:2px 0}.ab-note{margin-top:8px}
@media(max-width:900px){.ab-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.ab-panels,.ab-guide{grid-template-columns:1fr}}
@media(max-height:720px){.ab-card,.ab-panel{padding:7px 10px}.ab-card strong{font-size:18px}.ab-row{padding:3px 0}.ab-head h1{font-size:23px}.ab-panel p{margin:3px 0}}
</style>'''


def e(value):
    return escape(str(value))


def cards(items):
    return '<div class="ab-grid">'+''.join(f'<div class="ab-card"><span>{e(k)}</span><strong>{e(v)}</strong></div>' for k,v in items)+'</div>'


def panel(title, body):
    return f'<section class="ab-panel"><h3>{e(title)}</h3>{body}</section>'


def rows(items):
    return ''.join(f'<div class="ab-row"><span>{e(k)}</span><strong style="color:{color}">{e(v)}</strong></div>' for k,v,color in items)


def permissions(s):
    def flag(key, yes, no):
        value=s[key]
        return (yes if value is True else no if value is False else 'Unverified', '#cbd5e1' if value is True else '#c5a36d')
    return [(label,*flag(key,yes,no)) for label,key,yes,no in [
        ('Synthetic prediction','Synthetic_Prediction_Enabled','Enabled','Disabled'),
        ('Real customer prediction','Real_Customer_Prediction_Enabled','Enabled','Disabled'),
        ('Financial assumptions','Financial_Assumptions_Hypothetical','Hypothetical','Unexpected policy'),
        ('Public release','Public_Release_Approved','Approved','Not approved'),
        ('Production deployment','Production_Deployment_Approved','Approved','Not approved')]]


def overview(s, inference):
    model_rows=[('Champion trial',s['Trial_ID'],'#e2e8f0'),('Calibration',s['Calibration'],'#e2e8f0'),('Observation window',f"{inference['Observation_Window_Days']} days",'#e2e8f0'),('Prediction horizon',f"{inference['Prediction_Horizon_Days']} days",'#e2e8f0')]
    st.html(cards([('Frozen model',s['Model']),('Approved predictors',s['Predictor_Count']),('Classification threshold',f"{s['Classification_Threshold']:.0%}"),('Prediction horizon',f"{inference['Prediction_Horizon_Days']} days")])+ '<div class="ab-panels">'+panel('Project purpose','<p>A local applied data science research application integrating historical analytics, predictive modeling, explainable AI and hypothetical retention economics.</p><p>Use the sidebar to navigate the eight application pages. Begin with Executive Overview.</p>')+panel('Model transparency',rows(model_rows))+panel('Operating permissions',rows(permissions(s)))+panel('Interpretation boundaries','<p>Historical predictive evidence does not establish causal retention effectiveness.</p><p>Hypothetical financial outcomes are not realized savings.</p><p>The original fitted model is preserved: no automatic retraining, recalibration or threshold optimization.</p>')+'</div><p class="ab-note">Research and educational use · Permissions governed by the registered project configuration.</p>')


def guide(config):
    st.html('<div class="ab-guide">'+''.join(panel(name,f'<p>{e(g["Purpose"])}</p><p><strong>How to use:</strong> {e(g["How_To_Use"])}</p><p><small>{e(g["Limitation"])}</small></p>') for name,g in PAGE_GUIDANCE.items())+'</div>')
    with st.expander('Local operation instructions'):
        st.write('Open PowerShell from the project root using the existing virtual environment.')
        st.code('& ".\\.venv\\Scripts\\python.exe" -m streamlit run '+config['application_entry_point']+' --theme.base dark --server.address 127.0.0.1',language='powershell')
        st.write('Open the local URL shown in the terminal. Press Ctrl+C to stop the application.')
        st.caption('Localhost binding is not a comprehensive security or access-control mechanism.')


def limitations(root, config):
    st.markdown('**Responsible AI and usage restrictions**')
    for rule in RESPONSIBLE_USE:
        st.write('• '+str(rule))
    st.markdown('**Registered research limitations and deferred analyses**')
    try:
        entries=load_registered_limitations(root,config['phase8_dependencies']['Visualization_Limitations'])
        st.caption(f'Registered limitation entries: {len(entries)}')
        st.dataframe(entries,hide_index=True,width='stretch')
    except (OSError,ValueError,KeyError,TypeError) as exc:
        st.error('Registered research limitations could not be verified or loaded. No substitute evidence is displayed.')
    st.markdown('**Application-specific limitations**')
    st.dataframe(APPLICATION_LIMITATIONS,hide_index=True,width='stretch')
    st.caption('Displaying a limitation does not imply it has been resolved.')


def help_view():
    st.html(panel('Financial interpretation','<p><strong>Financial Calculator:</strong> explores user-specified hypothetical campaign assumptions.</p><p><strong>Capacity and Scenario Explorer:</strong> retrieves registered hypothetical outcomes under complete economic assumptions.</p><p><strong>Net benefit:</strong> gross benefit minus intervention cost. <strong>ROI:</strong> net benefit relative to intervention cost. <strong>Break-even:</strong> conditions for nonnegative hypothetical net benefit.</p><p>Hypothetical outcomes are not realized savings or proof of causal retention effectiveness.</p>'))
    for question,answer in FAQ.items():
        with st.expander(str(question)):
            st.write(answer)


def render_about_limitations(config):
    st.html(CSS+'<header class="ab-head"><h1>About and Limitations</h1><p>E-commerce Customer Churn Prediction and Intelligent Retention System</p></header>')
    try:
        root=find_project_root()
        s=get_application_summary(config)
        inference=read_registered_json(root,config['application_inference_contract_artifact'])
    except (OSError,ValueError,KeyError,TypeError):
        st.error('Project summary or registered inference contract could not be verified.'); return
    st.html('<div class="ab-banner">Local research demonstration only. Real customer prediction, public release and production deployment remain disabled under the approved research scope.</div>')
    view=st.radio('Documentation view',['Overview','User guide','Limitations','FAQ & financial interpretation'],horizontal=True,label_visibility='collapsed',key='ab_view')
    if view=='Overview': overview(s,inference)
    elif view=='User guide': guide(config)
    elif view=='Limitations': limitations(root,config)
    else: help_view()
