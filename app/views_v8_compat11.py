"""Hypothetical retention financial decision-support interface."""

import sys
from pathlib import Path

import streamlit as st
import plotly.graph_objects as go

SRC_DIR = Path(__file__).resolve().parents[1] / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from application_financial import (
    DEFAULT_ASSUMPTIONS,
    calculate_financial_scenario,
    format_money,
    format_percentage
)

from views_v7_compat11 import render_page as render_previous_page


def render_financial_chart(result):

    labels = [
        "Gross benefit",
        "Intervention cost",
        "Net benefit"
    ]

    values = [
        float(result["Expected_Gross_Benefit"]),
        -float(result["Total_Intervention_Cost"]),
        float(result["Expected_Net_Benefit"])
    ]

    colors = [
        "#16A34A",
        "#64748B",
        "#16A34A" if values[2] >= 0 else "#DC2626"
    ]

    fig = go.Figure(go.Bar(
        x=labels,
        y=values,
        marker_color=colors,
        text=[f"£{value:,.2f}" for value in values],
        textposition="auto",
        hovertemplate="%{x}: £%{y:,.2f}<extra></extra>"
    ))

    fig.update_layout(
        template="plotly_dark",
        height=350,
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis_title="Hypothetical amount (GBP)"
    )

    fig.add_hline(
        y=0,
        line_color="#94A3B8",
        line_width=1
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )

    st.caption(
        "Intervention cost is displayed as a negative financial "
        "outflow. Net benefit equals gross benefit minus cost."
    )


def render_financial_results(result):

    st.subheader("Hypothetical Financial Outcomes")

    a, b, c = st.columns(3)

    a.metric(
        "Expected Churners",
        f"{result['Expected_Churn_In_Contacts']:,.2f}"
    )

    b.metric(
        "Expected Prevented Churn",
        f"{result['Expected_Prevented_Churn']:,.2f}"
    )

    c.metric(
        "Contacts",
        f"{result['Contacts']:,}"
    )

    a, b, c = st.columns(3)

    a.metric(
        "Gross Benefit",
        format_money(result["Expected_Gross_Benefit"])
    )

    b.metric(
        "Intervention Cost",
        format_money(result["Total_Intervention_Cost"])
    )

    c.metric(
        "Hypothetical Net Benefit",
        format_money(result["Expected_Net_Benefit"])
    )

    a, b, c = st.columns(3)

    a.metric(
        "Hypothetical ROI",
        format_percentage(result["Hypothetical_ROI_Percent"])
    )

    ratio = result["Benefit_Cost_Ratio"]

    b.metric(
        "Benefit-Cost Ratio",
        "Undefined" if ratio is None else f"{ratio:,.2f}x"
    )

    c.metric(
        "Net Benefit per Contact",
        format_money(result["Net_Benefit_Per_Contact"])
    )

    # Present the financial result without causal claims.

    if result["Status"] == "No campaign":

        st.info("No campaign contacts selected.")

    elif result["Expected_Net_Benefit"] > 0:

        st.success(
            "Positive hypothetical net benefit under the supplied assumptions."
        )

    elif result["Expected_Net_Benefit"] < 0:

        st.warning(
            "Hypothetical intervention costs exceed the expected benefit."
        )

    else:

        st.info("The hypothetical scenario breaks even.")

    if result["Total_Intervention_Cost"] == 0:

        st.caption(
            "ROI and benefit-cost ratio are undefined "
            "because intervention cost is zero."
        )

    render_financial_chart(result)

    st.divider()
    st.subheader("Break-Even Analysis")

    effectiveness = result["Break_Even_Effectiveness"]

    a, b, c = st.columns(3)

    a.metric(
        "Break-Even Effectiveness",
        "Not attainable" if effectiveness is None
        else format_percentage(effectiveness, fraction=True)
    )

    margin = result["Break_Even_Margin"]

    b.metric(
        "Break-Even Margin",
        "Not attainable" if margin is None
        else format_money(margin)
    )

    c.metric(
        "Break-Even Cost per Contact",
        format_money(result["Break_Even_Cost_Per_Contact"])
    )

    if not result["Break_Even_Feasible_Within_100_Percent"]:

        st.warning(
            "Break-even cannot be achieved through retention "
            "effectiveness alone under the current assumptions."
        )

    st.caption(
        "Break-even values describe per-contact conditions. "
        "For a zero-contact campaign, they are theoretical "
        "rather than realized financial outcomes."
    )

    with st.expander("Additional Financial Measurements"):

        st.write(
            "Cost per expected retention:",
            format_money(result["Cost_Per_Expected_Retention"])
        )

        st.write(
            "Retention effectiveness:",
            format_percentage(
                result["Retention_Effectiveness"],
                fraction=True
            )
        )

        st.write(
            "Assumed churn probability:",
            format_percentage(
                result["Assumed_Churn_Probability"],
                fraction=True
            )
        )

        st.caption(
            "Expected customer counts can be fractional because "
            "they represent mathematical expectations."
        )


