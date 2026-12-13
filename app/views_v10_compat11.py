"""Responsible interpretation and local application usability."""

import sys
from pathlib import Path

import streamlit as st

from runtime import find_project_root

from views_v2_compat11 import read_registered_json
from views_v9_compat11 import render_page as render_previous_page

SRC_DIR = Path(__file__).resolve().parents[1] / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from application_guidance import (
    PAGE_GUIDANCE,
    RESPONSIBLE_USE,
    APPLICATION_LIMITATIONS,
    FAQ,
    get_page_guidance,
    load_registered_limitations,
    get_application_summary
)


def render_page_guidance(page):

    guidance = get_page_guidance(page)

    with st.expander("How to use this page"):

        st.markdown("**Purpose**")
        st.write(guidance["Purpose"])

        st.markdown("**Instructions**")
        st.write(guidance["How_To_Use"])

        st.markdown("**Interpretation limitation**")
        st.write(guidance["Limitation"])


def render_about(config):

    st.title("About and Limitations")

    st.caption(
        "E-commerce Customer Churn Prediction "
        "and Intelligent Retention System"
    )

    st.markdown(
        "A local applied data science research application "
        "integrating historical analytics, predictive modeling, "
        "explainable AI and hypothetical retention economics."
    )

    st.warning(
        "Local research demonstration only. Real customer prediction, "
        "public release and production deployment remain disabled."
    )

    root = find_project_root()

    summary = get_application_summary(config)

    inference = read_registered_json(
        root,
        config["application_inference_contract_artifact"]
    )

    a, b, c = st.columns(3)

    a.metric("Frozen Model", summary["Model"])
    b.metric("Approved Predictors", summary["Predictor_Count"])
    c.metric("Classification Threshold",
             f"{summary['Classification_Threshold']:.0%}")

    a, b, c = st.columns(3)

    a.metric(
        "Observation Window",
        f"{inference['Observation_Window_Days']} days"
    )

    b.metric(
        "Prediction Horizon",
        f"{inference['Prediction_Horizon_Days']} days"
    )

    c.metric("Calibration", summary["Calibration"])

    st.divider()

    # --------------------------------------------------------
    # 1. Getting started.
    # --------------------------------------------------------

    with st.expander("Getting Started", expanded=True):

        st.markdown(
            "Use the sidebar to navigate between the eight "
            "application pages."
        )

        for page, guidance in PAGE_GUIDANCE.items():

            st.markdown(f"**{page}**")
            st.write(guidance["Purpose"])

        st.caption(
            "Begin with the Executive Overview before exploring "
            "analytics, predictions or financial scenarios."
        )

    # --------------------------------------------------------
    # 2. Model transparency.
    # --------------------------------------------------------

    with st.expander("Model Transparency"):

        st.write("Algorithm:", summary["Model"])
        st.write("Champion trial:", summary["Trial_ID"])
        st.write("Approved predictors:", summary["Predictor_Count"])
        st.write("Calibration:", summary["Calibration"])

        st.write(
            "Classification threshold:",
            f"{summary['Classification_Threshold']:.2%}"
        )

        st.markdown(
            "Historical development validation and independent "
            "test results are available on the Model Performance page."
        )

        st.info(
            "The application preserves the original fitted model. "
            "No automatic retraining, recalibration or threshold "
            "optimization is implemented."
        )

    # --------------------------------------------------------
    # 3. Responsible-use guidance.
    # --------------------------------------------------------

    with st.expander("Responsible AI and Usage Restrictions"):

        for rule in RESPONSIBLE_USE:
            st.markdown(f"- {rule}")

        st.markdown("**Current operating permissions**")

        permissions = [
            {
                "Capability": "Synthetic prediction",
                "Status": (
                    "Enabled"
                    if summary["Synthetic_Prediction_Enabled"]
                    else "Disabled"
                )
            },
            {
                "Capability": "Real customer prediction",
                "Status": (
                    "Enabled"
                    if summary["Real_Customer_Prediction_Enabled"]
                    else "Disabled"
                )
            },
            {
                "Capability": "Financial assumptions",
                "Status": (
                    "Hypothetical"
                    if summary["Financial_Assumptions_Hypothetical"]
                    else "Unexpected policy"
                )
            },
            {
                "Capability": "Public release",
                "Status": (
                    "Approved"
                    if summary["Public_Release_Approved"]
                    else "Not approved"
                )
            },
            {
                "Capability": "Production deployment",
                "Status": (
                    "Approved"
                    if summary["Production_Deployment_Approved"]
                    else "Not approved"
                )
            }
        ]

        st.dataframe(
            permissions,
            hide_index=True,
            width="stretch"
        )

    # --------------------------------------------------------
    # 4. Financial interpretation.
    # --------------------------------------------------------

    with st.expander("Financial Interpretation"):

        st.markdown(
            "**Financial Calculator:** explores user-specified "
            "hypothetical campaign assumptions."
        )

        st.markdown(
            "**Capacity and Scenario Explorer:** retrieves registered "
            "hypothetical outcomes under complete economic assumptions."
        )

        st.markdown(
            "**Net benefit:** hypothetical gross benefit minus "
            "intervention cost."
        )

        st.markdown(
            "**ROI:** hypothetical net benefit relative to "
            "intervention cost."
        )

        st.markdown(
            "**Break-even:** conditions required for a "
            "nonnegative hypothetical net benefit."
        )

        st.warning(
            "Hypothetical financial outcomes are not realized "
            "savings or proof of causal retention effectiveness."
        )

    # --------------------------------------------------------
    # 5. Research and application limitations.
    # --------------------------------------------------------

    with st.expander("Research Limitations and Deferred Analyses"):

        st.markdown("**Registered research limitations**")

        limitations = load_registered_limitations(
            root,
            config["phase8_dependencies"]["Visualization_Limitations"]
        )

        st.caption(
            f"Registered limitation entries: {len(limitations)}"
        )

        st.dataframe(
            limitations,
            hide_index=True,
            width="stretch"
        )

        st.markdown("**Application-specific limitations**")

        st.dataframe(
            APPLICATION_LIMITATIONS,
            hide_index=True,
            width="stretch"
        )

        st.info(
            "Displaying a limitation does not imply that it "
            "has been resolved."
        )

    # --------------------------------------------------------
    # 6. Frequently asked questions.
    # --------------------------------------------------------

    with st.expander("Frequently Asked Questions"):

        for question, answer in FAQ.items():

            st.markdown(f"**{question}**")
            st.write(answer)

    # --------------------------------------------------------
    # 7. Local operation instructions.
    # --------------------------------------------------------

    with st.expander("Local Operation Instructions"):

        st.markdown(
            "Open PowerShell from the project root and activate "
            "the application using the existing virtual environment."
        )

        entry = config["application_entry_point"]

        command = (
            '& ".\\.venv\\Scripts\\python.exe" '
            '-m streamlit run '
            + entry
            + ' --theme.base dark --server.address 127.0.0.1'
        )

        st.code(command, language="powershell")

        st.write(
            "Open the local URL displayed in the terminal. "
            "Press Ctrl+C in the terminal to stop the application."
        )

        st.caption(
            "Localhost binding is not a comprehensive security "
            "or access-control mechanism."
        )

    st.caption(
        "Research and educational use. "
        "Application permissions remain governed by the "
        "registered project configuration."
    )


def render_page(page, config):

    name = page["Page"]

    if name == "About and Limitations":

        render_about(config)

    else:

        # Preserve the existing verified page implementation.
        render_previous_page(page, config)

    # Add consistent guidance without changing earlier page titles.
    st.divider()
    render_page_guidance(name)
