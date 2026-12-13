"""Executive overview and verified historical customer analytics."""

import csv
import hashlib
import json
from pathlib import Path

import streamlit as st

from runtime import find_project_root
from views_compat11 import render_page as render_original_page


CATEGORIES = {
    "VIS-004": "Sales and revenue trends",
    "VIS-005": "Customer segmentation",
    "VIS-006": "Temporal and cohort analysis"
}


def verified_path(root, reference):
    root = Path(root).resolve()
    path = (root / reference["Path"]).resolve()

    if not path.is_relative_to(root):
        raise ValueError("Unsafe resource path.")

    if not path.is_file():
        raise FileNotFoundError(path.name)

    with path.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()

    if digest != reference["SHA256"]:
        raise ValueError(f"Resource integrity mismatch: {path.name}")

    if "Size_Bytes" in reference:
        if path.stat().st_size != int(reference["Size_Bytes"]):
            raise ValueError("Resource size mismatch.")

    return path


def read_registered_json(root, reference):
    return json.loads(
        verified_path(root, reference).read_text(encoding="utf-8-sig")
    )


def is_true(value):
    return str(value).strip().lower() == "true"


def is_false(value):
    return str(value).strip().lower() == "false"


def get_customer_charts(root, config):
    dependencies = config["phase8_dependencies"]

    catalog = read_registered_json(
        root, dependencies["Visualization_Catalog"]
    )

    quality_path = verified_path(
        root, dependencies["Visualization_Quality_Inventory"]
    )

    with quality_path.open(encoding="utf-8-sig", newline="") as file:
        quality = {
            row["Export_ID"]: row
            for row in csv.DictReader(file)
        }

    charts = []

    for entry in catalog["Exports"]:

        if entry.get("Operation_ID") not in CATEGORIES:
            continue

        if entry.get("Format") != "PNG":
            continue

        if entry.get("Synthetic") is not False:
            continue

        if entry.get("Hypothetical") is not False:
            continue

        if entry.get("Public_Release_Approved") is not False:
            continue

        if entry.get("Provenance_Available") is not True:
            continue

        review = quality.get(entry["Export_ID"])

        if review is None:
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


def render_overview(config):
    root = find_project_root()

    inference = read_registered_json(
        root, config["application_inference_contract_artifact"]
    )

    manifest = read_registered_json(
        root, config["phase8_dependencies"]["Aggregate_Manifest"]
    )

    st.title("Executive Overview")

    st.caption(
        "E-commerce customer churn analytics and retention intelligence"
    )

    st.markdown(
        "Explore historical customer behavior, predictive evidence "
        "and responsible retention decision support."
    )

    a, b, c = st.columns(3)

    a.metric("Frozen Champion", inference["Algorithm"])
    b.metric("Approved Predictors", inference["Predictor_Count"])
    c.metric("Aggregate Tables", manifest["Table_Count"])

    a, b, c = st.columns(3)

    a.metric(
        "Observation Window",
        f"{inference['Observation_Window_Days']} days"
    )

    b.metric(
        "Prediction Horizon",
        f"{inference['Prediction_Horizon_Days']} days"
    )

    c.metric(
        "Classification Threshold",
        inference["Classification_Threshold"]
    )

    st.divider()
    st.subheader("Application Status")

    st.progress(
        float(config["phase_completion_percent"]) / 100
    )

    st.caption(
        f"Phase 9 tasks completed: "
        f"{config['completed_tasks']} / {config['total_tasks']}"
    )

    st.info(
        "The frozen model has passed controlled synthetic "
        "integration tests. Customer-facing prediction "
        "remains disabled."
    )

    st.subheader("Predictive Configuration")

    st.write("Champion trial:", inference["Trial_ID"])
    st.write("Calibration:", inference["Calibration_Method"])
    st.write("Development mode: Local")

    st.warning(
        "Historical predictive evidence does not establish "
        "causal intervention effectiveness."
    )


def render_customer_analytics(config):
    st.title("Customer Analytics")

    st.caption(
        "Verified historical sales, segmentation and behavioral evidence"
    )

    root = find_project_root()
    charts = get_customer_charts(root, config)

    st.metric("Available Historical Charts", len(charts))

    if not charts:
        st.warning(
            "No historical charts meet the current automated "
            "provenance and metadata selection requirements."
        )
        return

    available_categories = [
        operation for operation in CATEGORIES
        if any(
            chart["Operation_ID"] == operation
            for chart in charts
        )
    ]

    operation = st.selectbox(
        "Analysis Category",
        available_categories,
        format_func=lambda key: CATEGORIES[key],
        key="customer_category"
    )

    selected_charts = [
        chart for chart in charts
        if chart["Operation_ID"] == operation
    ]

    by_id = {
        chart["Export_ID"]: chart
        for chart in selected_charts
    }

    selected_id = st.selectbox(
        "Select Visualization",
        list(by_id),
        format_func=lambda key: by_id[key]["Title"],
        key="customer_chart"
    )

    chart = by_id[selected_id]

    path = verified_path(root, chart["Artifact"])

    st.subheader(chart["Title"])

    # Load only the selected PNG.
    st.image(path.read_bytes())

    with st.expander("Analytical Source and Provenance"):

        st.write("Operation:", chart["Operation_ID"])
        st.write("Figure ID:", chart["Figure_ID"])
        st.write("Partition:", chart["Analytical_Partition"])
        st.write("Units:", chart["Measurement_Units"])

        st.caption(
            "Historical aggregate evidence. "
            "Public release is not approved."
        )

    st.info(
        "Chart selection does not recalculate the underlying historical "
        "analysis. Automated metadata checks do not replace manual "
        "visual or disclosure review."
    )


def render_page(page, config):

    name = page["Page"]

    if name == "Executive Overview":
        render_overview(config)

    elif name == "Customer Analytics":
        render_customer_analytics(config)

    else:
        render_original_page(page, config)