def render_financial_scenarios(config):

    st.title("Financial Scenarios")

    st.caption(
        "Hypothetical customer retention financial decision support"
    )

    if config.get("financial_assumptions_hypothetical") is not True:

        st.error("Hypothetical financial policy is required.")
        return

    if not (
        config.get("financial_calculator_authorized") is True
        or config.get("financial_calculator_completed") is True
    ):

        st.error("Financial calculator is not authorized.")
        return

    st.warning(
        "All financial inputs and outcomes are hypothetical. "
        "They do not establish actual intervention effectiveness "
        "or realized financial benefits."
    )

    st.subheader("Campaign Assumptions")

    defaults = DEFAULT_ASSUMPTIONS

    with st.form("financial_calculator_v8"):

        a, b = st.columns(2)

        contacts = a.number_input(
            "Customers to Contact",
            min_value=0,
            max_value=1_000_000_000,
            value=defaults["contacts"],
            step=50,
            key="financial_contacts"
        )

        probability = b.number_input(
            "Assumed Churn Probability (%)",
            min_value=0.0,
            max_value=100.0,
            value=defaults["churn_probability"] * 100,
            step=1.0,
            key="financial_probability"
        )

        effectiveness = a.number_input(
            "Retention Effectiveness (%)",
            min_value=0.0,
            max_value=100.0,
            value=defaults["retention_effectiveness"] * 100,
            step=1.0,
            key="financial_effectiveness"
        )

        margin = b.number_input(
            "Retained Contribution Margin (GBP)",
            min_value=0.0,
            max_value=1_000_000_000.0,
            value=float(defaults["contribution_margin"]),
            step=5.0,
            key="financial_margin"
        )

        cost = a.number_input(
            "Intervention Cost per Contact (GBP)",
            min_value=0.0,
            max_value=1_000_000_000.0,
            value=float(defaults["cost_per_contact"]),
            step=1.0,
            key="financial_cost"
        )

        submitted = st.form_submit_button(
            "Calculate Financial Scenario"
        )

    st.caption(
        "The prefilled values are illustrative assumptions, "
        "not historical project measurements or recommendations."
    )

    if submitted:

        try:

            from decimal import Decimal

            result = calculate_financial_scenario(
                contacts=contacts,
                churn_probability=Decimal(str(probability)) / 100,
                retention_effectiveness=Decimal(str(effectiveness)) / 100,
                contribution_margin=margin,
                cost_per_contact=cost
            )

        except (ValueError, ArithmeticError):

            st.error(
                "Financial calculation failed. "
                "Check the supplied assumptions."
            )

            return

        render_financial_results(result)

    with st.expander("Financial Methodology"):

        st.markdown(
            "**Expected prevented churn** = contacts × churn probability "
            "× retention effectiveness"
        )

        st.markdown(
            "**Gross benefit** = expected prevented churn "
            "× retained contribution margin"
        )

        st.markdown(
            "**Intervention cost** = contacts × cost per contact"
        )

        st.markdown(
            "**Net benefit** = gross benefit − intervention cost"
        )

        st.markdown(
            "**ROI** = net benefit ÷ intervention cost × 100"
        )

        st.caption(
            "This simplified model excludes additional costs, "
            "timing effects and uncertainty not explicitly represented "
            "in the supplied assumptions."
        )

    st.info(
        "This calculator does not load the Random Forest model "
        "or access individual customer records."
    )


def render_page(page, config):

    if page["Page"] == "Financial Scenarios":
        render_financial_scenarios(config)

    else:
        render_previous_page(page, config)
