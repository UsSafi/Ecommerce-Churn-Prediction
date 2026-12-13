"""Verified internal aggregate access for Churn Intelligence."""

import hashlib
import json
import re
from pathlib import Path

import pandas as pd


CONFIG = "reports/12_streamlit_application_development_config.json"

FORBIDDEN_COLUMNS = {
    "customerid", "customername", "invoiceid",
    "caseid", "rowposition", "sampleposition",
    "actuallabel", "predictedlabel", "shapvalue",
    "email", "phonenumber", "privateRowOrder".lower()
}


def find_project_root(start=None):
    current = Path(start or Path.cwd()).resolve()

    for directory in [current, *current.parents]:
        if (directory / CONFIG).is_file():
            return directory

    raise FileNotFoundError("Phase 9 configuration not found.")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def verify_artifact(root, artifact):
    root = Path(root).resolve()
    path = (root / artifact["Path"]).resolve()

    if not path.is_relative_to(root):
        raise ValueError("Artifact path escapes project root.")

    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()

    if digest != artifact["SHA256"]:
        raise ValueError(f"Fingerprint mismatch: {path.name}")

    if "Size_Bytes" in artifact:
        if path.stat().st_size != int(artifact["Size_Bytes"]):
            raise ValueError(f"Size mismatch: {path.name}")

    return path


def load_configuration(root):
    return read_json(Path(root) / CONFIG)


def load_manifest(root):
    config = load_configuration(root)
    reference = config["phase8_dependencies"]["Aggregate_Manifest"]

    manifest = read_json(verify_artifact(root, reference))

    if manifest.get("Aggregate_Only") is not True:
        raise ValueError("Aggregate source contract required.")

    if manifest["Table_Count"] != len(manifest["Tables"]):
        raise ValueError("Manifest table count mismatch.")

    return manifest


def normalize_column(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def list_aggregate_tables(root):
    manifest = load_manifest(root)
    records = []

    for name, record in sorted(manifest["Tables"].items()):
        records.append({
            "Table": name,
            "Rows": record.get("Rows"),
            "Columns": record.get("Columns"),
            "Category": record.get("Category"),
            "Grain": record.get("Grain"),
            "Description": record.get("Description"),
            "Contains_Individual_Records":
                record.get("Contains_Individual_Records"),
            "Public_Release_Approved": False
        })

    return records


def get_table_record(root, name):
    tables = load_manifest(root)["Tables"]

    if name not in tables:
        raise KeyError(f"Unregistered aggregate table: {name}")

    record = tables[name]

    if record.get("Contains_Individual_Records") is not False:
        raise ValueError("Individual-record access prohibited.")

    if record.get("Public_Release_Approved") is not False:
        raise ValueError("Unexpected publication classification.")

    return record


def load_aggregate_table(root, name, *, internal_review=False):
    """Load a verified aggregate for internal analytical use only."""

    if internal_review is not True:
        raise PermissionError(
            "Explicit internal analytical access required."
        )

    record = get_table_record(root, name)
    path = verify_artifact(root, record["Artifact"])

    if path.suffix.lower() != ".csv":
        raise ValueError("Expected a registered aggregate CSV.")

    headers = pd.read_csv(path, nrows=0).columns.tolist()

    if FORBIDDEN_COLUMNS.intersection(
        normalize_column(column) for column in headers
    ):
        raise ValueError(
            f"Potential individual-level field detected: {name}"
        )

    expected = record.get("Columns")

    if isinstance(expected, list) and headers != expected:
        raise ValueError(f"Registered schema mismatch: {name}")

    frame = pd.read_csv(path)

    if "Rows" in record and len(frame) != int(record["Rows"]):
        raise ValueError(f"Registered row count mismatch: {name}")

    # Retain original values and reporting flags.
    # Do not reconstruct unavailable or suppressed measurements.
    return frame


def load_reporting_projection(root, name, labels, metrics):
    """Create an eligibility-filtered internal reporting projection.

    This is not a privacy certification. Page-specific source review
    and complementary suppression checks are still required.
    """
    frame = load_aggregate_table(
        root, name, internal_review=True
    )

    selected = list(labels) + list(metrics)

    if not metrics or len(selected) != len(set(selected)):
        raise ValueError("A unique explicit projection is required.")

    required = selected + ["Reporting_Eligible"]

    if not set(required).issubset(frame.columns):
        raise ValueError(
            "Required reporting eligibility or columns unavailable."
        )

    eligible = (
        frame["Reporting_Eligible"].astype("string")
        .str.strip().str.lower().eq("true")
        .fillna(False)
    )

    result = frame[selected].copy()

    for metric in metrics:
        result[metric] = pd.to_numeric(
            result[metric], errors="raise"
        ).where(eligible)

    result["Reporting_Eligible"] = eligible

    return result


def load_visualization_catalog(root):
    config = load_configuration(root)
    reference = config["phase8_dependencies"]["Visualization_Catalog"]

    catalog = read_json(verify_artifact(root, reference))

    if catalog["Export_Count"] != len(catalog["Exports"]):
        raise ValueError("Visualization catalog count mismatch.")

    if catalog.get("Public_Release_Approved") is not False:
        raise ValueError("Unexpected publication policy.")

    return catalog
