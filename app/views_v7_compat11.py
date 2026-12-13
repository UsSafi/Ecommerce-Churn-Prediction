"""Validated synthetic customer feature-input interface."""

import sys
from pathlib import Path

import streamlit as st

SRC_DIR = Path(__file__).resolve().parents[1] / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from application_input import (
    validate_input, INPUT_RULES, SYNTHETIC_EXAMPLE
)

from application_model import (
    load_model_contract, validate_feature_frame
)

from runtime import find_project_root

PROJECT_ROOT = find_project_root()

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from application_prediction import predict_synthetic


import plotly.graph_objects as go

from application_results import execute_prediction
from views_v2_compat11 import read_registered_json


def render_risk_spectrum(result):

    probability = result["Churn_Probability"] * 100
    threshold = result["Classification_Threshold"] * 100

    fig = go.Figure()

    bands = [
        ("Low", 0, 25, "#16A34A"),
        ("Moderate", 25, 50, "#EAB308"),
        ("High", 50, 75, "#F97316"),
        ("Critical", 75, 100, "#DC2626")
    ]

    for label, lower, upper, color in bands:

        fig.add_trace(go.Bar(
            x=[upper - lower],
            y=["Risk"],
            base=[lower],
            orientation="h",
            name=label,
            marker_color=color,
            width=0.40,
            text=[label],
            textposition="inside",
            hovertemplate=(
                f"{label}: {lower}%–{upper}%"
                "<extra></extra>"
            )
        ))

    fig.add_vline(
        x=threshold,
        line_dash="dash",
        line_color="#94A3B8",
        line_width=2
    )

    fig.add_trace(go.Scatter(
        x=[probability],
        y=["Risk"],
        mode="markers",
        name="Predicted probability",
        marker=dict(
            size=16,
            color="#FFFFFF",
            line=dict(color="#0F172A", width=2)
        ),
        hovertemplate="%{x:.2f}%<extra>Model output</extra>"
    ))

    fig.update_layout(
        barmode="overlay",
        height=220,
        showlegend=False,
        template="plotly_dark",
        margin=dict(l=10, r=10, t=20, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    fig.update_xaxes(
        range=[0, 100],
        tickvals=[0, 25, 50, 75, 100],
        ticksuffix="%",
        title="Churn probability",
        fixedrange=True
    )

    fig.update_yaxes(
        showticklabels=False,
        fixedrange=True
    )

    # Updated Streamlit width parameter.
    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )

    st.caption(
        f"White marker: predicted probability ({probability:.2f}%). "
        f"Dashed line: frozen threshold ({threshold:.2f}%). "
        "Risk bands are lower-inclusive and upper-exclusive, "
        "except the final band includes 100%."
    )


def render_prediction_result(outcome):

    result = outcome["Result"]
    interpretation = outcome["Interpretation"]

    st.success(outcome["Message"])

    st.subheader("Prediction Results")

    a, b = st.columns(2)

    a.metric(
        "Churn Probability",
        f"{result['Churn_Probability']:.2%}"
    )

    b.metric(
        "Classification",
        result["Classification"]
    )

    a.metric(
        "Risk Segment",
        result["Risk_Segment"]
    )

    b.metric(
        "Decision Threshold",
        f"{result['Classification_Threshold']:.0%}"
    )

    st.subheader("Churn Risk Spectrum")

    render_risk_spectrum(result)

    st.subheader("Prediction Interpretation")

    st.write(interpretation["Summary"])
    st.write(interpretation["Risk_Interpretation"])

    with st.expander("Model and Prediction Details"):

        st.write("Model:", result["Model"])
        st.write("Calibration:", result["Calibration_Method"])
        st.write("Approved predictors: 40")
        st.write("Observation window: 180 days")

        st.write(
            "Prediction horizon:",
            f"{result['Prediction_Horizon_Days']} days"
        )

        st.write("Input scope: Fictional demonstration")

    st.warning(interpretation["Limitation"])
    st.info(interpretation["Decision_Support"])



from views_v4_compat11 import render_page as render_previous_page


def feature_group(name):

    if name == "customer_market_profile" or name.startswith("uk_"):
        return "Customer market profile"

    if "cancellation" in name or name == "cancelled_units":
        return "Cancellations and returns"

    if any(term in name for term in [
        "interval", "interpurchase", "duration", "followup"
    ]):
        return "Activity and purchase intervals"

    if any(term in name for term in [
        "value", "variability"
    ]):
        return "Order value and variability"

    return "Purchase behavior"


def render_prediction_input(config):

    st.title("Churn Prediction")

    st.caption(
        "Controlled synthetic churn prediction"
    )

    st.warning(
        "Use fictional values only. Do not enter real customer records."
    )

    a, b, c = st.columns(3)

    a.metric("Approved Predictors", len(INPUT_RULES["Feature_Schema"]))
    b.metric("Observation Window", "180 days")
    c.metric("Prediction Horizon", "90 days")

    groups = {}

    for record in INPUT_RULES["Feature_Schema"]:

        groups.setdefault(
            feature_group(record["Feature"]), []
        ).append(record)

    values = {}

    with st.form("synthetic_feature_input"):

        for group, records in groups.items():

            with st.expander(
                group,
                expanded=(group == "Purchase behavior")
            ):

                columns = st.columns(2)

                for index, record in enumerate(records):

                    name = record["Feature"]
                    label = name.replace("_", " ").capitalize()
                    default = SYNTHETIC_EXAMPLE[name]
                    target = columns[index % 2]

                    if name in INPUT_RULES["Categorical_Values"]:

                        choices = INPUT_RULES["Categorical_Values"][name]

                        values[name] = target.selectbox(
                            label,
                            options=choices,
                            index=choices.index(default),
                            key=f"feature_{name}"
                        )

                    elif record["Boolean"]:

                        values[name] = target.selectbox(
                            label,
                            options=[False, True],
                            index=int(bool(default)),
                            key=f"feature_{name}"
                        )

                    else:

                        values[name] = target.text_input(
                            label,
                            value="" if default is None else str(default),
                            key=f"feature_{name}"
                        )

        confirmed = st.checkbox(
            "I confirm these are fictional demonstration inputs.",
            key="synthetic_input_confirmed"
        )

        submitted = st.form_submit_button(
            "Predict Churn (Synthetic)"
        )



    if submitted:

        if not confirmed:

            st.error("Confirm that the inputs are fictional.")

        else:

            try:

                contract = read_registered_json(
                    find_project_root(),
                    config["controlled_prediction_contract_artifact"]
                )

                with st.spinner("Running the frozen model..."):

                    outcome = execute_prediction(
                        find_project_root(),
                        values,
                        confirmed,
                        contract,
                        predict_synthetic
                    )

                if outcome["Success"]:
                    render_prediction_result(outcome)

                else:

                    st.error(outcome["Message"])

                    st.caption(
                        f"Status: {outcome['Error_Code']}"
                    )

            except Exception:

                st.error(
                    "The prediction workspace could not complete "
                    "this request."
                )

                st.caption("Status: SYSTEM_ERROR")

    st.caption(
        "Fictional demonstrations only. Predictions are not "
        "persisted by this page. Real customer prediction, "
        "public release and production deployment remain disabled."
    )


def render_page(page, config):

    if page["Page"] == "Churn Prediction":
        render_prediction_input(config)

    else:
        render_previous_page(page, config)
