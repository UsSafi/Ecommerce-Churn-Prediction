"""Controlled inference using the frozen Random Forest pipeline."""

import json
import warnings
from pathlib import Path

import joblib
import numpy as np

from importlib.metadata import version
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import InconsistentVersionWarning
from sklearn.utils.validation import check_is_fitted

from src.application_model import (
    verify_artifact,
    load_model_contract,
    validate_feature_frame
)


CONFIG = "reports/12_streamlit_application_development_config.json"


def read_configuration(root):
    return json.loads(
        (Path(root) / CONFIG).read_text(encoding="utf-8-sig")
    )


def load_inference_contract(root):
    config = read_configuration(root)

    reference = config["application_inference_contract_artifact"]

    contract = json.loads(
        verify_artifact(root, reference).read_text(
            encoding="utf-8-sig"
        )
    )

    frozen = config["frozen_final_model_configuration"]

    if contract["Model_Artifact"] != frozen["Model_Artifact"]:
        raise ValueError("Frozen model reference mismatch.")

    if contract["Classification_Threshold"] != frozen["Classification_Threshold"]:
        raise ValueError("Frozen threshold mismatch.")

    if contract["Calibration_Method"] != "Uncalibrated":
        raise ValueError("Unexpected calibration method.")

    return contract


def require_authorization(root):
    config = read_configuration(root)

    if config.get("model_inference_authorized") is not True:
        raise PermissionError("Model inference is not authorized.")

    if config.get("fitted_model_compatibility_verified") is not True:
        raise PermissionError("Fitted model compatibility not verified.")

    if config.get("public_release_approved") is not False:
        raise PermissionError("Unexpected publication policy.")


def load_frozen_pipeline(root):
    require_authorization(root)

    config = read_configuration(root)
    contract = load_inference_contract(root)
    frozen = config["frozen_final_model_configuration"]

    for package, expected in frozen["Environment"]["Package_Versions"].items():
        if version(package) != expected:
            raise RuntimeError(f"Dependency version mismatch: {package}")

    model_path = verify_artifact(root, contract["Model_Artifact"])

    mapping_path = verify_artifact(
        root, contract["Calibration_Mapping_Artifact"]
    )

    mapping = json.loads(mapping_path.read_text(encoding="utf-8-sig"))

    if (
        mapping["Method"] != "Uncalibrated"
        or mapping["Base_Model_SHA256"] != contract["Model_Artifact"]["SHA256"]
        or mapping["Source_Trial_ID"] != frozen["Selected_Trial_ID"]
    ):
        raise ValueError("Frozen calibration mapping mismatch.")

    with warnings.catch_warnings():
        warnings.simplefilter("error", InconsistentVersionWarning)
        pipeline = joblib.load(model_path)

    if not isinstance(pipeline, Pipeline):
        raise TypeError("Expected a fitted sklearn pipeline.")

    if not isinstance(pipeline.steps[-1][1], RandomForestClassifier):
        raise TypeError("Unexpected final estimator.")

    check_is_fitted(pipeline)

    if list(pipeline.feature_names_in_) != contract["Predictor_Names"]:
        raise ValueError("Fitted feature schema mismatch.")

    if set(pipeline.classes_.tolist()) != {0, 1}:
        raise ValueError("Unexpected model classes.")

    return pipeline


def _predict_validated(pipeline, frame, schema, threshold):
    """Internal structural prediction primitive."""

    validated = validate_feature_frame(frame, schema)

    probabilities = pipeline.predict_proba(validated)

    if probabilities.shape != (len(validated), 2):
        raise ValueError("Unexpected probability dimensions.")

    if (
        not np.isfinite(probabilities).all()
        or (probabilities < 0).any()
        or (probabilities > 1).any()
        or not np.allclose(probabilities.sum(axis=1), 1)
    ):
        raise ValueError("Invalid model probabilities.")

    positive_index = int(
        np.flatnonzero(np.asarray(pipeline.classes_) == 1)[0]
    )

    risk = probabilities[:, positive_index].copy()

    return {
        "Churn_Probability": risk,
        "Predicted_Churn": (risk >= threshold).astype(int),
        "Classification_Threshold": threshold,
        "Calibration_Method": "Uncalibrated"
    }


def predict_customer(root, frame):
    """Customer-facing inference requires later input validation."""

    require_authorization(root)
    config = read_configuration(root)

    if config.get("business_input_validation_completed") is not True:
        raise PermissionError(
            "Customer prediction requires completed business input validation."
        )

    # APP-006 does not expose an unrestricted customer prediction path.
    # APP-010 and APP-011 will implement the business validator
    # and connect it to the internal prediction primitive.

    raise NotImplementedError(
        "Customer-facing prediction is not yet implemented."
    )
