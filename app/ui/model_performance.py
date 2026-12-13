"""Presentation-only dashboard for frozen, registered model evaluation."""
import base64
import math
from html import escape
import streamlit as st
from runtime import find_project_root
from views_v2_compat11 import read_registered_json, verified_path
from views_v3_compat11 import get_eligible_charts, MODEL_CATEGORIES

LABELS = {'average_precision':'Average precision','roc_auc':'ROC AUC','recall':'Recall','precision':'Precision','f1':'F1 score','balanced_accuracy':'Balanced accuracy','accuracy':'Accuracy','log_loss':'Log loss','brier_score':'Brier score'}
CSS = '''<style>
[data-testid="stMainBlockContainer"]:has(.c3-mp-head){max-width:none;padding:4rem 1rem .5rem!important;}
[data-testid="stMainBlockContainer"]:has(.c3-mp-head) [data-testid="stVerticalBlock"]{gap:.3rem!important;}
.c3-mp-head h1{font-size:24px;line-height:1.2;margin:0;padding:0;color:#f1f5f9}.c3-mp-head p,.c3-mp p{font-size:12px;line-height:1.35;margin:0;color:#aebbd0;padding:0}.c3-mp{display:grid;gap:8px;color:#f1f5f9;line-height:1.3}.c3-mp *{box-sizing:border-box}.mp-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.mp-panel{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:8px 10px;min-width:0}.mp-value{font-size:clamp(19px,2vw,26px);font-weight:600;margin:3px 0}.mp-label{font-size:12px;color:#cbd5e1}.mp-row{display:grid;grid-template-columns:1.15fr 1fr;gap:8px}.c3-mp h2{font-size:14px;line-height:1.25;margin:0 0 5px;padding:0}.mp-bars{display:grid;gap:5px}.mp-bar{display:grid;grid-template-columns:112px 1fr 45px;gap:6px;align-items:center;font-size:11px}.mp-track{height:7px;background:#334155;border-radius:2px}.mp-track i{display:block;height:7px;background:#79a9e4;border-radius:2px}.mp-matrix{display:grid;grid-template-columns:1fr 1fr;gap:5px;margin:5px 0}.mp-cell{padding:6px 8px;border:1px solid #42668f;background:#233852;border-radius:4px}.mp-cell.err{background:#342d38;border-color:#79575e}.mp-cell strong{display:block;font-size:20px}.mp-cell span{font-size:11px;color:#cbd5e1}.mp-model{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}.mp-model strong{font-size:13px;display:block}.mp-footer{font-size:10px;color:#aebbd0}.mp-insight{font-size:12px;margin:3px 0;color:#cbd5e1}.mp-img{width:100%;height:clamp(180px,calc(100vh - 360px),570px);object-fit:contain;display:block;background:#111827;border-radius:4px}
@media(max-width:950px){.mp-kpis,.mp-model{grid-template-columns:repeat(2,minmax(0,1fr))}.mp-row{grid-template-columns:1fr}}
@media(min-width:951px) and (max-height:680px){.mp-panel{padding:5px 8px}.c3-mp{gap:5px}.mp-row,.mp-kpis{gap:5px}.mp-value{font-size:21px}.mp-bars{gap:3px}.mp-cell{padding:4px 6px}.mp-cell strong{font-size:17px}.c3-mp-head h1{font-size:21px}}
</style>'''


def load_evaluation(root, config):
    source = read_registered_json(root, config['phase8_dependencies']['Phase7_Configuration'])
    evaluation = config['original_evaluation']
    if evaluation != source['original_evaluation']:
        raise ValueError('Frozen evaluation configuration mismatch.')
    inference = read_registered_json(root, config['application_inference_contract_artifact'])
    return evaluation, inference


