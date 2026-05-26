import pandas as pd
from typing import List, Dict, Any, Optional
from models.monthly_metric import MonthlyMetric


def compute_all_kpis(metrics: List[MonthlyMetric]) -> Dict[str, Any]:
    """Compute all KPIs from monthly metrics using pure Python math and pandas."""
    if not metrics:
        return {"error": "No metrics available"}

    # Sort by year and month
    sorted_metrics = sorted(metrics, key=lambda m: (m.year, m.month))

    results = {}
    monthly_kpis = []

    for i, m in enumerate(sorted_metrics):
        key = (m.year, m.month)
        kpi = {
            "year": m.year,
            "month": m.month,
            "mrr": m.mrr,
            "arr": m.mrr * 12,
            "total_customers": m.total_customers,
            "new_customers": m.new_customers,
            "churned_customers": m.churned_customers,
            "operating_expenses": m.operating_expenses,
            "cac_spend": m.cac_spend,
            "cash_in_bank": m.cash_in_bank,
        }

        # MoM Growth Rate
        if i > 0 and sorted_metrics[i - 1].mrr > 0:
            prev_mrr = sorted_metrics[i - 1].mrr
            kpi["mom_growth_rate"] = ((m.mrr - prev_mrr) / prev_mrr) * 100
        else:
            kpi["mom_growth_rate"] = 0.0

        # Churn Rate
        total_start = m.total_customers + m.churned_customers - m.new_customers
        if total_start > 0:
            kpi["churn_rate"] = (m.churned_customers / total_start) * 100
        else:
            kpi["churn_rate"] = 0.0

        # CAC
        if m.new_customers > 0:
            kpi["cac"] = m.cac_spend / m.new_customers
        else:
            kpi["cac"] = 999999.0 if m.cac_spend > 0 else 0.0

        # ARPU
        if m.total_customers > 0:
            kpi["arpu"] = m.mrr / m.total_customers
        else:
            kpi["arpu"] = 0.0

        # Monthly churn rate as decimal for LTV
        monthly_churn_decimal = kpi["churn_rate"] / 100 if kpi["churn_rate"] > 0 else 0.0

        # LTV
        if monthly_churn_decimal > 0:
            kpi["ltv"] = kpi["arpu"] / monthly_churn_decimal
        else:
            kpi["ltv"] = kpi["arpu"] * 120  # Cap at 10 years if no churn

        # LTV:CAC Ratio
        if kpi["cac"] > 0 and kpi["cac"] < 999999:
            kpi["ltv_cac_ratio"] = kpi["ltv"] / kpi["cac"]
        else:
            kpi["ltv_cac_ratio"] = 0.0

        # Payback Period (months)
        gross_margin = 0.8  # Default 80% for SaaS
        if kpi["cac"] > 0 and kpi["arpu"] > 0 and kpi["cac"] < 999999:
            kpi["payback_period"] = kpi["cac"] / (kpi["arpu"] * gross_margin)
        else:
            kpi["payback_period"] = 0.0

        # Burn Rate
        total_revenue = m.mrr + (m.revenue_non_recurring or 0)
        kpi["burn_rate"] = m.operating_expenses - total_revenue
        kpi["total_revenue"] = total_revenue

        # Runway
        if m.cash_in_bank is not None and kpi["burn_rate"] > 0:
            kpi["runway_months"] = round(m.cash_in_bank / kpi["burn_rate"], 1)
        elif kpi["burn_rate"] <= 0:
            kpi["runway_months"] = 9999  # Cash flow positive — effectively infinite
        else:
            kpi["runway_months"] = None

        # Gross Margin (assuming COGS is 20% of revenue for SaaS)
        if total_revenue > 0:
            cogs = total_revenue * 0.2
            kpi["gross_margin"] = ((total_revenue - cogs) / total_revenue) * 100
        else:
            kpi["gross_margin"] = 0.0

        # NRR (Net Revenue Retention)
        if i > 0:
            starting_mrr = sorted_metrics[i - 1].mrr
            if starting_mrr > 0:
                expansion = max(0, m.mrr - starting_mrr + (m.churned_customers * kpi["arpu"]))
                churn_revenue = m.churned_customers * kpi["arpu"]
                kpi["nrr"] = ((starting_mrr + expansion - churn_revenue) / starting_mrr) * 100
            else:
                kpi["nrr"] = 100.0
        else:
            kpi["nrr"] = 100.0

        monthly_kpis.append(kpi)
        results[key] = kpi

    # Sliding window trends (window size = 3)
    trends = compute_sliding_window_trends(monthly_kpis, window_size=3)

    # Current (latest) KPIs
    latest = monthly_kpis[-1] if monthly_kpis else {}

    return {
        "current": latest,
        "monthly": monthly_kpis,
        "trends": trends,
        "lookup": results,
    }


