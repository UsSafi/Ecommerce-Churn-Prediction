"""Compact synthetic prediction UI; original inference pipeline is reused."""
from html import escape
import streamlit as st
from views_v7_compat11 import (
    INPUT_RULES, SYNTHETIC_EXAMPLE, feature_group, read_registered_json,
    find_project_root, execute_prediction, predict_synthetic,
)

CSS = '''<style>
[data-testid="stMainBlockContainer"]:has(.c3-pred-head){max-width:none;padding:4rem 1rem .65rem!important;}
[data-testid="stMainBlockContainer"]:has(.c3-pred-head) [data-testid="stVerticalBlock"]{gap:.45rem!important;}
.c3-pred-head h1{font-size:24px;line-height:1.3;margin:0;padding:0;color:#f1f5f9}
.c3-pred-head p,.pred-muted{font-size:12px;color:#aebbd0;margin:0;line-height:1.4}
.pred-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0}
.pred-card,.pred-panel{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:9px 12px;min-width:0;color:#f1f5f9}
.pred-label{font-size:12px;color:#cbd5e1;line-height:1.35}.pred-value{font-size:clamp(17px,1.7vw,24px);font-weight:600;line-height:1.3;overflow-wrap:anywhere}
.pred-panel h2{font-size:14px;margin:0 0 6px;padding:0;line-height:1.3}.pred-panel p{font-size:12px;line-height:1.45;margin:4px 0}
.pred-result{display:grid;gap:8px}.pred-row{display:grid;grid-template-columns:1.15fr 1fr;gap:8px}.pred-spectrum{height:24px;display:flex;position:relative;margin:20px 5px 4px;border-radius:3px;isolation:isolate}.pred-band{width:25%;text-align:center;font-size:10px;line-height:24px;color:#f1f5f9}.pred-axis{display:flex;justify-content:space-between;font-size:10px;color:#aebbd0;margin:0 5px}.pred-marker{position:absolute;top:-5px;height:34px;width:3px;background:#f1f5f9;transform:translateX(-50%);z-index:2}.pred-threshold{position:absolute;top:-8px;height:40px;border-left:2px dashed #f1f5f9;z-index:1}.pred-note{font-size:11px;color:#aebbd0;line-height:1.4;margin-top:8px}.pred-warning{border-left:3px solid #c5a36d;padding:6px 9px;background:#272b32;font-size:12px;color:#e4d5bc;line-height:1.4}
[data-testid="stMainBlockContainer"]:has(.c3-pred-head) [data-testid="stExpander"] details summary{padding:.35rem .65rem!important;min-height:34px;}
@media(max-width:950px){.pred-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.pred-row{grid-template-columns:1fr}}
</style>'''

def esc(value):
    return escape(str(value))


def cards(items):
    return '<div class="pred-grid">'+''.join(f'<section class="pred-card"><div class="pred-label">{esc(label)}</div><div class="pred-value">{esc(value)}</div><div class="pred-muted">{esc(note)}</div></section>' for label,value,note in items)+'</div>'


def result_html(outcome):
    result=outcome['Result']; info=outcome['Interpretation']
    p=float(result['Churn_Probability'])*100; t=float(result['Classification_Threshold'])*100
    if not 0<=p<=100 or not 0<=t<=100: raise ValueError('Invalid probability or threshold')
    kpis=cards([('Churn probability',f'{p:.2f}%','Frozen model output'),('Classification',result['Classification'],'Threshold-based decision'),('Risk segment',result['Risk_Segment'],'Original risk segmentation'),('Decision threshold',f'{t:.2f}%','Frozen operating point')])
    bands=''.join(f'<div class="pred-band" style="background:{color}">{label}</div>' for label,color in [('Low','#426b60'),('Moderate','#73643e'),('High','#875a42'),('Critical','#884f58')])
    spectrum=f'<div class="pred-spectrum">{bands}<span class="pred-threshold" style="left:{t:.6f}%"></span><span class="pred-marker" style="left:{p:.6f}%"></span></div><div class="pred-axis"><span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span></div><div class="pred-note">Solid marker: {p:.2f}% · Dashed line: {t:.2f}% threshold. Bands are lower-inclusive and upper-exclusive except 100%.</div>'
    return f'<div class="pred-result">{kpis}<div class="pred-row"><section class="pred-panel"><h2>Churn Risk Spectrum</h2>{spectrum}</section><section class="pred-panel"><h2>Prediction Interpretation</h2><p>{esc(info["Summary"])}</p><p>{esc(info["Risk_Interpretation"])}</p></section></div><section class="pred-panel"><h2>Decision Support &amp; Limitations</h2><p>{esc(info["Decision_Support"])}</p><p>{esc(info["Limitation"])}</p></section></div>'


