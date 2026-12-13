"""Compact financial presentation; existing calculator and scenario engine retained."""
from decimal import Decimal
from html import escape
import math
import streamlit as st
import plotly.graph_objects as go
from runtime import find_project_root
from views_v8_compat11 import DEFAULT_ASSUMPTIONS, calculate_financial_scenario, format_money, format_percentage
from views_v9_compat11 import (load_scenarios, list_assumptions, select_assumptions,
    select_scenario, compare_capacities, compare_policies, format_value, assumption_label)

CSS = '''<style>
[data-testid="stMainBlockContainer"]:has(.fs-head){max-width:none;padding:3.5rem 1rem .5rem!important;}
[data-testid="stMainBlockContainer"]:has(.fs-head) [data-testid="stVerticalBlock"]{gap:.35rem!important;}
[data-testid="stMainBlockContainer"]:has(.fs-head) [data-testid="stForm"]{padding:.65rem!important;}
[data-testid="stMainBlockContainer"]:has(.fs-head) [data-testid="stWidgetLabel"] p{font-size:12px!important;line-height:1.2!important;}
[data-testid="stMainBlockContainer"]:has(.fs-head) [data-testid="stNumberInput"] input{font-size:14px;}
.fs-panel{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:10px 12px;}
.fs-panel h3{font-size:14px;margin:0 0 8px;color:#f1f5f9;}
.fs-barrow{display:grid;grid-template-columns:105px minmax(0,1fr) 100px;align-items:center;gap:8px;margin:9px 0;font-size:12px;color:#cbd5e1;}
.fs-track{position:relative;height:15px;background:#111827;border-radius:3px;overflow:hidden;}
.fs-track:after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1px;background:#94a3b8;}
.fs-bar{position:absolute;top:2px;height:11px;border-radius:2px;}
.fs-barvalue{text-align:right;font-variant-numeric:tabular-nums;}
.fs-head h1{font-size:25px;line-height:1.2;margin:0;padding:0;color:#f1f5f9}.fs-head p,.fs-note{font-size:12px;color:#aebbd0;margin:3px 0;line-height:1.4}.fs-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.fs-card{background:#1e293b;border:1px solid #334155;border-radius:6px;padding:8px 11px;min-width:0;overflow-wrap:anywhere}.fs-calculator-cards .fs-grid{grid-template-columns:repeat(2,minmax(0,1fr));}.fs-card span{font-size:11px;color:#cbd5e1}.fs-card strong{display:block;font-size:21px;line-height:1.3;color:#f1f5f9;font-weight:600}.fs-card small{font-size:10px;color:#94a3b8}.fs-status{border-left:3px solid #79a9e4;padding:5px 9px;background:#1e293b;font-size:12px;color:#e2e8f0}.fs-details{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.fs-details div{padding:5px 8px;border:1px solid #334155;border-radius:4px;font-size:12px;color:#e2e8f0}.fs-details span{display:block;color:#94a3b8;font-size:11px}@media(max-width:850px){.fs-grid,.fs-details{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-height:700px){.fs-card{padding:5px 9px}.fs-card strong{font-size:18px}.fs-head h1{font-size:22px}}
</style>'''

def cards(items):
    return '<div class="fs-grid">'+''.join(f'<div class="fs-card"><span>{escape(str(a))}</span><strong>{escape(str(b))}</strong><small>{escape(str(c))}</small></div>' for a,b,c in items)+'</div>'

def details(items):
    st.html('<div class="fs-details">'+''.join(f'<div><span>{escape(str(a))}</span>{escape(str(b))}</div>' for a,b in items)+'</div>')

def note(text):
    st.html(f'<p class="fs-note">{escape(text)}</p>')

def chart(fig, key, height=210):
    fig.update_layout(template='plotly_dark', height=height, margin=dict(l=8,r=8,t=10,b=8), paper_bgcolor='#1e293b',plot_bgcolor='#1e293b',font=dict(size=11,color='#cbd5e1'),showlegend=False)
    fig.update_yaxes(gridcolor='#334155',zerolinecolor='#94a3b8',tickprefix='£',automargin=True)
    fig.update_xaxes(automargin=True)
    st.plotly_chart(fig,width='stretch',key=key,config={'displayModeBar':False})

def financial_bars(result):
    values=[float(result['Expected_Gross_Benefit']),-float(result['Total_Intervention_Cost']),float(result['Expected_Net_Benefit'])]
    scale=max(1,*map(abs,values))
    rows=[]
    for label,value,color in zip(('Gross benefit','Intervention cost','Net benefit'),values,('#79a9e4','#8491a3','#5ba88a' if values[2]>=0 else '#c46b6b')):
        width=abs(value)/scale*50
        left=50 if value>=0 else 50-width
        rows.append(f'<div class="fs-barrow"><span>{label}</span><div class="fs-track"><div class="fs-bar" style="left:{left:.4f}%;width:{width:.4f}%;background:{color}"></div></div><span class="fs-barvalue">{escape(f'£{value:,.2f}')}</span></div>')
    st.html('<section class="fs-panel"><h3>Hypothetical financial outcomes</h3>'+''.join(rows)+'<p class="fs-note">Costs are shown as negative outflows. Center line = £0.</p></section>')


