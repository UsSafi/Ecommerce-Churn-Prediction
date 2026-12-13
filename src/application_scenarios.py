"""Reporting-eligible hypothetical financial scenario exploration."""

import math

import numpy as np
import pandas as pd

from src.application_data import load_aggregate_table


ASSUMPTION_KEYS = [
    "Economic_Scenario",
    "Cost_Per_Contact",
    "Retention_Effectiveness",
    "Retained_Contribution_Margin"
]

COMPARISON_KEYS = ASSUMPTION_KEYS + [
    "Policy",
    "Capacity_Fraction"
]

METRICS = [
    "Allocated_Contacts",
    "Expected_Churn_In_Contacts",
    "Expected_Prevented_Churn",
    "Expected_Gross_Benefit",
    "Total_Intervention_Cost",
    "Expected_Net_Benefit",
    "Hypothetical_ROI_Percent"
]

REQUIRED_COLUMNS = COMPARISON_KEYS + METRICS + [
    "Scenario_ID",
    "Reporting_Eligible",
    "Currency",
    "Hypothetical",
    "Empirically_Estimated"
]


def parse_flag(series):

    normalized = series.astype("string").str.strip().str.lower()

    mapping = {
        "true": True,
        "false": False,
        "1": True,
        "0": False,
        "1.0": True,
        "0.0": False
    }

    return normalized.map(mapping).astype("boolean")


def prepare_scenarios(frame):
    """Return only reporting-eligible registered financial rows."""

    missing = set(REQUIRED_COLUMNS) - set(frame.columns)

    if missing:
        raise ValueError(
            f"Missing registered scenario columns: {sorted(missing)}"
        )

    eligible = parse_flag(frame["Reporting_Eligible"]).fillna(False)

    # Exclude ineligible rows before constructing any comparison.
    result = frame.loc[eligible, REQUIRED_COLUMNS].copy()

    if result.empty:
        raise ValueError("No reporting-eligible scenarios available.")

    hypothetical = parse_flag(result["Hypothetical"])
    empirical = parse_flag(result["Empirically_Estimated"])

    if not hypothetical.fillna(False).all():
        raise ValueError("Unexpected nonhypothetical financial result.")

    if not empirical.eq(False).fillna(False).all():
        raise ValueError("Unexpected empirical classification.")

    if not result["Currency"].eq("GBP").fillna(False).all():
        raise ValueError("Inconsistent financial currency.")

    numeric_keys = [
        "Cost_Per_Contact",
        "Retention_Effectiveness",
        "Retained_Contribution_Margin",
        "Capacity_Fraction"
    ]

    for column in numeric_keys + METRICS:

        original = result[column]
        converted = pd.to_numeric(original, errors="coerce")

        if (original.notna() & converted.isna()).any():
            raise ValueError(f"Invalid numerical field: {column}")

        available = converted.dropna().astype(float)

        if not np.isfinite(available.to_numpy()).all():
            raise ValueError(f"Nonfinite numerical field: {column}")

        result[column] = converted

    if result[COMPARISON_KEYS].isna().any().any():
        raise ValueError("Incomplete registered comparison key.")

    for key in ["Economic_Scenario", "Policy"]:

        result[key] = result[key].astype(str)

        if result[key].str.strip().eq("").any():
            raise ValueError(f"Empty scenario identifier: {key}")

    if not result["Capacity_Fraction"].between(0, 1).all():
        raise ValueError("Invalid contact capacity.")

    if not result["Retention_Effectiveness"].between(0, 1).all():
        raise ValueError("Invalid retention effectiveness.")

    for column in [
        "Cost_Per_Contact",
        "Retained_Contribution_Margin"
    ]:

        if (result[column] < 0).any():
            raise ValueError(f"Negative economic assumption: {column}")

    if result.duplicated(COMPARISON_KEYS).any():
        raise ValueError(
            "Duplicate policy-capacity-assumption combinations."
        )

    # Do not fill missing outcomes or recompute suppressed values.
    result["Reporting_Eligible"] = True
    result["Hypothetical"] = True
    result["Empirically_Estimated"] = False

    return result.reset_index(drop=True)


def load_scenarios(root):

    frame = load_aggregate_table(
        root,
        "primary_financial_results",
        internal_review=True
    )

    return prepare_scenarios(frame)


def list_assumptions(frame):

    return (
        frame[ASSUMPTION_KEYS]
        .drop_duplicates()
        .sort_values(ASSUMPTION_KEYS)
        .reset_index(drop=True)
    )


def select_assumptions(frame, assumptions):

    if set(assumptions) != set(ASSUMPTION_KEYS):
        raise ValueError("Complete economic assumptions required.")

    mask = pd.Series(True, index=frame.index)

    for key in ASSUMPTION_KEYS:
        mask &= frame[key].eq(assumptions[key])

    result = frame.loc[mask].copy()

    if result.empty:
        raise ValueError("Registered assumption combination unavailable.")

    return result


def select_scenario(frame, policy, capacity):

    selected = frame.loc[
        frame["Policy"].eq(policy)
        & frame["Capacity_Fraction"].eq(capacity)
    ]

    if len(selected) != 1:
        raise ValueError(
            "Expected exactly one registered policy-capacity scenario."
        )

    return selected.iloc[0].to_dict()


def compare_capacities(frame, policy):

    selected = frame.loc[frame["Policy"].eq(policy)].copy()

    if selected.empty:
        raise ValueError("Registered policy unavailable.")

    return selected.sort_values(
        "Capacity_Fraction"
    ).reset_index(drop=True)


def compare_policies(frame, capacity):

    selected = frame.loc[
        frame["Capacity_Fraction"].eq(capacity)
    ].copy()

    if selected.empty:
        raise ValueError("Registered capacity unavailable.")

    return selected.sort_values(
        "Policy"
    ).reset_index(drop=True)


def format_value(value, style="number"):

    if value is None or pd.isna(value):
        return "Unavailable"

    value = float(value)

    if not math.isfinite(value):
        return "Unavailable"

    if style == "money":
        return f"£{value:,.2f}"

    if style == "percentage":
        return f"{value:,.2f}%"

    return f"{value:,.2f}"
