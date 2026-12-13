"""Main entry point for E-commerce Churn Intelligence."""

import sys
from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).resolve().parent

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from runtime import load_configuration, get_application_pages
from views_v10_compat11 import render_page
from ui.theme import apply_theme
from ui.sidebar import render_sidebar
from ui.executive_overview import render_executive_overview
from ui.customer_analytics import render_customer_analytics
from ui.model_performance import render_model_performance
from ui.explainable_ai import render_explainable_ai
from ui.churn_prediction import render_churn_prediction
from ui.risk_retention import render_risk_retention
from ui.financial_scenarios import render_financial_scenarios
from ui.about_limitations import render_about_limitations

st.set_page_config(
    page_title="E-commerce Churn Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()

try:
    config = load_configuration()

except (OSError, ValueError, KeyError):
    st.error("Application configuration could not be loaded.")
    st.stop()

pages = get_application_pages(config)
page_names = [page["Page"] for page in pages]

selected = render_sidebar(page_names, config)

page = next(item for item in pages if item["Page"] == selected)

if selected == "Executive Overview":
    render_executive_overview(config)
elif selected == "Customer Analytics":
    render_customer_analytics(config)
elif selected == "Model Performance":
    render_model_performance(config)
elif selected == "Explainable AI":
    render_explainable_ai(config)
elif selected == "Churn Prediction":
    render_churn_prediction(config)
elif selected.strip() == "Risk and Retention":
    render_risk_retention(config)
elif selected.strip() == "Financial Scenarios":
    render_financial_scenarios(config)
elif selected.strip() == "About and Limitations":
    render_about_limitations(config)
else:
    render_page(page, config)

if selected.strip() not in ("Executive Overview", "Customer Analytics", "Model Performance", "Explainable AI", "Churn Prediction", "Risk and Retention", "Financial Scenarios", "About and Limitations"):
    st.divider()
    st.caption("E-commerce Churn Intelligence | Local research and development application")