def calculator(config):
    if not (config.get('financial_calculator_authorized') is True or config.get('financial_calculator_completed') is True):
        st.error('Financial calculator is not authorized.'); return
    d=DEFAULT_ASSUMPTIONS
    left,right=st.columns([1,1.55],gap='small')
    with left:
        st.markdown('**Campaign assumptions**')
        with st.form('fs_calculator'):
            a,b=st.columns(2)
            contacts=a.number_input('Contacts',0,1_000_000_000,value=int(d['contacts']),step=50)
            probability=b.number_input('Churn probability (%)',0.0,100.0,value=float(d['churn_probability']*100),step=1.0)
            effectiveness=a.number_input('Effectiveness (%)',0.0,100.0,value=float(d['retention_effectiveness']*100),step=1.0)
            margin=b.number_input('Retained margin (£)',0.0,1_000_000_000.0,value=float(d['contribution_margin']),step=5.0)
            cost=a.number_input('Cost per contact (£)',0.0,1_000_000_000.0,value=float(d['cost_per_contact']),step=1.0)
            submitted=st.form_submit_button('Calculate scenario',type='primary',width='stretch')
        note('Prefilled assumptions are illustrative, not historical measurements.')
    with right:
        if submitted or 'fs_result' not in st.session_state:
            st.session_state.pop('fs_result',None)
            try:
                st.session_state['fs_result']=calculate_financial_scenario(contacts=contacts,churn_probability=Decimal(str(probability))/100,retention_effectiveness=Decimal(str(effectiveness))/100,contribution_margin=margin,cost_per_contact=cost)
            except (ValueError,ArithmeticError):
                st.error('Financial calculation failed. Check the supplied assumptions.'); return
        r=st.session_state.get('fs_result')
        if r is None:
            st.html('<div class="fs-card"><strong>Scenario results</strong><span>Set your hypothetical assumptions and calculate to view estimated costs, benefits, ROI and break-even conditions.</span></div>')
        else:
            st.html('<div class="fs-calculator-cards">'+cards([('Net benefit',format_money(r['Expected_Net_Benefit']),'Hypothetical'),('ROI',format_percentage(r['Hypothetical_ROI_Percent']),'Hypothetical'),('Gross benefit',format_money(r['Expected_Gross_Benefit']),'Before intervention cost'),('Intervention cost',format_money(r['Total_Intervention_Cost']),'Campaign cost')])+'</div>')
            values=[float(r['Expected_Gross_Benefit']),-float(r['Total_Intervention_Cost']),float(r['Expected_Net_Benefit'])]
            financial_bars(r)
            details([('Expected churners',f"{r['Expected_Churn_In_Contacts']:,.2f}"),('Expected prevented churn',f"{r['Expected_Prevented_Churn']:,.2f}"),('Contacts',f"{r['Contacts']:,}")])
            status='No campaign contacts selected.' if r['Status']=='No campaign' else ('Positive hypothetical net benefit.' if values[2]>0 else 'Hypothetical costs exceed benefit.' if values[2]<0 else 'Hypothetical break-even.')
            st.html(f'<div class="fs-status">{escape(status)} · based on initial or last submitted assumptions.</div>')
            if r['Total_Intervention_Cost']==0: note('ROI and benefit-cost ratio are undefined at zero cost.')
    if r is not None:
        with st.expander('Break-even analysis and additional outcomes'):
            e=r['Break_Even_Effectiveness']; m=r['Break_Even_Margin']; ratio=r['Benefit_Cost_Ratio']
            details([('Break-even effectiveness','Not attainable' if e is None else format_percentage(e,fraction=True)),('Break-even margin','Not attainable' if m is None else format_money(m)),('Break-even cost per contact',format_money(r['Break_Even_Cost_Per_Contact'])),('Contacts',f"{r['Contacts']:,}"),('Expected churners',f"{r['Expected_Churn_In_Contacts']:,.2f}"),('Expected prevented churn',f"{r['Expected_Prevented_Churn']:,.2f}"),('Benefit-cost ratio','Undefined' if ratio is None else f'{ratio:,.2f}x'),('Net benefit per contact',format_money(r['Net_Benefit_Per_Contact'])),('Cost per expected retention',format_money(r['Cost_Per_Expected_Retention'])),('Assumed churn probability',format_percentage(r['Assumed_Churn_Probability'],fraction=True)),('Retention effectiveness',format_percentage(r['Retention_Effectiveness'],fraction=True))])
            if not r['Break_Even_Feasible_Within_100_Percent']: st.warning('Break-even cannot be achieved through effectiveness alone under these assumptions.')
            note('Expected counts may be fractional. Break-even conditions are theoretical for zero contacts.')
    with st.expander('Financial methodology'):
        st.markdown('Expected prevented churn = contacts × churn probability × effectiveness. Gross benefit = expected prevented churn × retained contribution margin. Intervention cost = contacts × cost per contact. Net benefit = gross benefit − intervention cost. ROI = net benefit ÷ cost × 100 (undefined at zero cost).')
        note('This simplified model excludes additional costs, timing effects and unmodeled uncertainty. No predictive model or individual records are accessed.')

