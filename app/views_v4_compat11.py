"""Historical risk and retention analytics."""

import streamlit as st

from runtime import find_project_root

from views_v3_compat11 import (
    read_registered_json,
    render_chart_gallery,
    render_page as render_previous_page
)


RISK_CATEGORIES = {
    "VIS-013": "Customer risk segmentation, gains and lift",
    "VIS-014": "Retention strategies and contact capacity"
}


def render_risk_retention(config):

    st.title("Risk and Retention")

    st.caption(
        "Historical customer risk segmentation and retention intelligence"
    )

    root = find_project_root()

    manifest = read_registered_json(
        root,
        config["phase8_dependencies"]["Aggregate_Manifest"]
    )

    inference = read_registered_json(
        root,
        config["application_inference_contract_artifact"]
    )

    if manifest.get("Aggregate_Only") is not True:
        st.error("Verified aggregate resources are required.")
        return

    a, b, c = st.columns(3)

    a.metric(
        "Frozen Champion",
        inference["Algorithm"]
    )

    b.metric(
        "Classification Threshold",
        inference["Classification_Threshold"]
    )

    c.metric(
        "Prediction Horizon",
        f"{inference['Prediction_Horizon_Days']} days"
    )

    st.subheader("Customer Risk Definitions")

    definitions = manifest.get("Risk_Definitions")

    if definitions:

        with st.expander(
            "Registered risk band definitions",
            expanded=True
        ):
            st.write(definitions)

    else:

        st.caption(
            "Risk definitions are available in the registered "
            "analytical resources."
        )

    st.info(
        "Risk bands summarize churn probability ranges. "
        "They are distinct from the frozen binary classification "
        "threshold of 0.31."
    )

    st.divider()

    st.subheader("Historical Risk and Retention Visualizations")

    render_chart_gallery(
        root,
        config,
        RISK_CATEGORIES,
        "risk_retention"
    )

    st.subheader("Understanding Targeting Performance")

    with st.expander("Cumulative gains and lift"):

        st.markdown(
            "**Cumulative gains:** the proportion of observed "
            "churners captured within a selected population."
        )

        st.markdown(
            "**Lift:** targeting performance relative to the "
            "specified reference benchmark."
        )

    with st.expander("Retention strategy and contact capacity"):

        st.markdown(
            "**Contact capacity:** the proportion of eligible "
            "customers that a targeting policy can select."
        )

        st.markdown(
            "**Retention policy:** a rule for prioritizing customers "
            "for potential intervention."
        )

        st.caption(
            "Historical targeting policies do not establish "
            "the effectiveness of an actual intervention."
        )

    st.warning(
        "Observed churn capture does not establish actual churn "
        "prevention. Historical targeting evidence is not proof "
        "of causal retention effectiveness."
    )

    st.caption(
        "Financial scenario exploration will be integrated separately. "
        "All financial assumptions remain hypothetical."
    )

    st.caption(
        "Internal aggregate research evidence. Automated checks "
        "do not replace manual visual or disclosure review."
    )


def render_page(page, config):

    if page["Page"] == "Risk and Retention":
        render_risk_retention(config)

    else:
        render_previous_page(page, config)
