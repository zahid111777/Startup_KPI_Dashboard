"""Test script for all backend API endpoints."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import json

BASE = "http://127.0.0.1:9000"
TOKEN = None

def test(name, method, url, data=None, headers=None, expect=None):
    global TOKEN
    h = {"Content-Type": "application/json"}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    if headers:
        h.update(headers)
    
    try:
        if method == "GET":
            r = requests.get(f"{BASE}{url}", headers=h, timeout=10)
        elif method == "POST":
            r = requests.post(f"{BASE}{url}", json=data, headers=h, timeout=10)
        elif method == "PUT":
            r = requests.put(f"{BASE}{url}", json=data, headers=h, timeout=10)
        elif method == "DELETE":
            r = requests.delete(f"{BASE}{url}", headers=h, timeout=10)
        
        status = "PASS" if (expect is None or r.status_code == expect) else "FAIL"
        print(f"  [{status}] {name}: {r.status_code}")
        if r.status_code >= 400:
            print(f"    Response: {r.text[:200]}")
        try:
            return r.json()
        except:
            return r.text
    except Exception as e:
        print(f"  [ERROR] {name}: {e}")
        return None


print("=" * 60)
print("STARTUP KPI DASHBOARD - API TEST SUITE")
print("=" * 60)

# 1. Health check
print("\n--- Health & Root ---")
test("Root", "GET", "/")
test("Health", "GET", "/health")

# 2. Auth
print("\n--- Authentication ---")
result = test("Register", "POST", "/auth/register", {
    "full_name": "John Founder",
    "email": "john@startup.com", 
    "password": "TestPass123!",
    "role": "founder"
}, expect=201)

result = test("Login", "POST", "/auth/login", {
    "email": "john@startup.com",
    "password": "TestPass123!"
})
if result and "access_token" in result:
    TOKEN = result["access_token"]
    print(f"    Token obtained: {TOKEN[:20]}...")

test("Get Me", "GET", "/auth/me")

# 3. Startup Profile
print("\n--- Startup Profile ---")
test("Update Profile", "PUT", "/settings/profile", {
    "company_name": "TechStartup Inc",
    "industry": "SaaS",
    "founded_date": "2025-01-01",
    "currency": "USD",
    "business_model": "saas",
    "funding_stage": "seed",
    "investor_update_frequency": "monthly"
})
test("Get Profile", "GET", "/settings/profile")

# 4. Metrics - Add multiple months
print("\n--- Monthly Metrics ---")
months_data = [
    {"month": 1, "year": 2026, "mrr": 5000, "new_customers": 10, "churned_customers": 1, "total_customers": 50, "cac_spend": 2000, "operating_expenses": 15000, "cash_in_bank": 200000, "notes": "Launched v2"},
    {"month": 2, "year": 2026, "mrr": 7500, "new_customers": 15, "churned_customers": 2, "total_customers": 63, "cac_spend": 3000, "operating_expenses": 16000, "cash_in_bank": 190000, "notes": "Product-market fit improving"},
    {"month": 3, "year": 2026, "mrr": 11000, "new_customers": 20, "churned_customers": 3, "total_customers": 80, "cac_spend": 4000, "operating_expenses": 18000, "cash_in_bank": 185000, "notes": "Series A prep started"},
    {"month": 4, "year": 2026, "mrr": 15000, "new_customers": 25, "churned_customers": 2, "total_customers": 103, "cac_spend": 5000, "operating_expenses": 20000, "cash_in_bank": 180000, "notes": "Strong growth month"},
]
for m in months_data:
    test(f"Add Metric {m['year']}-{m['month']:02d}", "POST", "/metrics", m, expect=201)

test("List All Metrics", "GET", "/metrics")
test("Get Single Month", "GET", "/metrics/2026/3")

# 5. Analytics
print("\n--- Analytics ---")
test("Get KPIs", "GET", "/analytics/kpis")
test("Get Trends", "GET", "/analytics/trends")
test("Get Runway", "GET", "/analytics/runway")
test("Get Health Score", "GET", "/analytics/health-score")
test("Get Thresholds", "GET", "/analytics/thresholds")

# 6. Cohorts
print("\n--- Cohorts ---")
test("Add Cohort Jan", "POST", "/cohorts", {
    "cohort_month": "2026-01",
    "cohort_size": 50,
    "retention_by_month": [100, 85, 72, 65, 60]
}, expect=201)
test("Add Cohort Feb", "POST", "/cohorts", {
    "cohort_month": "2026-02",
    "cohort_size": 63,
    "retention_by_month": [100, 88, 75, 68]
}, expect=201)
test("Get Cohort Matrix", "GET", "/cohorts")

# 7. Scenarios
print("\n--- Scenarios ---")
test("Create Scenario", "POST", "/scenarios", {
    "name": "Current Trajectory",
    "base_mrr": 15000,
    "growth_rate_monthly": 10,
    "churn_rate": 3,
    "burn_rate": 20000,
    "scenario_type": "comparison"
}, expect=201)
test("List Scenarios", "GET", "/scenarios")

# 8. Settings
print("\n--- Settings ---")
test("Provider Status", "GET", "/settings/providers")
test("Test Provider", "POST", "/settings/providers/test")

# 9. AI Insights (may fail if no API key works)
print("\n--- AI Insights (LLM-dependent) ---")
test("Health Check", "POST", "/insights/health-check")
test("Investor Update", "POST", "/insights/investor-update")
test("Q&A", "POST", "/insights/qa", {"question": "What is our current runway?"})

# 10. Export
print("\n--- Export ---")
test("Investor PDF", "GET", "/export/investor-pdf")

# 11. Admin
print("\n--- Admin (requires admin role) ---")
# Register admin
TOKEN = None
test("Register Admin", "POST", "/auth/register", {
    "full_name": "Admin User",
    "email": "admin@startup.com",
    "password": "AdminPass123!",
    "role": "admin"
}, expect=201)
result = test("Login Admin", "POST", "/auth/login", {
    "email": "admin@startup.com",
    "password": "AdminPass123!"
})
if result and "access_token" in result:
    TOKEN = result["access_token"]

test("Admin Stats", "GET", "/admin/stats")
test("Admin Users", "GET", "/admin/users")

print("\n" + "=" * 60)
print("TEST SUITE COMPLETE")
print("=" * 60)
