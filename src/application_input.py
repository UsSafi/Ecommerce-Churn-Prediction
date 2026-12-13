"""Conservative validation of frozen model feature inputs."""

import math
from decimal import Decimal, InvalidOperation

import pandas as pd


def validate_input(values, rules):
    """Return a one-row typed DataFrame or reject invalid inputs."""

    schema = rules["Feature_Schema"]
    expected = [record["Feature"] for record in schema]

    missing = set(expected) - set(values)
    unexpected = set(values) - set(expected)

    if missing or unexpected:
        raise ValueError(
            f"Missing features: {sorted(missing)}; "
            f"Unexpected features: {sorted(unexpected)}"
        )

    result = {}

    for record in schema:

        name = record["Feature"]
        dtype = pd.api.types.pandas_dtype(record["Expected_Dtype"])
        value = values[name]

        absent = value is None or (
            isinstance(value, str) and not value.strip()
        )

        if absent:

            if name not in rules["Conditionally_Nullable"]:
                raise ValueError(f"{name}: a value is required.")

            result[name] = float("nan")
            continue

        if name in rules["Categorical_Values"]:

            if value not in rules["Categorical_Values"][name]:
                raise ValueError(f"{name}: unknown category.")

            result[name] = value

        elif pd.api.types.is_bool_dtype(dtype):

            text = str(value).strip().lower()

            if text not in {"true", "false"}:
                raise ValueError(f"{name}: select True or False.")

            result[name] = text == "true"

        elif pd.api.types.is_numeric_dtype(dtype):

            try:
                number = Decimal(str(value).strip())
            except InvalidOperation:
                raise ValueError(f"{name}: invalid numeric value.")

            if not number.is_finite():
                raise ValueError(f"{name}: nonfinite value.")

            if (
                name not in rules["Signed_Numeric_Features"]
                and number < 0
            ):
                raise ValueError(f"{name}: negative value prohibited.")

            if (
                name in rules["Unit_Interval_Features"]
                and not 0 <= number <= 1
            ):
                raise ValueError(f"{name}: expected a fraction from 0 to 1.")

            if pd.api.types.is_integer_dtype(dtype):

                if number != number.to_integral_value():
                    raise ValueError(f"{name}: whole number required.")

                result[name] = int(number)

            else:
                converted = float(number)

                if not math.isfinite(converted):
                    raise ValueError(f"{name}: value outside numeric range.")

                result[name] = converted

        else:
            raise ValueError(f"{name}: unsupported feature type.")

    # Cross-feature consistency checks.

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def has_value(name):
        return not pd.isna(result[name])

    frequency = result["purchase_frequency"]
    cancellations = result["cancellation_frequency"]

    require(frequency >= 1, "At least one purchase is required.")

    require(
        result["is_repeat_purchaser"] == (frequency >= 2),
        "Repeat-purchaser flag conflicts with purchase frequency."
    )

    require(
        result["has_cancellation_activity"] == (cancellations > 0),
        "Cancellation flag conflicts with cancellation frequency."
    )

    require(
        result["purchase_interval_count"] == max(frequency - 1, 0),
        "Purchase interval count conflicts with purchase frequency."
    )

    require(
        result["has_purchase_intervals"]
        == (result["purchase_interval_count"] > 0),
        "Purchase interval availability flag is inconsistent."
    )

    if cancellations == 0:

        require(
            all(result[name] == 0 for name in [
                "cancellation_lines",
                "cancelled_units",
                "cancellation_value_gbp"
            ]),
            "Zero cancellations conflict with cancellation measurements."
        )

    else:

        require(
            has_value("average_cancellation_value_gbp"),
            "Average cancellation value is required when cancellations exist."
        )

    if result["has_purchase_intervals"]:

        require(
            all(has_value(name) for name in [
                "average_interpurchase_days",
                "median_interpurchase_days",
                "minimum_interpurchase_days",
                "maximum_interpurchase_days"
            ]),
            "Purchase interval measurements are required."
        )

    for flag, fields in [
        (
            "has_order_value_variability_measure",
            ["order_value_stddev_gbp",
             "order_value_coefficient_of_variation"]
        ),
        (
            "has_interval_variability_measure",
            ["interpurchase_stddev_days"]
        )
    ]:

        if result[flag]:
            require(
                all(has_value(name) for name in fields),
                f"{flag}: corresponding measurements are required."
            )

    for low, middle, high in [
        (
            "minimum_order_value_gbp",
            "median_order_value_gbp",
            "maximum_order_value_gbp"
        ),
        (
            "minimum_interpurchase_days",
            "median_interpurchase_days",
            "maximum_interpurchase_days"
        )
    ]:

        if all(has_value(name) for name in [low, middle, high]):
            require(
                result[low] <= result[middle] <= result[high],
                f"Inconsistent minimum, median and maximum: {middle}"
            )

    # Preserve the original predictor types and ordering.

    frame = pd.DataFrame([result], columns=expected)

    for record in schema:

        name = record["Feature"]

        try:
            frame[name] = frame[name].astype(
                record["Expected_Dtype"]
            )
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError(f"{name}: cannot preserve required dtype.") from error

        if record["Numeric"] and not record["Boolean"]:

            original = result[name]

            if not pd.isna(original):
                converted = frame[name].iloc[0]

                if not math.isfinite(float(converted)):
                    raise ValueError(f"{name}: conversion overflow.")

                if (
                    pd.api.types.is_integer_dtype(frame[name].dtype)
                    and int(converted) != original
                ):
                    raise ValueError(f"{name}: integer conversion overflow.")

    return frame


