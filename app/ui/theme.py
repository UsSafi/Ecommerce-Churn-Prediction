"""Shared UI styling, scoped to the sidebar and page shell."""
import streamlit as st


def apply_theme():
    st.html('''<style>
    [data-testid="stSidebar"][aria-expanded="true"] {width:235px!important;min-width:235px!important;max-width:235px!important;}
    [data-testid="stSidebar"] {background:#0F172A;border-right:1px solid #334155;}
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding:1rem .8rem .75rem!important;}
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.28rem!important;}
    [data-testid="stSidebar"] [data-testid="stButton"] button {min-height:32px!important;padding:5px 9px!important;justify-content:flex-start!important;text-align:left!important;}
    [data-testid="stSidebar"] [data-testid="stButton"] button p {font-size:.82rem;line-height:1.3;margin:0;text-align:left;}
    [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {background:#233852;color:#f1f5f9;border:1px solid #42668f;}
    .c3-brand {padding:0 4px 8px;line-height:1.4;color:#f1f5f9;}
    .c3-brand strong {font-size:17px;display:block;}
    .c3-brand small,.c3-side-status {font-size:12px;line-height:1.45;color:#94a3b8;}
    .c3-workspace {font-size:10px;letter-spacing:.06em;color:#94a3b8;margin:8px 4px 2px;}
    .c3-side-status {border-top:1px solid #334155;margin-top:10px;padding:10px 4px 0;}
    .c3-side-status div {margin-bottom:5px;}
    </style>''')
