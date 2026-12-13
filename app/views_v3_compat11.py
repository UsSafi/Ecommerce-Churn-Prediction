"""Historical model evaluation and explainable AI views."""

import csv
import math

from numbers import Real

import streamlit as st

from runtime import find_project_root

from views_v2_compat11 import (
    verified_path,
    read_registered_json,
    is_true,
    is_false,
    render_page as render_previous_page
)


MODEL_CATEGORIES = {
    "VIS-007": "Model comparison and performance",
    "VIS-008": "Discrimination and classification",
    "VIS-009": "Optimization and uncertainty"
}

XAI_CATEGORIES = {
    "VIS-010": "Feature importance and predictive drivers",
    "VIS-011": "Global SHAP explanations",
    "VIS-012": "Explanation stability and reliability"
}


def get_eligible_charts(root, config, categories):

    dependencies = config["phase8_dependencies"]

    catalog = read_registered_json(
        root, dependencies["Visualization_Catalog"]
    )

    quality_path = verified_path(
        root, dependencies["Visualization_Quality_Inventory"]
    )

    with quality_path.open(
        encoding="utf-8-sig", newline=""
    ) as file:

        quality = {
            row["Export_ID"]: row
            for row in csv.DictReader(file)
        }

    charts = []

    for entry in catalog["Exports"]:

        if entry.get("Operation_ID") not in categories:
            continue

        if entry.get("Format") != "PNG":
            continue

        if entry.get("Synthetic") is not False:
            continue

        if entry.get("Hypothetical") is not False:
            continue

        if entry.get("Provenance_Available") is not True:
            continue

        if entry.get("Public_Release_Approved") is not False:
            continue

        review = quality.get(entry["Export_ID"])

        if not review:
            continue

        if not all(
            is_true(review.get(field))
            for field in [
                "Integrity_Passed",
                "Structure_Passed",
                "Provenance_Verified"
            ]
        ):
            continue

        if not is_false(review.get("Review_Required")):
            continue

        if review.get("Path") != entry["Artifact"]["Path"]:
            continue

        charts.append(entry)

    return charts


def numeric_metrics(payload, prefix=""):

    records = []

    if isinstance(payload, dict):

        for key, value in payload.items():

            label = str(key).replace("_", " ")
            name = f"{prefix} / {label}" if prefix else label

            if isinstance(value, dict):
                records.extend(numeric_metrics(value, name))

            elif (
                isinstance(value, Real)
                and not isinstance(value, bool)
                and math.isfinite(float(value))
            ):

                records.append({
                    "Metric": name,
                    "Value": value
                })

    return records


def render_metric_table(metrics):

    rows = numeric_metrics(metrics)

    if rows:
        st.dataframe(
            rows,
            hide_index=True,
            width="stretch"
        )
    else:
        st.warning("Registered numerical metrics unavailable.")


def render_chart_gallery(root, config, categories, key):

    charts = get_eligible_charts(root, config, categories)

    st.metric("Available Verified Charts", len(charts))

    unavailable = [
        label for operation, label in categories.items()
        if not any(
            chart["Operation_ID"] == operation
            for chart in charts
        )
    ]

    if unavailable:
        st.caption(
            "Unavailable categories: " + "; ".join(unavailable)
        )

    if not charts:
        st.warning(
            "No figures meet the current automated selection requirements."
        )
        return

    operations = [
        operation for operation in categories
        if any(
            chart["Operation_ID"] == operation
            for chart in charts
        )
    ]

    selected_operation = st.selectbox(
        "Analysis Category",
        operations,
        format_func=lambda value: categories[value],
        key=f"{key}_category"
    )

    selected_charts = {
        chart["Export_ID"]: chart
        for chart in charts
        if chart["Operation_ID"] == selected_operation
    }

    selected_id = st.selectbox(
        "Select Visualization",
        list(selected_charts),
        format_func=lambda value: selected_charts[value]["Title"],
        key=f"{key}_chart_{selected_operation}"
    )

    chart = selected_charts[selected_id]

    st.subheader(chart["Title"])

    path = verified_path(root, chart["Artifact"])

    st.image(path.read_bytes())

    with st.expander("Analytical Source and Provenance"):

        st.write("Figure ID:", chart["Figure_ID"])
        st.write("Operation:", chart["Operation_ID"])
        st.write("Partition:", chart["Analytical_Partition"])
        st.write("Units:", chart["Measurement_Units"])

        st.caption(
            "Historical aggregate visualization. "
            "Public release is not approved."
        )


