"""Responsible interpretation and local application guidance."""

import hashlib
from pathlib import Path

import pandas as pd


PAGE_GUIDANCE = {
    "Executive Overview": {
        "Purpose": "Understand the project and frozen predictive system.",
        "How_To_Use": (
            "Review the model configuration, analytical resources "
            "and current application status."
        ),
        "Limitation": (
            "The dashboard summarizes research development. "
            "It does not certify production readiness."
        )
    },

    "Customer Analytics": {
        "Purpose": "Explore registered historical customer analytics.",
        "How_To_Use": (
            "Choose an available analytical category and visualization."
        ),
        "Limitation": (
            "Historical charts are fixed analytical exports. "
            "Chart selection does not recalculate the source analysis."
        )
    },

    "Model Performance": {
        "Purpose": "Understand historical predictive performance.",
        "How_To_Use": (
            "Choose development validation or final test metrics "
            "and explore available evaluation visualizations."
        ),
        "Limitation": (
            "Historical evaluation does not guarantee equivalent "
            "performance on future customer populations."
        )
    },

    "Explainable AI": {
        "Purpose": "Understand historical model explanation evidence.",
        "How_To_Use": (
            "Explore registered feature importance, SHAP and "
            "explanation reliability visualizations where available."
        ),
        "Limitation": (
            "Predictive importance does not establish causal effects "
            "or prove that changing a feature will prevent churn."
        )
    },

    "Churn Prediction": {
        "Purpose": "Demonstrate controlled synthetic churn prediction.",
        "How_To_Use": (
            "Use the fictional default values or edit fictional "
            "features, confirm their synthetic status and submit."
        ),
        "Limitation": (
            "The output is uncalibrated. Real customer input validation "
            "is not certified, and real customer prediction is disabled."
        )
    },

    "Risk and Retention": {
        "Purpose": "Explore historical targeting and risk evidence.",
        "How_To_Use": (
            "Review risk definitions and available risk, gains, "
            "lift and retention policy visualizations."
        ),
        "Limitation": (
            "Observed churn capture is not equivalent to "
            "actual churn prevention."
        )
    },

    "Financial Scenarios": {
        "Purpose": "Explore hypothetical retention campaign economics.",
        "How_To_Use": (
            "Use the calculator for custom assumptions or the "
            "scenario explorer for registered policy comparisons."
        ),
        "Limitation": (
            "Financial outcomes are hypothetical and depend on "
            "assumed effectiveness, costs and contribution margins."
        )
    },

    "About and Limitations": {
        "Purpose": "Understand the application scope and restrictions.",
        "How_To_Use": (
            "Review the model transparency, usage instructions, "
            "research limitations and frequently asked questions."
        ),
        "Limitation": (
            "Local demonstration approval does not imply public "
            "release or production deployment approval."
        )
    }
}


RESPONSIBLE_USE = [
    "Use the application for local research and learning demonstrations.",
    "Use fictional feature inputs only for customer prediction.",
    "Do not treat uncalibrated probabilities as verified individual risks.",
    "Do not interpret predictive importance as causal evidence.",
    "Treat financial outcomes as hypothetical, not realized savings.",
    "Preserve reporting eligibility and unavailable measurements.",
    "Do not export individual customer records or explanations.",
    "Do not use the application for autonomous customer decisions.",
    "Do not release the application publicly or deploy it to production "
    "without separate review and authorization."
]


APPLICATION_LIMITATIONS = [
    {
        "Area": "Prediction",
        "Limitation": (
            "Full real-customer input validation is not certified."
        )
    },
    {
        "Area": "Probability",
        "Limitation": (
            "The frozen champion uses uncalibrated probabilities."
        )
    },
    {
        "Area": "Historical visualizations",
        "Limitation": (
            "Historical chart galleries use selected PNG exports. "
            "Full historical interactive Plotly embedding is deferred."
        )
    },
    {
        "Area": "Financial exploration",
        "Limitation": (
            "The complete historical financial sensitivity grid "
            "is not integrated."
        )
    },
    {
        "Area": "Financial validation",
        "Limitation": (
            "Historical financial formula parity has not been "
            "independently retested during application development."
        )
    },
    {
        "Area": "Review",
        "Limitation": (
            "Automated checks do not certify manual visual quality, "
            "accessibility, privacy or comprehensive security."
        )
    }
]


FAQ = {
    "Does the application predict actual customer churn?": (
        "The frozen model produces actual model outputs for fictional "
        "demonstration inputs. Real customer prediction is disabled."
    ),

    "Does a 70% churn probability guarantee churn?": (
        "No. It is an uncalibrated model estimate, not a guaranteed "
        "or independently verified individual probability."
    ),

    "Why is the classification threshold 31%?": (
        "It is the original frozen threshold selected in the "
        "model optimization phase. The application preserves it "
        "without performing further threshold optimization."
    ),

    "Are risk segments and churn classifications identical?": (
        "No. Binary classification uses the frozen threshold, "
        "while risk segments use separate probability boundaries."
    ),

    "Does SHAP tell us how to prevent churn?": (
        "No. SHAP explains contributions to model outputs. "
        "It does not establish causal intervention effectiveness."
    ),

    "Is hypothetical ROI an actual financial return?": (
        "No. It is a mathematical outcome conditional on the "
        "supplied or registered hypothetical economic assumptions."
    ),

    "Can this application be publicly deployed?": (
        "Not under the current research authorization. "
        "Public release and production deployment remain unapproved."
    )
}


def get_page_guidance(page):

    if page not in PAGE_GUIDANCE:
        raise ValueError("Unknown application page.")

    return dict(PAGE_GUIDANCE[page])


def load_registered_limitations(root, reference):

    root = Path(root).resolve()
    path = (root / reference["Path"]).resolve()

    if not path.is_relative_to(root):
        raise ValueError("Unsafe limitations resource path.")

    with path.open("rb") as file:

        digest = hashlib.file_digest(file, "sha256").hexdigest()

    if digest != reference["SHA256"]:
        raise ValueError("Limitations resource integrity mismatch.")

    if "Size_Bytes" in reference:

        if path.stat().st_size != int(reference["Size_Bytes"]):
            raise ValueError("Limitations resource size mismatch.")

    frame = pd.read_csv(path, encoding="utf-8-sig")

    required = ["Source", "Limitation"]

    if not set(required).issubset(frame.columns):
        raise ValueError("Invalid registered limitations schema.")

    # Preserve the source limitations and their original order.
    return frame[required].copy()


def get_application_summary(config):

    return {
        "Model": config["frozen_champion_algorithm"],
        "Trial_ID": config["frozen_champion_trial_id"],
        "Predictor_Count": len(config["approved_predictor_names"]),
        "Classification_Threshold":
            config["frozen_classification_threshold"],
        "Calibration": config["frozen_calibration_method"],
        "Synthetic_Prediction_Enabled":
            config["synthetic_prediction_enabled"],
        "Real_Customer_Prediction_Enabled":
            config["customer_prediction_enabled"],
        "Financial_Assumptions_Hypothetical":
            config["financial_assumptions_hypothetical"],
        "Public_Release_Approved":
            config["public_release_approved"],
        "Production_Deployment_Approved":
            config["production_deployment_approved"]
    }
