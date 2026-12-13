"""Native navigation with configuration-based inference notices."""
from html import escape
import streamlit as st


def render_sidebar(page_names, config):
    key = 'application_navigation'
    if st.session_state.get(key) not in page_names:
        st.session_state[key] = page_names[0]
    def select(name):
        st.session_state[key] = name
    with st.sidebar:
        st.html('<div class="c3-brand"><strong>Churn Intelligence</strong><small>Analytics &amp; Retention</small></div><div class="c3-workspace">WORKSPACE</div>')
        for i, name in enumerate(page_names):
            st.button(name, key=f'c3_nav_{i}', width='stretch',
                      type='primary' if st.session_state[key] == name else 'tertiary',
                      on_click=select, args=(name,))
        status = 'Synthetic prediction enabled.<br>Real customer prediction disabled.' if config['model_inference_authorized'] else 'Model inference disabled.'
        st.html(f'<div class="c3-side-status"><div>Frozen model · {escape(str(config["frozen_champion_algorithm"]))}</div><div>{status}</div><div>Local research application</div></div>')
    return st.session_state[key]
