import json
from typing import List, Dict, Any
from models.customer_cohort import CustomerCohort


def build_cohort_matrix(cohorts: List[CustomerCohort]) -> Dict[str, Any]:
    """
    Build cohort retention matrix.
    Uses coordinate compression for sparse cohort months.
    O(n×m) space and time where n = cohort count, m = max months tracked.
    """
    if not cohorts:
        return {"matrix": [], "labels": [], "stats": {}}

    # Sort cohorts by month
    sorted_cohorts = sorted(cohorts, key=lambda c: c.cohort_month)

    # Coordinate compression: map sparse months to dense indices
    month_to_idx = {}
    for i, c in enumerate(sorted_cohorts):
        month_to_idx[c.cohort_month] = i

    labels = [c.cohort_month for c in sorted_cohorts]
    max_retention_length = 0

    # Build the 2D matrix
    matrix = []
    for cohort in sorted_cohorts:
        retention = json.loads(cohort.retention_by_month) if isinstance(cohort.retention_by_month, str) else cohort.retention_by_month
        max_retention_length = max(max_retention_length, len(retention))
        matrix.append({
            "cohort_month": cohort.cohort_month,
            "cohort_size": cohort.cohort_size,
            "retention": retention,
        })

    # Compute aggregate statistics
    stats = compute_cohort_stats(matrix, max_retention_length)

    return {
        "matrix": matrix,
        "labels": labels,
        "max_months": max_retention_length,
        "stats": stats,
    }


def compute_cohort_stats(matrix: List[Dict], max_months: int) -> Dict[str, Any]:
    """Compute aggregate cohort statistics."""
    if not matrix:
        return {}

    # Collect retention at specific milestones
    milestones = {1: [], 3: [], 6: [], 12: []}

    best_cohort = None
    best_avg_retention = 0
    worst_cohort = None
    worst_avg_retention = 100

    first_month_churns = []

    for row in matrix:
        retention = row["retention"]
        if len(retention) < 2:
            continue

        # Average retention for this cohort
        avg_ret = sum(retention[1:]) / len(retention[1:]) if len(retention) > 1 else 100
        if avg_ret > best_avg_retention:
            best_avg_retention = avg_ret
            best_cohort = row["cohort_month"]
        if avg_ret < worst_avg_retention:
            worst_avg_retention = avg_ret
            worst_cohort = row["cohort_month"]

        # First month churn
        if len(retention) >= 2:
            first_month_churns.append(100 - retention[1])

        # Milestone retention
        for milestone, values in milestones.items():
            if len(retention) > milestone:
                values.append(retention[milestone])

    return {
        "avg_retention_m1": round(sum(milestones[1]) / len(milestones[1]), 1) if milestones[1] else None,
        "avg_retention_m3": round(sum(milestones[3]) / len(milestones[3]), 1) if milestones[3] else None,
        "avg_retention_m6": round(sum(milestones[6]) / len(milestones[6]), 1) if milestones[6] else None,
        "avg_retention_m12": round(sum(milestones[12]) / len(milestones[12]), 1) if milestones[12] else None,
        "best_cohort": best_cohort,
        "worst_cohort": worst_cohort,
        "avg_first_month_churn": round(sum(first_month_churns) / len(first_month_churns), 1) if first_month_churns else None,
    }
