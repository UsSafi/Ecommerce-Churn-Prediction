"""Application shell views and reusable interface components."""

import streamlit as st


def render_overview(config):
    st.title("Executive Overview")

    st.caption(
        "Customer churn analytics and intelligent retention decision support."
    )

    st.markdown(
        "Explore historical customer behavior, predictive performance, "
        "explainability and hypothetical retention economics."
    )

    first, second = st.columns(2)

    first.metric(
        "Frozen Champion",
        str(config["frozen_champion_algorithm"])
    )

    second.metric(
        "Application Pages",
        len(config["application_scope"]["Pages"])
    )

    first.metric("Development Mode", "Local")

    second.metric(
        "Model Inference",
        "Authorized" if config["model_inference_authorized"] else "Disabled"
    )

    st.subheader("Application Capabilities")

    for page in config["application_scope"]["Pages"]:
        with st.expander(page["Page"]):
            st.write(page["Purpose"])

    st.info(
        "Application foundation initialized. "
        "Verified analytical resources will be integrated in later tasks."
    )


def render_placeholder(page):
    st.title(page["Page"])
    st.write(page["Purpose"])

    st.info(
        "This page is under development. "
        "Its verified analytical resources have not yet been integrated."
    )


def render_prediction(config):
    st.title("Churn Prediction")

    st.write(
        "This workspace will support validated feature inputs "
        "and controlled churn probability estimation."
    )

    st.warning(
        "Prediction functionality has not yet been implemented."
    )

    st.button(
        "Predict Churn",
        disabled=True,
        key="prediction_shell_button"
    )


def render_financial():
    st.title("Financial Scenarios")

    st.warning(
        "All future financial calculations are hypothetical "
        "and do not represent realized profits."
    )

    st.info(
        "The retention economics calculator will be integrated later."
    )


def render_about(config):
    st.title("About and Limitations")

    st.subheader("Project")
    st.write(config["project_name"])

    st.subheader("Methodological Restrictions")

    restrictions = config["application_scope"]["Inherited_Restrictions"]

    for name, authorized in restrictions.items():
        st.write(
            name.replace("_", " ") + ": "
            + ("Yes" if authorized else "No")
        )

    st.subheader("Interpretation")

    st.write(
        "Historical targeting does not establish actual churn prevention."
    )

    st.write(
        "Predictive feature importance does not establish causality."
    )

    st.write(
        "Public release and production deployment require separate approval."
    )


def render_page(page, config):
    name = page["Page"]

    if name == "Executive Overview":
        render_overview(config)

    elif name == "Churn Prediction":
        render_prediction(config)

    elif name == "Financial Scenarios":
        render_financial()

    elif name == "About and Limitations":
        render_about(config)

    else:
        render_placeholder(page)
