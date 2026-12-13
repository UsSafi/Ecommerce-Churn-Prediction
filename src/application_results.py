"""Prediction result validation and safe presentation."""

import math
from numbers import Real

from src.application_prediction import classify_risk


RISK_COLORS = {
    "Low": "#16A34A",
    "Moderate": "#EAB308",
    "High": "#F97316",
    "Critical": "#DC2626"
}


ERROR_MESSAGES = {
    "CONFIRMATION_REQUIRED":
        "Confirm that the inputs are fictional.",

    "INVALID_INPUT":
        "Input validation failed. Check feature values and consistency.",

    "AUTHORIZATION_ERROR":
        "Prediction is not authorized in the current application state.",

    "SYSTEM_ERROR":
        "Prediction is temporarily unavailable. Check application dependencies.",

    "INVALID_OUTPUT":
        "The prediction result could not be verified."
}


def validate_prediction_result(result, contract):
    """Verify model output before allowing presentation."""

    if not isinstance(result, dict):
        raise ValueError("Invalid prediction result structure.")

    probability = result["Churn_Probability"]
    threshold = contract["Classification_Threshold"]

    if isinstance(probability, bool) or not isinstance(probability, Real):
        raise ValueError("Invalid probability type.")

    probability = float(probability)

    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("Invalid probability range.")

    predicted = int(probability >= threshold)
    classification = "Churn" if predicted else "Non-churn"
    risk = classify_risk(probability)

    expected = {
        "Predicted_Class": predicted,
        "Classification": classification,
        "Risk_Segment": risk,
        "Classification_Threshold": threshold,
        "Calibration_Method": contract["Calibration_Method"],
        "Prediction_Horizon_Days": contract["Prediction_Horizon_Days"],
        "Model": contract["Algorithm"]
    }

    for key, value in expected.items():

        if result.get(key) != value:
            raise ValueError(f"Prediction result mismatch: {key}")

    if result.get("Synthetic") is not True:
        raise ValueError("Fictional prediction classification required.")

    return dict(result)


def interpret_prediction(result):

    probability = result["Churn_Probability"]
    threshold = result["Classification_Threshold"]
    risk = result["Risk_Segment"]

    if probability >= threshold:
        comparison = "meets or exceeds"
    else:
        comparison = "is below"

    return {
        "Summary": (
            f"The estimated churn probability of {probability:.2%} "
            f"{comparison} the frozen decision threshold of "
            f"{threshold:.2%}."
        ),
        "Risk_Interpretation": (
            f"The model output falls within the {risk.lower()} "
            "risk segment."
        ),
        "Risk_Color": RISK_COLORS[risk],
        "Limitation": (
            "This is an uncalibrated model probability estimate "
            "for fictional inputs, not a guarantee of future behavior."
        ),
        "Decision_Support": (
            "A risk classification alone does not establish "
            "which retention intervention would be effective."
        )
    }


def failure(code):

    return {
        "Success": False,
        "Error_Code": code,
        "Message": ERROR_MESSAGES[code],
        "Result": None,
        "Interpretation": None
    }


def execute_prediction(
    root, values, confirmed, contract, predictor
):
    """Application boundary for safe fictional prediction execution."""

    if confirmed is not True:
        return failure("CONFIRMATION_REQUIRED")

    try:

        raw_result = predictor(
            root, values, confirmed=True
        )

    except PermissionError:
        return failure("AUTHORIZATION_ERROR")

    except (ValueError, TypeError, OverflowError):
        return failure("INVALID_INPUT")

    except Exception:
        # Do not expose internal paths, tracebacks or feature values.
        return failure("SYSTEM_ERROR")

    try:

        result = validate_prediction_result(
            raw_result, contract
        )

        interpretation = interpret_prediction(result)

    except (ValueError, TypeError, KeyError, OverflowError):
        return failure("INVALID_OUTPUT")

    return {
        "Success": True,
        "Error_Code": None,
        "Message": "Synthetic prediction completed.",
        "Result": result,
        "Interpretation": interpretation
    }
