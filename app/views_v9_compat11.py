"""Registered financial scenario and capacity exploration."""

import sys
from pathlib import Path

import streamlit as st
import plotly.express as px

from runtime import find_project_root

from views_v8_compat11 import (
    render_financial_scenarios,
    render_page as render_previous_page
)

ROOT = find_project_root()

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.application_scenarios import (
    load_scenarios,
    list_assumptions,
    select_assumptions,
    select_scenario,
    compare_capacities,
    compare_policies,
    format_value
)


def assumption_label(row):

    return (
        f"{row['Economic_Scenario']} | "
        f"Cost: £{row['Cost_Per_Contact']:,.2f} | "
        f"Effectiveness: {row['Retention_Effectiveness']:.1%} | "
        f"Margin: £{row['Retained_Contribution_Margin']:,.2f}"
    )


def render_selected_scenario(result):

    st.subheader("Registered Hypothetical Outcomes")

    metrics = [
        ("Allocated Contacts", "Allocated_Contacts", "number"),
        ("Expected Churners", "Expected_Churn_In_Contacts", "number"),
        ("Expected Prevented Churn", "Expected_Prevented_Churn", "number"),
        ("Gross Benefit", "Expected_Gross_Benefit", "money"),
        ("Intervention Cost", "Total_Intervention_Cost", "money"),
        ("Hypothetical Net Benefit", "Expected_Net_Benefit", "money"),
        ("Hypothetical ROI", "Hypothetical_ROI_Percent", "percentage")
    ]

    columns = st.columns(3)

    for index, (label, field, style) in enumerate(metrics):

        columns[index % 3].metric(
            label,
            format_value(result[field], style)
        )

    st.caption(
        "These values are previously registered hypothetical outcomes. "
        "Unavailable values are not reconstructed."
    )


def render_capacity_comparison(frame, policy):

    st.subheader("Contact Capacity Comparison")

    selected = compare_capacities(frame, policy)

    display = selected.copy()

    display["Contact Capacity (%)"] = (
        display["Capacity_Fraction"] * 100
    )

    fig = px.line(
        display,
        x="Contact Capacity (%)",
        y="Expected_Net_Benefit",
        markers=True,
        labels={
            "Expected_Net_Benefit": "Hypothetical Net Benefit (GBP)"
        },
        template="plotly_dark"
    )

    fig.update_traces(
        connectgaps=False,
        line_color="#38BDF8",
        marker_size=9
    )

    fig.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    fig.update_xaxes(ticksuffix="%")

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#94A3B8"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="capacity_comparison_chart",
        config={"displayModeBar": False}
    )

    st.dataframe(
        display[[
            "Contact Capacity (%)",
            "Allocated_Contacts",
            "Expected_Prevented_Churn",
            "Expected_Net_Benefit",
            "Hypothetical_ROI_Percent"
        ]].rename(columns={
            "Allocated_Contacts": "Allocated Contacts",
            "Expected_Prevented_Churn": "Expected Prevented Churn",
            "Expected_Net_Benefit": "Net Benefit (GBP)",
            "Hypothetical_ROI_Percent": "ROI (%)"
        }),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Only registered capacities are displayed. "
        "The connecting line is a visual guide, not an estimate "
        "at intermediate capacities."
    )


