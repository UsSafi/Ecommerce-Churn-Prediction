"""Hypothetical customer retention financial calculations."""

from decimal import Decimal, InvalidOperation, localcontext


CURRENCY = "GBP"


DEFAULT_ASSUMPTIONS = {
    "contacts": 500,
    "churn_probability": 0.60,
    "retention_effectiveness": 0.20,
    "contribution_margin": 100,
    "cost_per_contact": 5
}


def parse_decimal(value, name):

    if isinstance(value, bool):
        raise ValueError(f"{name}: Boolean input is invalid.")

    try:
        number = Decimal(str(value).strip())

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{name}: invalid numeric value.")

    if not number.is_finite():
        raise ValueError(f"{name}: finite value required.")

    return number


def calculate_financial_scenario(
    contacts,
    churn_probability,
    retention_effectiveness,
    contribution_margin,
    cost_per_contact
):
    """Calculate hypothetical incremental campaign outcomes."""

    n = parse_decimal(contacts, "Contacts")
    p = parse_decimal(churn_probability, "Churn probability")
    e = parse_decimal(retention_effectiveness, "Effectiveness")
    v = parse_decimal(contribution_margin, "Contribution margin")
    c = parse_decimal(cost_per_contact, "Cost per contact")

    # Conservative local demonstration limits.

    if n < 0 or n != n.to_integral_value():
        raise ValueError("Contacts must be a nonnegative whole number.")

    if n > 1_000_000_000:
        raise ValueError("Contact count exceeds demonstration limits.")

    if not 0 <= p <= 1:
        raise ValueError("Churn probability must be between 0 and 1.")

    if not 0 <= e <= 1:
        raise ValueError("Effectiveness must be between 0 and 1.")

    if not 0 <= v <= 1_000_000_000:
        raise ValueError("Contribution margin is outside allowed limits.")

    if not 0 <= c <= 1_000_000_000:
        raise ValueError("Intervention cost is outside allowed limits.")

    with localcontext() as context:

        context.prec = 40

        expected_churn = n * p
        prevented = expected_churn * e

        gross = prevented * v
        total_cost = n * c
        net = gross - total_cost

        roi = (
            net / total_cost * 100
            if total_cost > 0
            else None
        )

        benefit_cost = (
            gross / total_cost
            if total_cost > 0
            else None
        )

        net_per_contact = (
            net / n
            if n > 0
            else None
        )

        cost_per_retention = (
            total_cost / prevented
            if prevented > 0
            else None
        )

        # Minimum effectiveness required for nonnegative benefit.

        effectiveness_denominator = p * v

        if c == 0:
            break_even_effectiveness = Decimal(0)

        elif effectiveness_denominator > 0:
            break_even_effectiveness = (
                c / effectiveness_denominator
            )

        else:
            break_even_effectiveness = None

        feasible = (
            break_even_effectiveness is not None
            and break_even_effectiveness <= 1
        )

        # Minimum contribution margin required for nonnegative benefit.

        margin_denominator = p * e

        if c == 0:
            break_even_margin = Decimal(0)

        elif margin_denominator > 0:
            break_even_margin = c / margin_denominator

        else:
            break_even_margin = None

        break_even_cost = p * e * v

        if n == 0:
            status = "No campaign"

        elif net > 0:
            status = "Positive hypothetical net benefit"

        elif net < 0:
            status = "Negative hypothetical net benefit"

        else:
            status = "Break-even"

        return {
            "Currency": CURRENCY,
            "Contacts": int(n),
            "Assumed_Churn_Probability": p,
            "Retention_Effectiveness": e,
            "Retained_Contribution_Margin": v,
            "Cost_Per_Contact": c,
            "Expected_Churn_In_Contacts": expected_churn,
            "Expected_Prevented_Churn": prevented,
            "Expected_Gross_Benefit": gross,
            "Total_Intervention_Cost": total_cost,
            "Expected_Net_Benefit": net,
            "Hypothetical_ROI_Percent": roi,
            "Benefit_Cost_Ratio": benefit_cost,
            "Net_Benefit_Per_Contact": net_per_contact,
            "Cost_Per_Expected_Retention": cost_per_retention,
            "Break_Even_Effectiveness": break_even_effectiveness,
            "Break_Even_Margin": break_even_margin,
            "Break_Even_Cost_Per_Contact": break_even_cost,
            "Break_Even_Feasible_Within_100_Percent": feasible,
            "Status": status,
            "Hypothetical": True,
            "Empirically_Estimated": False
        }


def format_money(value):

    if value is None:
        return "Undefined"

    return f"£{value:,.2f}"


def format_percentage(value, fraction=False):

    if value is None:
        return "Undefined"

    if fraction:
        value = value * 100

    return f"{value:,.2f}%"
