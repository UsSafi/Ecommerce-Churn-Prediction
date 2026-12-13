"""Frozen model contract and structural feature validation."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


CONFIG = "reports/12_streamlit_application_development_config.json"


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
        raise ValueError(f"Artifact fingerprint mismatch: {path.name}")

    if "Size_Bytes" in artifact:
        if path.stat().st_size != int(artifact["Size_Bytes"]):
            raise ValueError("Artifact size mismatch.")

    return path


def load_model_contract(root):
    root = Path(root).resolve()

    config = json.loads(
        (root / CONFIG).read_text(encoding="utf-8-sig")
    )

    reference = config["frozen_model_integration_contract_artifact"]
    path = verify_artifact(root, reference)

    contract = json.loads(path.read_text(encoding="utf-8-sig"))

    for key, value in contract["Frozen_Predictive_Configuration"].items():
        if config[key] != value:
            raise ValueError(f"Frozen configuration mismatch: {key}")

    return contract


def list_registered_model_artifacts(contract):
    return list(contract["Registered_Model_Artifacts"])


def get_feature_schema(contract):
    return pd.DataFrame(contract["Feature_Schema"])


def validate_feature_frame(frame, contract):
    """Validate structure only; this does not authorize inference."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Prediction inputs must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Empty feature inputs.")

    if not frame.columns.is_unique:
        raise ValueError("Duplicate input feature names.")

    schema = contract["Feature_Schema"]
    expected = [record["Feature"] for record in schema]

    missing = [name for name in expected if name not in frame.columns]
    unexpected = [name for name in frame.columns if name not in expected]

    if missing or unexpected:
        raise ValueError(
            f"Feature mismatch. Missing: {missing}; "
            f"Unexpected: {unexpected}"
        )

    # Preserve authoritative feature ordering without mutating input.
    result = frame.loc[:, expected].copy()

    for record in schema:
        name = record["Feature"]
        dtype = pd.api.types.pandas_dtype(record["Expected_Dtype"])
        series = result[name]

        # Do not silently coerce, round or truncate feature values.
        if not pd.api.types.is_dtype_equal(series.dtype, dtype):
            raise TypeError(
                f"{name}: expected {dtype}, received {series.dtype}"
            )

        if pd.api.types.is_numeric_dtype(dtype):
            values = series.dropna().to_numpy(dtype=float)

            if not np.isfinite(values).all():
                raise ValueError(f"Nonfinite feature value: {name}")

    return result


def require_inference_authorization(root):
    root = Path(root).resolve()

    config = json.loads(
        (root / CONFIG).read_text(encoding="utf-8-sig")
    )

    if config.get("model_inference_authorized") is not True:
        raise PermissionError("Model inference is not authorized.")
