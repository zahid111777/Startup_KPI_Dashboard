import heapq
from typing import List, Dict, Any


# Severity scores for priority queue ordering
SEVERITY_SCORES = {
    "CRITICAL": 100,
    "WARNING": 50,
    "INFO": 10,
}


def check_thresholds(kpis: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Check all critical thresholds against current KPIs.
    Uses a priority queue (max-heap) for O(log n) insertion and O(1) peek.
    """
    current = kpis.get("current", {})
    monthly = kpis.get("monthly", [])
    if not current:
        return []

    # Max-heap (negate scores for heapq min-heap)
    alerts_heap = []

    # Runway checks
    runway = current.get("runway_months")
    if runway is not None and runway < 9999:
        if runway < 6:
            heapq.heappush(alerts_heap, (-SEVERITY_SCORES["CRITICAL"], "CRITICAL", "runway",
                           f"Runway is critically low at {runway:.1f} months. Immediate action needed."))
        elif runway < 12:
            heapq.heappush(alerts_heap, (-SEVERITY_SCORES["WARNING"], "WARNING", "runway",
                           f"Runway is {runway:.1f} months. Consider fundraising or reducing burn."))

    # Churn rate checks
    churn = current.get("churn_rate", 0)
    if churn > 10:
        heapq.heappush(alerts_heap, (-SEVERITY_SCORES["CRITICAL"], "CRITICAL", "churn",
                       f"Monthly churn rate is {churn:.1f}% — critically high."))
    elif churn > 5:
        heapq.heappush(alerts_heap, (-SEVERITY_SCORES["WARNING"], "WARNING", "churn",
                       f"Monthly churn rate is {churn:.1f}% — above healthy threshold."))

    # LTV:CAC ratio checks
    ltv_cac = current.get("ltv_cac_ratio", 0)
    if 0 < ltv_cac < 1:
        heapq.heappush(alerts_heap, (-SEVERITY_SCORES["CRITICAL"], "CRITICAL", "ltv_cac",
                       f"LTV:CAC ratio is {ltv_cac:.1f}:1 — losing money on each customer."))
    elif 0 < ltv_cac < 3:
        heapq.heappush(alerts_heap, (-SEVERITY_SCORES["WARNING"], "WARNING", "ltv_cac",
                       f"LTV:CAC ratio is {ltv_cac:.1f}:1 — below healthy 3:1 target."))

    # Consecutive negative growth
    if len(monthly) >= 3:
        recent_growth = [m.get("mom_growth_rate", 0) for m in monthly[-3:]]
        if all(g < 0 for g in recent_growth[-2:]):
            heapq.heappush(alerts_heap, (-SEVERITY_SCORES["WARNING"], "WARNING", "growth",
                           "MRR growth has been negative for 2+ consecutive months."))

    # Burn rate increasing
    if len(monthly) >= 2:
        prev_burn = monthly[-2].get("burn_rate", 0)
        curr_burn = current.get("burn_rate", 0)
        if prev_burn > 0 and curr_burn > 0:
            burn_increase = ((curr_burn - prev_burn) / prev_burn) * 100
            if burn_increase > 20:
                heapq.heappush(alerts_heap, (-SEVERITY_SCORES["WARNING"], "WARNING", "burn_rate",
                               f"Burn rate increased {burn_increase:.0f}% month-over-month."))

    # Cash in bank not updated
    if current.get("cash_in_bank") is None:
        heapq.heappush(alerts_heap, (-SEVERITY_SCORES["INFO"], "INFO", "cash",
                       "Cash in bank not entered. Update for accurate runway calculation."))

    # Extract sorted alerts from heap
    alerts = []
    while alerts_heap:
        neg_score, severity, metric, message = heapq.heappop(alerts_heap)
        alerts.append({
            "severity": severity,
            "metric": metric,
            "message": message,
            "score": -neg_score,
        })

    return alerts