def explorer(config):
    if not (config.get('capacity_scenario_exploration_authorized') is True or config.get('capacity_scenario_exploration_completed') is True):
        st.error('Scenario exploration is not authorized.'); return
    try:
        frame=load_scenarios(find_project_root()); choices=list_assumptions(frame).to_dict('records')
        if not choices: raise ValueError('No registered scenarios')
    except Exception:
        st.error('Registered financial scenarios are unavailable or could not be verified.'); return
    a,b,c=st.columns([2,1.2,1],gap='small')
    idx=a.selectbox('Economic assumption combination',list(range(len(choices))),format_func=lambda i:assumption_label(choices[i]),key='fs_assumptions')
    active=choices[idx]; subset=select_assumptions(frame,active)
    policies=sorted(subset['Policy'].unique().tolist())
    if not policies: st.warning('No eligible policies for these assumptions.'); return
    policy=b.selectbox('Retention policy',policies,key=f'fs_policy_{idx}')
    caps=sorted(subset.loc[subset['Policy'].eq(policy),'Capacity_Fraction'].unique().tolist())
    if not caps: st.warning('No eligible capacities for this policy.'); return
    cap=c.selectbox('Contact capacity',caps,format_func=lambda v:f'{v:.0%}',key=f'fs_capacity_{idx}_{policies.index(policy)}')
    r=select_scenario(subset,policy,cap)
    st.html(cards([(label,format_value(r[field],style),'Registered hypothetical outcome') for label,field,style in [('Net benefit','Expected_Net_Benefit','money'),('ROI','Hypothetical_ROI_Percent','percentage'),('Allocated contacts','Allocated_Contacts','number'),('Expected prevented churn','Expected_Prevented_Churn','number')]]))
    capacity=compare_capacities(subset,policy); policies_frame=compare_policies(subset,cap)
    a,b=st.columns(2,gap='small')
    with a:
        st.markdown('**Net benefit by capacity**')
        fig=go.Figure(go.Scatter(x=capacity['Capacity_Fraction']*100,y=capacity['Expected_Net_Benefit'],mode='lines+markers',connectgaps=False,line=dict(color='#79a9e4'))); fig.update_xaxes(ticksuffix='%'); chart(fig,'fs_capacity_chart',190)
    with b:
        st.markdown('**Net benefit by policy**')
        vals=policies_frame['Expected_Net_Benefit']; fig=go.Figure(go.Bar(x=policies_frame['Policy'],y=vals,marker_color=['#64748b' if v!=v else '#5ba88a' if v>=0 else '#c46b6b' for v in vals])); chart(fig,'fs_policy_chart',190)
    with st.expander('Selected assumptions, outcomes and comparison tables'):
        details([('Economic scenario',active['Economic_Scenario']),('Cost per contact',format_value(active['Cost_Per_Contact'],'money')),('Assumed effectiveness',f"{active['Retention_Effectiveness']:.2%}"),('Retained margin',format_value(active['Retained_Contribution_Margin'],'money')),('Expected churners',format_value(r['Expected_Churn_In_Contacts'],'number')),('Gross benefit',format_value(r['Expected_Gross_Benefit'],'money')),('Intervention cost',format_value(r['Total_Intervention_Cost'],'money'))])
        st.markdown('**Capacity comparison**'); st.dataframe(capacity[['Capacity_Fraction','Allocated_Contacts','Expected_Prevented_Churn','Expected_Net_Benefit','Hypothetical_ROI_Percent']],hide_index=True,width='stretch')
        st.markdown('**Policy comparison**'); st.dataframe(policies_frame[['Policy','Allocated_Contacts','Expected_Prevented_Churn','Total_Intervention_Cost','Expected_Net_Benefit','Hypothetical_ROI_Percent']],hide_index=True,width='stretch')
        note('Only registered capacities are shown. Connecting lines are visual guides, not intermediate estimates. Actual allocated counts can differ by policy. Unavailable values are not reconstructed.')
    note('Registered scenarios only; selections do not run the model, create customer records or optimize policy.')

def render_financial_scenarios(config):
    st.html(CSS+'<div class="fs-head"><h1>Financial Scenarios</h1><p>Hypothetical retention economics · campaign planning · registered scenario comparison</p></div>')
    if config.get('financial_assumptions_hypothetical') is not True:
        st.error('Hypothetical financial policy is required.'); return
    note('Hypothetical outcomes only · Not evidence of realized benefits or causal retention effectiveness.')
    view=st.segmented_control('Financial view',['Financial calculator','Scenario explorer'],default='Financial calculator',key='fs_view',label_visibility='collapsed') or 'Financial calculator'
    if view=='Financial calculator': calculator(config)
    else: explorer(config)
    note('Financial workspace · revised layout')