INPUT_RULES = {'Schema_Version': 1, 'Operation_ID': 'APP-010', 'Feature_Schema': [{'Position': 0, 'Feature': 'recency_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 1, 'Feature': 'purchase_frequency', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 2, 'Feature': 'gross_purchase_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 3, 'Feature': 'purchase_lines', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 4, 'Feature': 'purchased_units', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 5, 'Feature': 'distinct_products_purchased', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 6, 'Feature': 'average_units_per_order', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 7, 'Feature': 'average_distinct_products_per_order', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 8, 'Feature': 'average_lines_per_order', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 9, 'Feature': 'is_repeat_purchaser', 'Expected_Dtype': 'bool', 'Numeric': True, 'Boolean': True, 'Required': True}, {'Position': 10, 'Feature': 'average_order_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 11, 'Feature': 'median_order_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 12, 'Feature': 'order_value_stddev_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 13, 'Feature': 'minimum_order_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 14, 'Feature': 'maximum_order_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 15, 'Feature': 'average_purchase_value_per_unit_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 16, 'Feature': 'order_value_coefficient_of_variation', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 17, 'Feature': 'has_order_value_variability_measure', 'Expected_Dtype': 'bool', 'Numeric': True, 'Boolean': True, 'Required': True}, {'Position': 18, 'Feature': 'cancellation_frequency', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 19, 'Feature': 'cancellation_lines', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 20, 'Feature': 'cancelled_units', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 21, 'Feature': 'cancellation_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 22, 'Feature': 'average_cancellation_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 23, 'Feature': 'cancellation_value_ratio', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 24, 'Feature': 'cancellation_event_ratio', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 25, 'Feature': 'cancellation_unit_ratio', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 26, 'Feature': 'net_merchandise_value_gbp', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 27, 'Feature': 'has_cancellation_activity', 'Expected_Dtype': 'bool', 'Numeric': True, 'Boolean': True, 'Required': True}, {'Position': 28, 'Feature': 'activity_duration_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 29, 'Feature': 'observed_followup_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 30, 'Feature': 'purchase_interval_count', 'Expected_Dtype': 'int64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 31, 'Feature': 'average_interpurchase_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 32, 'Feature': 'median_interpurchase_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 33, 'Feature': 'interpurchase_stddev_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 34, 'Feature': 'minimum_interpurchase_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 35, 'Feature': 'maximum_interpurchase_days', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 36, 'Feature': 'has_purchase_intervals', 'Expected_Dtype': 'bool', 'Numeric': True, 'Boolean': True, 'Required': True}, {'Position': 37, 'Feature': 'has_interval_variability_measure', 'Expected_Dtype': 'bool', 'Numeric': True, 'Boolean': True, 'Required': True}, {'Position': 38, 'Feature': 'uk_purchase_line_share', 'Expected_Dtype': 'float64', 'Numeric': True, 'Boolean': False, 'Required': True}, {'Position': 39, 'Feature': 'customer_market_profile', 'Expected_Dtype': 'string', 'Numeric': False, 'Boolean': False, 'Required': True}], 'Categorical_Values': {'customer_market_profile': ['UK Market', 'Other Known Markets', 'Unknown Market', 'Multiple Market Classifications']}, 'Conditionally_Nullable': ['average_cancellation_value_gbp', 'order_value_stddev_gbp', 'order_value_coefficient_of_variation', 'average_interpurchase_days', 'median_interpurchase_days', 'interpurchase_stddev_days', 'minimum_interpurchase_days', 'maximum_interpurchase_days'], 'Signed_Numeric_Features': ['net_merchandise_value_gbp'], 'Unit_Interval_Features': ['uk_purchase_line_share'], 'Observation_Window_Days': 180, 'Prediction_Horizon_Days': 90, 'Validation_Scope': 'Conservative synthetic feature input', 'Training_Distribution_Validated': False, 'Raw_Transaction_Feature_Reconstruction_Implemented': False, 'Customer_Prediction_Enabled': False}

SYNTHETIC_EXAMPLE = {'recency_days': 20, 'purchase_frequency': 3, 'gross_purchase_value_gbp': 300, 'purchase_lines': 12, 'purchased_units': 30, 'distinct_products_purchased': 8, 'average_units_per_order': 10, 'average_distinct_products_per_order': 4, 'average_lines_per_order': 4, 'is_repeat_purchaser': True, 'average_order_value_gbp': 100, 'median_order_value_gbp': 100, 'order_value_stddev_gbp': 0, 'minimum_order_value_gbp': 100, 'maximum_order_value_gbp': 100, 'average_purchase_value_per_unit_gbp': 10, 'order_value_coefficient_of_variation': 0, 'has_order_value_variability_measure': True, 'cancellation_frequency': 0, 'cancellation_lines': 0, 'cancelled_units': 0, 'cancellation_value_gbp': 0, 'average_cancellation_value_gbp': None, 'cancellation_value_ratio': 0, 'cancellation_event_ratio': 0, 'cancellation_unit_ratio': 0, 'net_merchandise_value_gbp': 300, 'has_cancellation_activity': False, 'activity_duration_days': 40, 'observed_followup_days': 60, 'purchase_interval_count': 2, 'average_interpurchase_days': 20, 'median_interpurchase_days': 20, 'interpurchase_stddev_days': 0, 'minimum_interpurchase_days': 20, 'maximum_interpurchase_days': 20, 'has_purchase_intervals': True, 'has_interval_variability_measure': True, 'uk_purchase_line_share': 1, 'customer_market_profile': 'UK Market'}