def compute_sliding_window_trends(monthly_kpis: List[Dict], window_size: int = 3) -> Dict[str, List]:
    """Use sliding window of size 3 for rolling averages. O(n) computation."""
    if len(monthly_kpis) < window_size:
        return {
            "mrr_growth_trend": [k.get("mom_growth_rate", 0) for k in monthly_kpis],
            "churn_trend": [k.get("churn_rate", 0) for k in monthly_kpis],
            "burn_trend": [k.get("burn_rate", 0) for k in monthly_kpis],
        }

    mrr_growth_trend = []
    churn_trend = []
    burn_trend = []

    # Initialize sliding window sums
    growth_sum = sum(k.get("mom_growth_rate", 0) for k in monthly_kpis[:window_size])
    churn_sum = sum(k.get("churn_rate", 0) for k in monthly_kpis[:window_size])
    burn_sum = sum(k.get("burn_rate", 0) for k in monthly_kpis[:window_size])

    mrr_growth_trend.append(growth_sum / window_size)
    churn_trend.append(churn_sum / window_size)
    burn_trend.append(burn_sum / window_size)

    # Slide the window
    for i in range(window_size, len(monthly_kpis)):
        growth_sum += monthly_kpis[i].get("mom_growth_rate", 0) - monthly_kpis[i - window_size].get("mom_growth_rate", 0)
        churn_sum += monthly_kpis[i].get("churn_rate", 0) - monthly_kpis[i - window_size].get("churn_rate", 0)
        burn_sum += monthly_kpis[i].get("burn_rate", 0) - monthly_kpis[i - window_size].get("burn_rate", 0)

        mrr_growth_trend.append(growth_sum / window_size)
        churn_trend.append(churn_sum / window_size)
        burn_trend.append(burn_sum / window_size)

    return {
        "mrr_growth_trend": mrr_growth_trend,
        "churn_trend": churn_trend,
        "burn_trend": burn_trend,
    }


def compute_health_score(kpis: Dict[str, Any]) -> int:
    """Compute a 0-100 health score based on current KPIs."""
    current = kpis.get("current", {})
    if not current:
        return 0

    score = 50  # Start at neutral

    # Growth rate contribution (+/- 15)
    growth = current.get("mom_growth_rate", 0)
    if growth > 10:
        score += 15
    elif growth > 5:
        score += 10
    elif growth > 0:
        score += 5
    elif growth < -5:
        score -= 15
    elif growth < 0:
        score -= 10

    # Churn rate contribution (+/- 15)
    churn = current.get("churn_rate", 0)
    if churn < 2:
        score += 15
    elif churn < 5:
        score += 10
    elif churn < 10:
        score += 0
    elif churn < 15:
        score -= 10
    else:
        score -= 15

    # LTV:CAC ratio (+/- 10)
    ltv_cac = current.get("ltv_cac_ratio", 0)
    if ltv_cac >= 5:
        score += 10
    elif ltv_cac >= 3:
        score += 7
    elif ltv_cac >= 1:
        score += 3
    else:
        score -= 10

    # Runway (+/- 10)
    runway = current.get("runway_months")
    if runway is None:
        score += 0
    elif runway >= 9999:
        score += 10
    elif runway > 18:
        score += 10
    elif runway > 12:
        score += 5
    elif runway > 6:
        score -= 5
    else:
        score -= 10

    return max(0, min(100, score))
