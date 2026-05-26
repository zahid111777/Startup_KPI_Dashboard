import json
from typing import Dict, Any, List, Optional

# Memoization cache for scenario computations
_scenario_cache: Dict[str, Dict[str, Any]] = {}


def _cache_key(base_mrr: float, growth_rate: float, churn_rate: float,
               burn_rate: float, cash: float) -> str:
    return f"{base_mrr}:{growth_rate}:{churn_rate}:{burn_rate}:{cash}"


def compute_scenario(base_mrr: float, growth_rate_monthly: float,
                     churn_rate: float, burn_rate: float,
                     cash_in_bank: float = 0,
                     one_time_expenses: Optional[List[dict]] = None,
                     months: int = 24) -> Dict[str, Any]:
    """Compute a single scenario projection for N months."""
    key = _cache_key(base_mrr, growth_rate_monthly, churn_rate, burn_rate, cash_in_bank)
    if key in _scenario_cache:
        return _scenario_cache[key]

    mrr_projection = []
    cash_projection = []
    current_mrr = base_mrr
    current_cash = cash_in_bank

    breakeven_month = None
    cashout_month = None

    ote_by_month = {}
    if one_time_expenses:
        for ote in one_time_expenses:
            m = ote.get("month", 1)
            ote_by_month[m] = ote_by_month.get(m, 0) + ote.get("amount", 0)

    for month_num in range(1, months + 1):
        # Apply growth and churn
        new_revenue = current_mrr * (growth_rate_monthly / 100)
        lost_revenue = current_mrr * (churn_rate / 100)
        current_mrr = current_mrr + new_revenue - lost_revenue
        current_mrr = max(0, current_mrr)

        # Monthly cash flow
        monthly_burn = burn_rate + ote_by_month.get(month_num, 0)
        net_cash_flow = current_mrr - monthly_burn
        current_cash += net_cash_flow

        mrr_projection.append(round(current_mrr, 2))
        cash_projection.append(round(current_cash, 2))

        # Check breakeven
        if breakeven_month is None and current_mrr >= burn_rate:
            breakeven_month = month_num

        # Check cash-out
        if cashout_month is None and current_cash <= 0:
            cashout_month = month_num

    result = {
        "mrr_projection": mrr_projection,
        "cash_projection": cash_projection,
        "breakeven_month": breakeven_month,
        "cashout_month": cashout_month,
        "revenue_month_12": mrr_projection[11] if len(mrr_projection) >= 12 else None,
        "revenue_month_24": mrr_projection[23] if len(mrr_projection) >= 24 else None,
    }

    _scenario_cache[key] = result
    return result


def generate_three_scenarios(base_mrr: float, growth_rate: float,
                              churn_rate: float, burn_rate: float,
                              cash_in_bank: float = 0) -> Dict[str, Any]:
    """Generate optimistic, realistic, and pessimistic scenarios."""
    optimistic = compute_scenario(
        base_mrr=base_mrr,
        growth_rate_monthly=growth_rate * 1.5,
        churn_rate=churn_rate * 0.7,
        burn_rate=burn_rate,
        cash_in_bank=cash_in_bank,
    )

    realistic = compute_scenario(
        base_mrr=base_mrr,
        growth_rate_monthly=growth_rate,
        churn_rate=churn_rate,
        burn_rate=burn_rate,
        cash_in_bank=cash_in_bank,
    )

    pessimistic = compute_scenario(
        base_mrr=base_mrr,
        growth_rate_monthly=growth_rate * 0.7,
        churn_rate=churn_rate * 1.5,
        burn_rate=burn_rate,
        cash_in_bank=cash_in_bank,
    )

    return {
        "optimistic": optimistic,
        "realistic": realistic,
        "pessimistic": pessimistic,
    }


def clear_scenario_cache():
    """Clear the memoization cache."""
    global _scenario_cache
    _scenario_cache = {}
