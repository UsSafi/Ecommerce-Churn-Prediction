"""Controlled fictional-customer prediction service."""

import sys
import math
from pathlib import Path

from src.application_input import validate_input, INPUT_RULES

from src.application_model import (
    load_model_contract,
    verify_artifact
)

from src.application_inference import (
    read_configuration,
    load_inference_contract,
    load_frozen_pipeline,
    _predict_validated
)


def classify_risk(probability):
    """Apply the historical Phase 7 risk band boundaries."""

    probability = float(probability)

    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("Invalid churn probability.")

    if probability < 0.25:
        return "Low"

    if probability < 0.50:
        return "Moderate"

    if probability < 0.75:
        return "High"

    return "Critical"


def predict_synthetic(root, values, *, confirmed=False):
    """Generate one controlled fictional-customer prediction."""

    if confirmed is not True:
        raise PermissionError(
            "Fictional input confirmation is required."
        )

    root = Path(root).resolve()
    config = read_configuration(root)

    required = [
        "model_inference_authorized",
        "fitted_model_compatibility_verified",
        "business_input_validation_verified"
    ]

    if not all(config.get(key) is True for key in required):
        raise PermissionError(
            "Validated synthetic inference is not authorized."
        )

    if not (
        config.get("controlled_inference_integration_authorized") is True
        or config.get("controlled_inference_integration_completed") is True
    ):
        raise PermissionError("Prediction integration is not authorized.")

    if (
        config.get("customer_prediction_enabled") is not False
        or config.get("public_release_approved") is not False
        or config.get("production_deployment_approved") is not False
    ):
        raise PermissionError("Unexpected inference policy.")

    # Verify the registered input rules before using them.

    import json

    input_path = verify_artifact(
        root,
        config["input_validation_contract_artifact"]
    )

    input_contract = json.loads(
        input_path.read_text(encoding="utf-8-sig")
    )

    if input_contract["Validation_Rules"] != INPUT_RULES:
        raise ValueError("Input validation contract mismatch.")

    frame = validate_input(values, INPUT_RULES)

    model_contract = load_model_contract(root)
    inference_contract = load_inference_contract(root)

    # Load the original verified fitted pipeline only after
    # validating the submitted feature inputs.

    pipeline = load_frozen_pipeline(root)

    result = _predict_validated(
        pipeline,
        frame,
        model_contract,
        inference_contract["Classification_Threshold"]
    )

    probability = float(result["Churn_Probability"][0])
    predicted_class = int(result["Predicted_Churn"][0])

    return {
        "Churn_Probability": probability,
        "Predicted_Class": predicted_class,
        "Classification": "Churn" if predicted_class else "Non-churn",
        "Risk_Segment": classify_risk(probability),
        "Classification_Threshold":
            inference_contract["Classification_Threshold"],
        "Calibration_Method":
            inference_contract["Calibration_Method"],
        "Prediction_Horizon_Days":
            inference_contract["Prediction_Horizon_Days"],
        "Model": inference_contract["Algorithm"],
        "Synthetic": True
    }