def render_model_performance(config):

    st.title("Model Performance")

    st.caption(
        "Frozen historical evaluation — no new model evaluation"
    )

    root = find_project_root()

    source = read_registered_json(
        root,
        config["phase8_dependencies"]["Phase7_Configuration"]
    )

    evaluation = config["original_evaluation"]

    if evaluation != source["original_evaluation"]:
        st.error("Frozen evaluation configuration mismatch.")
        return

    inference = read_registered_json(
        root, config["application_inference_contract_artifact"]
    )

    a, b, c = st.columns(3)

    a.metric("Frozen Champion", inference["Algorithm"])
    b.metric("Classification Threshold",
             inference["Classification_Threshold"])
    c.metric("Approved Predictors", inference["Predictor_Count"])

    st.subheader("Historical Evaluation")

    partition = st.radio(
        "Evaluation Partition",
        ["Final Test", "Development Validation"],
        horizontal=True,
        key="evaluation_partition"
    )

    metric_key = (
        "Final_Testing_Metrics"
        if partition == "Final Test"
        else "Development_Validation_Metrics"
    )

    render_metric_table(evaluation[metric_key])

    if partition == "Final Test":

        with st.expander("Confusion Matrix"):

            matrix = evaluation.get(
                "Final_Testing_Confusion_Matrix"
            )

            if matrix is not None:
                st.write(matrix)
            else:
                st.caption("Registered matrix unavailable.")

        with st.expander("Statistical Uncertainty"):

            intervals = evaluation.get(
                "Final_Testing_Confidence_Intervals"
            )

            if intervals:
                st.write(intervals)
            else:
                st.caption(
                    "Registered confidence intervals unavailable."
                )

    st.info(
        "These are previously recorded results. "
        "No held-out test observations are accessed."
    )

    st.divider()

    st.subheader("Predictive Evaluation Visualizations")

    render_chart_gallery(
        root, config, MODEL_CATEGORIES, "model"
    )


def render_explainability(config):

    st.title("Explainable AI")

    st.caption(
        "Historical aggregate evidence about predictive drivers"
    )

    root = find_project_root()

    a, b = st.columns(2)

    a.metric("Frozen Champion",
             config["frozen_champion_algorithm"])

    b.metric("Approved Predictors",
             len(config["approved_predictor_names"]))

    st.warning(
        "Feature importance and SHAP describe model behavior. "
        "They do not establish causal intervention effects."
    )

    with st.expander("Understanding the explanation methods"):

        st.markdown(
            "**Native importance:** importance derived from the model."
        )

        st.markdown(
            "**Permutation importance:** change in predictive "
            "performance when a feature is shuffled."
        )

        st.markdown(
            "**SHAP:** contributions of features to model outputs "
            "relative to a reference prediction."
        )

        st.caption(
            "Historical SHAP contributions refer to the original "
            "base-model probability scale."
        )

    render_chart_gallery(
        root, config, XAI_CATEGORIES, "xai"
    )

    st.info(
        "Individual explanations and synthetic local examples "
        "are excluded from this page. "
        "Previously deferred analyses remain applicable."
    )


def render_page(page, config):

    name = page["Page"]

    if name == "Model Performance":
        render_model_performance(config)

    elif name == "Explainable AI":
        render_explainability(config)

    else:
        render_previous_page(page, config)
