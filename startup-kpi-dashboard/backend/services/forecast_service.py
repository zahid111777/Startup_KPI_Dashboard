import numpy as np
from typing import List, Dict, Any, Optional


def linear_extrapolation(mrr_values: List[float], months_forward: int = 12) -> List[float]:
    """Fit a line to last 3 months of MRR, project forward."""
    if len(mrr_values) < 2:
        return [mrr_values[-1]] * months_forward if mrr_values else [0] * months_forward

    recent = mrr_values[-3:] if len(mrr_values) >= 3 else mrr_values
    x = np.arange(len(recent))
    coeffs = np.polyfit(x, recent, 1)
    slope, intercept = coeffs

    projections = []
    start_x = len(recent)
    for i in range(months_forward):
        value = slope * (start_x + i) + intercept
        projections.append(max(0, float(value)))
    return projections


def exponential_growth(mrr_values: List[float], months_forward: int = 12) -> List[float]:
    """Use last 3-month average growth rate, compound forward."""
    if len(mrr_values) < 2:
        return [mrr_values[-1]] * months_forward if mrr_values else [0] * months_forward

    recent = mrr_values[-3:] if len(mrr_values) >= 3 else mrr_values
    growth_rates = []
    for i in range(1, len(recent)):
        if recent[i - 1] > 0:
            growth_rates.append((recent[i] - recent[i - 1]) / recent[i - 1])
    avg_growth = sum(growth_rates) / len(growth_rates) if growth_rates else 0

    projections = []
    current = mrr_values[-1]
    for _ in range(months_forward):
        current = current * (1 + avg_growth)
        projections.append(max(0, float(current)))
    return projections


def weighted_moving_average(mrr_values: List[float], months_forward: int = 12) -> List[float]:
    """Weight recent months more heavily (0.5, 0.3, 0.2)."""
    if len(mrr_values) < 3:
        return exponential_growth(mrr_values, months_forward)

    weights = [0.2, 0.3, 0.5]
    recent = mrr_values[-3:]

    # Compute weighted MRR and derive growth
    growth_rates = []
    for i in range(1, len(recent)):
        if recent[i - 1] > 0:
            growth_rates.append((recent[i] - recent[i - 1]) / recent[i - 1])

    if not growth_rates:
        return [mrr_values[-1]] * months_forward

    weighted_growth = sum(g * w for g, w in zip(growth_rates, weights[-len(growth_rates):])) / sum(weights[-len(growth_rates):])

    projections = []
    current = mrr_values[-1]
    for _ in range(months_forward):
        current = current * (1 + weighted_growth)
        projections.append(max(0, float(current)))
    return projections


def calculate_runway(cash: float, monthly_burns: List[float]) -> Dict[str, Any]:
    """
    Calculate simple and dynamic runway.
    Dynamic runway uses binary search - O(log n) to find exact cash-out month.
    """
    if not monthly_burns:
        return {"simple_runway": None, "dynamic_runway": None}

    # Simple runway: cash / average burn (last 3 months)
    recent_burns = monthly_burns[-3:] if len(monthly_burns) >= 3 else monthly_burns
    avg_burn = sum(recent_burns) / len(recent_burns)

    if avg_burn <= 0:
        simple_runway = float("inf")
    else:
        simple_runway = cash / avg_burn

    # Dynamic runway with binary search
    dynamic_runway = _binary_search_cashout(cash, monthly_burns)

    return {
        "simple_runway": round(simple_runway, 1) if simple_runway != float("inf") else None,
        "simple_runway_infinite": simple_runway == float("inf"),
        "dynamic_runway": dynamic_runway,
        "avg_monthly_burn": round(avg_burn, 2),
    }


def _binary_search_cashout(cash: float, projected_burns: List[float], max_months: int = 60) -> Optional[int]:
    """Binary search to find exact month cash hits zero. O(log n)."""
    if not projected_burns:
        return None

    # Extend burns if needed
    burns = list(projected_burns)
    while len(burns) < max_months:
        burns.append(burns[-1])

    # Cumulative burn at each month
    cumulative = []
    total = 0
    for b in burns[:max_months]:
        total += max(0, b)  # Only count positive burns
        cumulative.append(total)

    if not cumulative or cumulative[-1] < cash:
        return None  # Cash lasts beyond projection

    # Binary search
    lo, hi = 0, len(cumulative) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cumulative[mid] >= cash:
            hi = mid
        else:
            lo = mid + 1
    return lo + 1  # 1-indexed month


def detect_breakeven(projected_revenues: List[float], projected_expenses: List[float]) -> Dict[str, Any]:
    """Iterate projected months until revenue >= expenses."""
    for i in range(len(projected_revenues)):
        if projected_revenues[i] >= projected_expenses[i]:
            return {
                "break_even_month": i + 1,
                "break_even_mrr": round(projected_revenues[i], 2),
                "months_to_breakeven": i + 1,
            }
    return {
        "break_even_month": None,
        "break_even_mrr": None,
        "months_to_breakeven": None,
    }


def generate_forecast(mrr_values: List[float], burn_values: List[float],
                       cash: float, months_forward: int = 12) -> Dict[str, Any]:
    """Generate complete forecast with all three methods."""
    linear = linear_extrapolation(mrr_values, months_forward)
    exponential = exponential_growth(mrr_values, months_forward)
    weighted = weighted_moving_average(mrr_values, months_forward)

    # Use exponential for runway calculation
    avg_burn = sum(burn_values[-3:]) / len(burn_values[-3:]) if burn_values else 0
    projected_burns = [max(0, avg_burn - rev) for rev in exponential]

    runway = calculate_runway(cash, projected_burns) if cash else None
    breakeven = detect_breakeven(exponential, [avg_burn] * months_forward) if avg_burn > 0 else None

    return {
        "linear": linear,
        "exponential": exponential,
        "weighted": weighted,
        "runway": runway,
        "breakeven": breakeven,
    }