def render_policy_comparison(frame, capacity):

    st.subheader("Retention Policy Comparison")

    selected = compare_policies(frame, capacity)

    fig = px.bar(
        selected,
        x="Policy",
        y="Expected_Net_Benefit",
        labels={
            "Expected_Net_Benefit": "Hypothetical Net Benefit (GBP)"
        },
        template="plotly_dark"
    )

    colors = [
        "#64748B" if value != value
        else "#16A34A" if value >= 0
        else "#DC2626"
        for value in selected["Expected_Net_Benefit"]
    ]

    fig.update_traces(marker_color=colors)

    fig.update_layout(
        height=380,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#94A3B8"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="policy_comparison_chart",
        config={"displayModeBar": False}
    )

    st.dataframe(
        selected[[
            "Policy",
            "Allocated_Contacts",
            "Expected_Prevented_Churn",
            "Total_Intervention_Cost",
            "Expected_Net_Benefit",
            "Hypothetical_ROI_Percent"
        ]].rename(columns={
            "Allocated_Contacts": "Allocated Contacts",
            "Expected_Prevented_Churn": "Expected Prevented Churn",
            "Total_Intervention_Cost": "Intervention Cost (GBP)",
            "Expected_Net_Benefit": "Net Benefit (GBP)",
            "Hypothetical_ROI_Percent": "ROI (%)"
        }),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "All displayed policies share the same nominal contact "
        "capacity and economic assumptions. Actual allocated "
        "contact counts may differ by policy."
    )


def render_scenario_explorer(config):

    st.subheader("Capacity and Scenario Explorer")

    if config.get("financial_assumptions_hypothetical") is not True:

        st.error("Hypothetical financial policy is required.")
        return

    if not (
        config.get("capacity_scenario_exploration_authorized") is True
        or config.get("capacity_scenario_exploration_completed") is True
    ):

        st.error("Scenario exploration is not authorized.")
        return

    st.warning(
        "Historical targeting evidence and hypothetical financial "
        "outcomes do not establish causal retention effectiveness "
        "or realized business benefits."
    )

    try:

        frame = load_scenarios(find_project_root())

        assumptions = list_assumptions(frame)

    except Exception:

        st.error(
            "Registered financial scenarios are unavailable "
            "or could not be verified."
        )
        return

    # A complete assumption combination is selected as one unit.

    choices = assumptions.to_dict("records")

    index = st.selectbox(
        "Economic Assumption Combination",
        options=list(range(len(choices))),
        format_func=lambda i: assumption_label(choices[i]),
        key="scenario_assumptions"
    )

    active = choices[index]

    subset = select_assumptions(frame, active)

    a, b = st.columns(2)

    policies = sorted(subset["Policy"].unique().tolist())

    policy = a.selectbox(
        "Retention Policy",
        options=policies,
        key=f"scenario_policy_{index}"
    )

    capacities = sorted(
        subset.loc[
            subset["Policy"].eq(policy),
            "Capacity_Fraction"
        ].unique().tolist()
    )

    capacity = b.selectbox(
        "Contact Capacity",
        options=capacities,
        format_func=lambda value: f"{value:.0%}",
        key=f"scenario_capacity_{index}_{policies.index(policy)}"
    )

    selected = select_scenario(
        subset, policy, capacity
    )

    render_selected_scenario(selected)

    st.divider()

    render_capacity_comparison(subset, policy)

    st.divider()

    render_policy_comparison(subset, capacity)

    with st.expander("Selected Economic Assumptions"):

        st.write(
            "Economic scenario:",
            active["Economic_Scenario"]
        )

        st.write(
            "Intervention cost per contact:",
            format_value(active["Cost_Per_Contact"], "money")
        )

        st.write(
            "Assumed retention effectiveness:",
            f"{active['Retention_Effectiveness']:.2%}"
        )

        st.write(
            "Retained contribution margin:",
            format_value(
                active["Retained_Contribution_Margin"],
                "money"
            )
        )

        st.caption(
            "Source: registered Phase 7 primary financial results. "
            "Only reporting-eligible aggregate rows are used."
        )

    st.info(
        "Changing these selections retrieves existing registered "
        "scenarios. It does not execute the predictive model, "
        "generate new customer records or optimize retention policy."
    )


def render_page(page, config):

    if page["Page"] == "Financial Scenarios":

        calculator_tab, explorer_tab = st.tabs([
            "Financial Calculator",
            "Capacity and Scenario Explorer"
        ])

        with calculator_tab:
            render_financial_scenarios(config)

        with explorer_tab:
            render_scenario_explorer(config)

    else:
        render_previous_page(page, config)