def dashboard_html(evaluation, inference, final=True):
    m = evaluation['Final_Testing_Metrics' if final else 'Development_Validation_Metrics']
    for key in LABELS:
        if not math.isfinite(float(m[key])): raise ValueError('Non-finite registered metric.')
    cards = [('Average Precision',f"{m['average_precision']:.3f}",'Precision-recall ranking'),('ROC AUC',f"{m['roc_auc']:.3f}",'Discrimination'),('Recall',f"{m['recall']:.1%}",'Actual churn detected'),('Precision',f"{m['precision']:.1%}",'Predicted churn confirmed')]
    kpis = ''.join(f'<section class="mp-panel"><div class="mp-label">{a}</div><div class="mp-value">{b}</div><p>{c}</p></section>' for a,b,c in cards)
    bars = ''.join(f'<div class="mp-bar"><span>{LABELS[k]}</span><div class="mp-track"><i style="width:{100*m[k]:.3f}%"></i></div><span>{m[k]:.1%}</span></div>' for k in ('recall','precision','f1','balanced_accuracy','accuracy'))
    if final:
        matrix=evaluation['Final_Testing_Confusion_Matrix']; tn,fp,fn,tp=(int(matrix[k]) for k in ('True_Negatives','False_Positives','False_Negatives','True_Positives'))
        if min(tn,fp,fn,tp)<0 or tp+fn==0 or tp+fp==0 or not math.isclose(tp/(tp+fn),m['recall'],abs_tol=1e-8) or not math.isclose(tp/(tp+fp),m['precision'],abs_tol=1e-8): raise ValueError('Confusion matrix reconciliation failed.')
        cells=''.join(f'<div class="mp-cell {cls}"><span>{label}</span><strong>{n:,}</strong></div>' for label,n,cls in [('Actual non-churn → non-churn (TN)',tn,''),('Actual non-churn → churn (FP)',fp,'err'),('Actual churn → non-churn (FN)',fn,'err'),('Actual churn → churn (TP)',tp,'')])
        right=f'<h2>Confusion Matrix · Final Test</h2><div class="mp-matrix">{cells}</div><p>{tn+fp+fn+tp:,} evaluated snapshots · positive class: churn.</p>'
        benchmark=evaluation['Prevalence_Benchmark']; insights=[f'{tp:,} churn snapshots detected; {fn:,} missed.',f'{fp:,} non-churn snapshots flagged as churn.',f"Average precision is {benchmark['AP_Lift_Over_Prevalence']:.2f}× the prevalence benchmark."]
    else:
        test=evaluation['Final_Testing_Metrics']; right='<h2>Validation vs Final Test</h2>'+''.join(f'<div class="mp-insight">{LABELS[k]}: {m[k]:.3f} validation · {test[k]:.3f} test</div>' for k in ('average_precision','roc_auc','recall','precision','f1'))+'<p>Registered validation and test results; not a new evaluation.</p>'
        insights=[f"Recall is {m['recall']:.1%}; precision is {m['precision']:.1%}.",f"F1 score is {m['f1']:.3f}.",'Validation results are not independent final-test evidence.']
    model=[('Model',inference['Algorithm']),('Threshold',inference['Classification_Threshold']),('Predictors',inference['Predictor_Count']),('Calibration',inference['Calibration_Method'])]
    model_html=''.join(f'<div><p>{escape(a)}</p><strong>{escape(str(b))}</strong></div>' for a,b in model)
    insight_html=''.join(f'<div class="mp-insight">{escape(x)}</div>' for x in insights)
    return f'''<div class="c3-mp"><div class="mp-kpis">{kpis}</div><div class="mp-row"><section class="mp-panel"><h2>Classification Metrics</h2><div class="mp-bars">{bars}</div><p style="margin-top:7px">Log loss: {m['log_loss']:.3f} · Brier score: {m['brier_score']:.3f} (lower is better).</p></section><section class="mp-panel">{right}</section></div><div class="mp-row"><section class="mp-panel"><h2>Frozen Model Configuration</h2><div class="mp-model">{model_html}</div><p style="margin-top:8px">Historical evaluation only. No threshold changes or model retraining.</p></section><section class="mp-panel"><h2>Key Performance Insights</h2>{insight_html}</section></div><footer class="mp-footer">Previously recorded aggregate results · No held-out observations accessed · Public release not approved · Not production validation.</footer></div>'''


def render_library(root,config):
    charts=get_eligible_charts(root,config,MODEL_CATEGORIES)
    if not charts:
        st.warning('No figures meet the current automated selection requirements.'); return
    operations=[k for k in MODEL_CATEGORIES if any(c['Operation_ID']==k for c in charts)]
    a,b=st.columns([1,2]); op=a.selectbox('Analysis category',operations,format_func=lambda k:MODEL_CATEGORIES[k],key='mp_category')
    choices={c['Export_ID']:c for c in charts if c['Operation_ID']==op}; key=b.selectbox('Visualization',list(choices),format_func=lambda k:choices[k]['Title'],key='mp_chart_'+op)
    chart=choices[key]; path=verified_path(root,chart['Artifact']); title=escape(str(chart['Title']),quote=True); payload=base64.b64encode(path.read_bytes()).decode('ascii')
    st.html(f'<div class="c3-mp"><section class="mp-panel"><h2>{title}</h2><img class="mp-img" src="data:image/png;base64,{payload}" alt="{title}"><p>Original verified export · {len(charts)} eligible charts.</p></section></div>')
    with st.expander('Analytical source and provenance'):
        for label,k in [('Figure ID','Figure_ID'),('Operation','Operation_ID'),('Partition','Analytical_Partition'),('Units','Measurement_Units')]: st.write(label+':',chart[k])
        st.caption('Historical aggregate visualization. Public release is not approved.')


def render_model_performance(config):
    root=find_project_root()
    st.html(CSS+'<div class="c3-mp-head"><h1>Model Performance</h1><p>Frozen champion evaluation · historical validation and independent final-test results</p></div>')
    try:
        evaluation,inference=load_evaluation(root,config)
        view=st.segmented_control('Model performance view',['Final Test','Development Validation','Uncertainty','Chart library'],default='Final Test',selection_mode='single',key='mp_view',label_visibility='collapsed')
        if view=='Chart library': render_library(root,config)
        elif view=='Uncertainty':
            st.caption('Registered final-test bootstrap confidence intervals; no new computation.')
            rows=evaluation.get('Final_Testing_Confidence_Intervals',[])
            if rows:
                st.dataframe(rows,hide_index=True,width='stretch',height=340)
            else: st.info('Registered confidence intervals unavailable.')
            st.caption('All original interval fields are retained; scroll within the table to inspect them.')
        else: st.html(dashboard_html(evaluation,inference,view!='Development Validation'))
    except (OSError,ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as exc:
        st.error('Model performance evidence could not be verified. No unverified metrics displayed.'); st.caption(str(exc))