def render_churn_prediction(config):
    st.html(CSS)
    st.html('<header class="c3-pred-head"><h1>Churn Prediction</h1><p>Controlled synthetic prediction · Frozen model · Fictional inputs only</p></header>')
    st.html(cards([('Frozen model',config['frozen_champion_algorithm'],'No retraining'),('Approved predictors',len(INPUT_RULES['Feature_Schema']),'Validated input schema'),('Observation window','180 days','Historical features'),('Prediction horizon','90 days','Future churn window')]))
    st.html('<div class="pred-warning">Use fictional demonstration values only. Real customer prediction and public release remain disabled.</div>')
    if not config['model_inference_authorized']:
        st.warning('Model inference disabled by configuration.')
        return
    groups={}
    for record in INPUT_RULES['Feature_Schema']:
        groups.setdefault(feature_group(record['Feature']),[]).append(record)
    values={}
    with st.form('synthetic_feature_input'):
        st.caption('Fictional example prefilled. Expand a group to review or edit its values before submitting.')
        # Two columns of collapsed sections minimize the initial viewport height.
        cols=st.columns(2)
        for i,(group,records) in enumerate(groups.items()):
            with cols[i%2]:
                with st.expander(f'{group} ({len(records)})',expanded=False):
                    fields=st.columns(2)
                    for j,record in enumerate(records):
                        name=record['Feature']; label=name.replace('_',' ').capitalize(); default=SYNTHETIC_EXAMPLE[name]; target=fields[j%2]
                        if name in INPUT_RULES['Categorical_Values']:
                            choices=INPUT_RULES['Categorical_Values'][name]
                            values[name]=target.selectbox(label,options=choices,index=choices.index(default),key=f'feature_{name}')
                        elif record['Boolean']:
                            values[name]=target.selectbox(label,options=[False,True],index=int(bool(default)),key=f'feature_{name}')
                        else:
                            values[name]=target.text_input(label,value='' if default is None else str(default),key=f'feature_{name}')
        confirmed=st.checkbox('I confirm these are fictional demonstration inputs.',key='synthetic_input_confirmed')
        submitted=st.form_submit_button('Predict Churn (Synthetic)',type='primary',width='stretch')
    if submitted:
        if not confirmed:
            st.error('Confirm that the inputs are fictional.')
        else:
            try:
                root=find_project_root()
                contract=read_registered_json(root,config['controlled_prediction_contract_artifact'])
                with st.spinner('Running the frozen model...'):
                    outcome=execute_prediction(root,values,confirmed,contract,predict_synthetic)
                if outcome['Success']:
                    st.success(outcome['Message'])
                    st.html(result_html(outcome))
                    r=outcome['Result']
                    with st.expander('Model and prediction details'):
                        st.write('Model:',r['Model'])
                        st.write('Calibration:',r['Calibration_Method'])
                        st.write('Approved predictors:',len(INPUT_RULES['Feature_Schema']))
                        st.write('Observation window: 180 days')
                        st.write('Prediction horizon:',f"{r['Prediction_Horizon_Days']} days")
                        st.write('Input scope: Fictional demonstration')
                else:
                    st.error(outcome['Message']); st.caption(f"Status: {outcome['Error_Code']}")
            except Exception:
                st.error('The prediction workspace could not complete this request.'); st.caption('Status: SYSTEM_ERROR')
    st.caption('Fictional demonstrations only. Predictions are not persisted by this page. Real customer prediction, public release and production deployment remain disabled.')
