import json
from typing import Dict, Any, List
from services.llm_service import call_llm


def generate_health_check(kpis: Dict[str, Any], alerts: List[Dict], user_provider: str = None) -> Dict[str, str]:
    """Generate AI health check narrative from pre-computed KPIs."""
    current = kpis.get("current", {})
    if not current:
        return {"content": "No metrics available for health check.", "provider": "none", "model": "none"}

    system_prompt = """You are an experienced startup advisor and fractional CFO. 
Write a 150-word health check for this startup based on the exact KPI data provided. 
Reference the specific numbers. Identify the single most important metric to focus on. 
Give one specific, actionable recommendation. Never give generic advice — every sentence must be data-specific."""

    runway = current.get('runway_months', 'N/A')
    runway_display = 'Infinite (cash flow positive)' if runway is not None and runway >= 9999 else f'{runway} months'

    user_content = f"""Current KPIs:
- MRR: ${current.get('mrr', 0):,.0f}
- ARR: ${current.get('arr', 0):,.0f}
- MoM Growth: {current.get('mom_growth_rate', 0):.1f}%
- Churn Rate: {current.get('churn_rate', 0):.1f}%
- CAC: ${current.get('cac', 0):,.0f}
- LTV: ${current.get('ltv', 0):,.0f}
- LTV:CAC Ratio: {current.get('ltv_cac_ratio', 0):.1f}:1
- Burn Rate: ${current.get('burn_rate', 0):,.0f}/month
- Runway: {runway_display}
- NRR: {current.get('nrr', 0):.0f}%

Active Alerts: {json.dumps(alerts, default=str)}"""

    return call_llm(system_prompt, user_content, preferred_provider=user_provider)


def generate_investor_update(kpis: Dict[str, Any], profile: dict = None,
                              scenarios: dict = None, user_provider: str = None) -> Dict[str, str]:
    """Generate investor update narrative from pre-computed KPIs."""
    current = kpis.get("current", {})
    monthly = kpis.get("monthly", [])
    if not current:
        return {"content": "No metrics available for investor update.", "provider": "none", "model": "none"}

    stage = profile.get("funding_stage", "unknown") if profile else "unknown"
    company = profile.get("company_name", "the company") if profile else "the company"

    system_prompt = f"""You are writing a professional investor update for {company}, a {stage} stage startup.
Write a 300-word investor update covering:
1. Highlights and key wins
2. Key metrics with context vs previous month
3. Challenges being addressed
4. Next month priorities
5. Funding/ask section if runway is below 9 months
Tone: confident, transparent, forward-looking."""

    prev = monthly[-2] if len(monthly) >= 2 else {}
    user_content = f"""Current Month KPIs:
- MRR: ${current.get('mrr', 0):,.0f} (prev: ${prev.get('mrr', 0):,.0f})
- ARR: ${current.get('arr', 0):,.0f}
- Growth: {current.get('mom_growth_rate', 0):.1f}%
- Churn: {current.get('churn_rate', 0):.1f}%
- New Customers: {current.get('new_customers', 0)}
- Total Customers: {current.get('total_customers', 0)}
- CAC: ${current.get('cac', 0):,.0f}
- LTV:CAC: {current.get('ltv_cac_ratio', 0):.1f}:1
- Burn Rate: ${current.get('burn_rate', 0):,.0f}/month
- Runway: {'Infinite (cash flow positive)' if current.get('runway_months', 0) >= 9999 else str(current.get('runway_months', 'N/A')) + ' months'}
- Cash: ${current.get('cash_in_bank', 0):,.0f}

Notes: {current.get('notes', 'None')}
Scenarios: {json.dumps(scenarios, default=str) if scenarios else 'Not available'}"""

    return call_llm(system_prompt, user_content, preferred_provider=user_provider)


def answer_qa(question: str, kpis: Dict[str, Any], user_provider: str = None) -> Dict[str, str]:
    """Answer Q&A about KPIs using only provided data."""
    current = kpis.get("current", {})

    system_prompt = """You are a friendly startup financial analyst chatbot. Answer the user's question using the KPI data provided below.
Be specific and reference exact numbers when relevant. For greetings or general questions, respond warmly and offer to help analyze their KPIs.
If a question requires data that is truly not available in the summary, let them know what data is missing.
Keep answers concise (2-4 sentences)."""

    user_content = f"""KPI Summary:
{json.dumps(current, default=str, indent=2)}

Question: {question}"""

    return call_llm(system_prompt, user_content, preferred_provider=user_provider)
