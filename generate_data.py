#!/usr/bin/env python3
"""
Mal Enterprise BI Foundation — Synthetic Data Generator
Generates realistic synthetic data for a fintech launching Credit, Payments, and Savings products.
All data is synthetic. No real bank data is used.
"""

import csv
import json
import random
import os
from datetime import datetime, timedelta

random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# CONFIGURATION
# ============================================================
NUM_CUSTOMERS = 5000
NUM_CREDIT_APPS = 3200
NUM_LOANS = 1900  # subset of approved apps
NUM_PAYMENTS = 18000
NUM_SAVINGS = 2600
NUM_TRANSACTIONS = 25000

START_DATE = datetime(2024, 9, 1)
END_DATE = datetime(2025, 8, 31)  # 12 months of data

COUNTRIES = ["UAE", "KSA", "Egypt", "Kuwait", "Bahrain"]
COUNTRY_WEIGHTS = [0.45, 0.25, 0.15, 0.10, 0.05]

SEGMENTS = ["Retail", "SME", "Premium"]
SEGMENT_WEIGHTS = [0.70, 0.20, 0.10]

AGE_BANDS = ["18-25", "26-35", "36-45", "46-55", "56+"]
AGE_WEIGHTS = [0.15, 0.35, 0.25, 0.15, 0.10]

CREDIT_PRODUCTS = ["Personal Loan", "BNPL", "Credit Line"]
PAYMENT_TYPES = ["P2P Transfer", "Bill Payment", "Merchant Payment"]
PAYMENT_CHANNELS = ["Mobile App", "Web", "API"]
TXN_CATEGORIES = ["Transfer", "Bill Pay", "Shopping", "Food", "Salary", "Top-up", "Loan Repayment", "Savings Deposit"]

# ============================================================
# HELPER FUNCTIONS
# ============================================================
def random_date(start, end):
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

def weighted_choice(choices, weights):
    return random.choices(choices, weights=weights, k=1)[0]

def format_date(dt):
    return dt.strftime("%Y-%m-%d")

def format_datetime(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")

# ============================================================
# 1. CUSTOMERS
# ============================================================
print("Generating customers...")
customers = []
for i in range(1, NUM_CUSTOMERS + 1):
    signup = random_date(START_DATE, END_DATE)
    # Determine status: some churned, some dormant, most active
    r = random.random()
    if r < 0.08:
        status = "churned"
    elif r < 0.18:
        status = "dormant"
    else:
        status = "active"
    
    customers.append({
        "customer_id": f"C{i:05d}",
        "signup_date": format_date(signup),
        "country": weighted_choice(COUNTRIES, COUNTRY_WEIGHTS),
        "segment": weighted_choice(SEGMENTS, SEGMENT_WEIGHTS),
        "age_band": weighted_choice(AGE_BANDS, AGE_WEIGHTS),
        "status": status
    })

# ============================================================
# 2. CREDIT APPLICATIONS
# ============================================================
print("Generating credit applications...")
credit_apps = []
for i in range(1, NUM_CREDIT_APPS + 1):
    cust = random.choice(customers)
    app_date = random_date(START_DATE, END_DATE)
    product = weighted_choice(CREDIT_PRODUCTS, [0.50, 0.30, 0.20])
    
    # Amount based on product
    if product == "Personal Loan":
        amount = round(random.uniform(5000, 150000), 2)
        term = random.choice([12, 24, 36, 48])
    elif product == "BNPL":
        amount = round(random.uniform(500, 20000), 2)
        term = random.choice([3, 6, 12])
    else:  # Credit Line
        amount = round(random.uniform(10000, 100000), 2)
        term = random.choice([12, 24, 36])
    
    credit_score = random.randint(300, 850)
    
    # Approval logic: higher score = higher approval chance
    if credit_score >= 700:
        approval_chance = 0.82
    elif credit_score >= 600:
        approval_chance = 0.58
    elif credit_score >= 500:
        approval_chance = 0.30
    else:
        approval_chance = 0.10
    
    r = random.random()
    if r < approval_chance:
        status = "approved"
        rate = round(random.uniform(0.08, 0.24), 4)
    elif r < approval_chance + 0.05:
        status = "pending"
        rate = ""
    elif r < approval_chance + 0.08:
        status = "withdrawn"
        rate = ""
    else:
        status = "rejected"
        rate = ""
    
    credit_apps.append({
        "app_id": f"A{i:05d}",
        "customer_id": cust["customer_id"],
        "app_date": format_date(app_date),
        "product_type": product,
        "loan_amount": amount,
        "credit_score": credit_score,
        "status": status,
        "interest_rate": rate,
        "term_months": term
    })

# ============================================================
# 3. LOANS (from approved applications)
# ============================================================
print("Generating loans...")
approved_apps = [a for a in credit_apps if a["status"] == "approved"]
loans = []
for i, app in enumerate(random.sample(approved_apps, min(NUM_LOANS, len(approved_apps))), 1):
    disbursement_date = datetime.strptime(app["app_date"], "%Y-%m-%d") + timedelta(days=random.randint(1, 7))
    
    principal = app["loan_amount"]
    rate = float(app["interest_rate"])
    term = app["term_months"]
    
    # Calculate outstanding balance (some paid down)
    months_elapsed = max(0, (END_DATE - disbursement_date).days // 30)
    if months_elapsed >= term:
        outstanding = 0
        status = "closed"
        dpd = 0
    else:
        # Simple amortization approximation
        remaining_frac = max(0, (term - months_elapsed) / term)
        outstanding = round(principal * remaining_frac * (1 + rate * remaining_frac / 2), 2)
        
        r = random.random()
        if r < 0.04:
            status = "defaulted"
            dpd = random.randint(91, 180)
        elif r < 0.08:
            status = "delinquent"
            dpd = random.randint(31, 90)
        elif r < 0.12:
            status = "delinquent"
            dpd = random.randint(1, 30)
        else:
            status = "active"
            dpd = 0
    
    loans.append({
        "loan_id": f"L{i:05d}",
        "app_id": app["app_id"],
        "customer_id": app["customer_id"],
        "disbursement_date": format_date(disbursement_date),
        "principal": principal,
        "interest_rate": rate,
        "term_months": term,
        "outstanding_balance": outstanding,
        "status": status,
        "days_past_due": dpd,
        "product_type": app["product_type"]
    })

# ============================================================
# 4. PAYMENTS
# ============================================================
print("Generating payments...")
payments = []
for i in range(1, NUM_PAYMENTS + 1):
    cust = random.choice(customers)
    pmt_date = random_date(START_DATE, END_DATE)
    pmt_type = weighted_choice(PAYMENT_TYPES, [0.40, 0.35, 0.25])
    channel = weighted_choice(PAYMENT_CHANNELS, [0.65, 0.25, 0.10])
    
    if pmt_type == "P2P Transfer":
        amount = round(random.uniform(50, 5000), 2)
    elif pmt_type == "Bill Payment":
        amount = round(random.uniform(20, 3000), 2)
    else:
        amount = round(random.uniform(10, 15000), 2)
    
    r = random.random()
    if r < 0.94:
        status = "success"
    elif r < 0.97:
        status = "failed"
    else:
        status = "pending"
    
    payments.append({
        "payment_id": f"P{i:06d}",
        "customer_id": cust["customer_id"],
        "payment_date": format_date(pmt_date),
        "amount": amount,
        "payment_type": pmt_type,
        "channel": channel,
        "status": status
    })

# ============================================================
# 5. SAVINGS ACCOUNTS
# ============================================================
print("Generating savings accounts...")
savings = []
savings_customers = random.sample(customers, min(NUM_SAVINGS, len(customers)))
for i, cust in enumerate(savings_customers, 1):
    open_date = random_date(START_DATE, END_DATE)
    balance = round(random.expovariate(1/15000), 2)
    balance = min(max(balance, 50), 500000)
    rate = round(random.uniform(0.02, 0.06), 4)
    
    r = random.random()
    if r < 0.10:
        status = "dormant"
    elif r < 0.12:
        status = "closed"
    else:
        status = "active"
    
    savings.append({
        "account_id": f"S{i:05d}",
        "customer_id": cust["customer_id"],
        "open_date": format_date(open_date),
        "current_balance": balance,
        "interest_rate": rate,
        "status": status,
        "deposit_count_30d": random.randint(0, 8) if status == "active" else 0,
        "withdrawal_count_30d": random.randint(0, 3) if status == "active" else 0
    })

# ============================================================
# 6. TRANSACTIONS (aggregate activity feed)
# ============================================================
print("Generating transactions...")
transactions = []
for i in range(1, NUM_TRANSACTIONS + 1):
    cust = random.choice(customers)
    txn_date = random_date(START_DATE, END_DATE)
    amount = round(random.uniform(10, 5000), 2)
    txn_type = weighted_choice(["debit", "credit"], [0.55, 0.45])
    channel = weighted_choice(PAYMENT_CHANNELS, [0.60, 0.30, 0.10])
    category = weighted_choice(TXN_CATEGORIES, [0.20, 0.15, 0.15, 0.12, 0.10, 0.10, 0.08, 0.10])
    
    r = random.random()
    if r < 0.93:
        status = "success"
    elif r < 0.97:
        status = "failed"
    else:
        status = "pending"
    
    transactions.append({
        "txn_id": f"T{i:06d}",
        "customer_id": cust["customer_id"],
        "txn_date": format_date(txn_date),
        "amount": amount,
        "type": txn_type,
        "channel": channel,
        "category": category,
        "status": status
    })

# ============================================================
# 7. MONTHLY KPI SUMMARY (12 months)
# ============================================================
print("Generating monthly KPI summary...")
monthly_kpis = []
for i in range(12):
    year = 2024 + (9 + i - 1) // 12
    month = (9 + i - 1) % 12 + 1
    month_start = datetime(year, month, 1)
    month_str = month_start.strftime("%Y-%m")
    next_month = datetime(year + (month // 12), (month % 12) + 1, 1)
    month_end = next_month - timedelta(days=1)
    
    # Filter data for this month
    month_txns = [t for t in transactions if month_str in t["txn_date"][:7] and t["status"] == "success"]
    month_apps = [a for a in credit_apps if month_str in a["app_date"][:7]]
    month_approved = [a for a in month_apps if a["status"] == "approved"]
    month_loans = [l for l in loans if month_str in l["disbursement_date"][:7]]
    month_payments = [p for p in payments if month_str in p["payment_date"][:7] and p["status"] == "success"]
    
    # Active customers — Product definition: ≥1 successful transaction in period
    active_product = len(set(t["customer_id"] for t in month_txns))
    
    # Active customers — Finance definition: revenue-generating activity
    revenue_txns = [t for t in month_txns if t["category"] in ["Loan Repayment", "Bill Pay"]]
    active_finance = len(set(t["customer_id"] for t in revenue_txns))
    
    # Active customers — Credit definition: active loan or credit application
    active_credit_custs = set(l["customer_id"] for l in loans if l["status"] in ["active", "delinquent"])
    active_credit_custs.update(a["customer_id"] for a in month_apps)
    active_credit = len(active_credit_custs)
    
    # Credit metrics — approval rate uses decided apps only (approved + rejected)
    month_decided = [a for a in month_apps if a["status"] in ("approved", "rejected")]
    approval_rate = round(len(month_approved) / len(month_decided) * 100, 1) if month_decided else 0
    total_disbursements = round(sum(l["principal"] for l in month_loans), 2)
    
    # Portfolio metrics (cumulative active loans up to month_end)
    active_loans = [l for l in loans if datetime.strptime(l["disbursement_date"], "%Y-%m-%d") <= month_end and l["status"] != "closed"]
    gross_portfolio = round(sum(l["outstanding_balance"] for l in active_loans), 2)
    npl_loans = [l for l in active_loans if l["days_past_due"] > 90]
    npl_ratio = round(sum(l["outstanding_balance"] for l in npl_loans) / gross_portfolio * 100, 2) if gross_portfolio else 0
    par30_loans = [l for l in active_loans if l["days_past_due"] > 30]
    par30 = round(sum(l["outstanding_balance"] for l in par30_loans) / gross_portfolio * 100, 2) if gross_portfolio else 0
    
    # Revenue
    interest_income = round(gross_portfolio * 0.015, 2)  # approx monthly interest
    fee_income = round(len(month_payments) * 2.50, 2)  # avg fee per payment
    losses = round(sum(l["outstanding_balance"] for l in npl_loans) * 0.30, 2)  # provision
    net_revenue = round(interest_income + fee_income - losses, 2)
    
    # Payment metrics
    payment_volume = round(sum(p["amount"] for p in month_payments), 2)
    all_month_pmts = [p for p in payments if month_str in p["payment_date"][:7]]
    payment_success_rate = round(len(month_payments) / len(all_month_pmts) * 100, 1) if all_month_pmts else 100
    
    # Savings
    active_savings = [s for s in savings if datetime.strptime(s["open_date"], "%Y-%m-%d") <= month_end and s["status"] == "active"]
    savings_aum = round(sum(s["current_balance"] for s in active_savings), 2)
    
    # Other metrics
    avg_ticket = round(total_disbursements / len(month_loans), 2) if month_loans else 0
    avg_credit_score = round(sum(a["credit_score"] for a in month_apps) / len(month_apps), 1) if month_apps else 0
    new_customers = len([c for c in customers if month_str in c["signup_date"][:7]])
    marketing_spend = round(new_customers * random.uniform(35, 65), 2)
    cac = round(marketing_spend / new_customers, 2) if new_customers else 0
    cost_per_txn = round(marketing_spend / len(month_txns), 2) if month_txns else 0
    
    # Default rate
    defaulted_loans = [l for l in loans if l["status"] == "defaulted" and month_str in l["disbursement_date"][:7]]
    default_rate = round(len(defaulted_loans) / len(month_loans) * 100, 2) if month_loans else 0
    
    monthly_kpis.append({
        "month": month_str,
        "active_customers_product": active_product,
        "active_customers_finance": active_finance,
        "active_customers_credit": active_credit,
        "approval_rate": approval_rate,
        "total_disbursements": total_disbursements,
        "net_revenue": net_revenue,
        "interest_income": interest_income,
        "fee_income": fee_income,
        "losses": losses,
        "payment_volume": payment_volume,
        "payment_success_rate": payment_success_rate,
        "savings_aum": savings_aum,
        "npl_ratio": npl_ratio,
        "par30": par30,
        "gross_loan_portfolio": gross_portfolio,
        "avg_ticket_size": avg_ticket,
        "avg_credit_score": avg_credit_score,
        "new_customers": new_customers,
        "cac": cac,
        "cost_per_txn": cost_per_txn,
        "default_rate": default_rate,
        "marketing_spend": marketing_spend,
        "total_customers": len([c for c in customers if c["signup_date"][:7] <= month_str])
    })

# ============================================================
# 8. KPI DICTIONARY (18 metrics)
# ============================================================
print("Generating KPI dictionary...")
kpi_dictionary = [
    {
        "metric_id": "KPI-001",
        "metric_name": "Active Customers (Product)",
        "domain_owner": "Product",
        "business_definition": "Distinct customers with at least 1 successful transaction (any type) in the reporting month.",
        "formula": "COUNT DISTINCT(customer_id) WHERE txn_status = 'success' AND txn_date within reporting month",
        "data_source": "transactions (warehouse.mart.fact_transactions)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-002",
        "metric_name": "Active Customers (Finance)",
        "domain_owner": "Finance",
        "business_definition": "Distinct customers with revenue-generating activity (interest payment, fee, or loan repayment) in the reporting month.",
        "formula": "COUNT DISTINCT(customer_id) WHERE txn_status = 'success' AND category IN ('Loan Repayment', 'Bill Pay') AND txn_date within reporting month",
        "data_source": "transactions (warehouse.mart.fact_transactions)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Exploratory"
    },
    {
        "metric_id": "KPI-003",
        "metric_name": "Active Customers (Credit)",
        "domain_owner": "Credit & Lending",
        "business_definition": "Distinct customers with an active loan (not closed) OR a credit application submitted in the reporting month.",
        "formula": "COUNT DISTINCT(customer_id) WHERE loan_status IN ('active','delinquent') OR app_date within reporting month",
        "data_source": "loans, credit_applications (warehouse.mart)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Exploratory"
    },
    {
        "metric_id": "KPI-004",
        "metric_name": "Credit Approval Rate",
        "domain_owner": "Credit & Lending",
        "business_definition": "Percentage of credit applications approved out of all applications decided in the period.",
        "formula": "COUNT(app_id WHERE status='approved') / COUNT(app_id WHERE status IN ('approved','rejected')) * 100",
        "data_source": "credit_applications (warehouse.mart.fact_credit_applications)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-005",
        "metric_name": "Gross Loan Portfolio",
        "domain_owner": "Credit & Lending",
        "business_definition": "Total outstanding principal balance across all active, delinquent, and defaulted loans.",
        "formula": "SUM(outstanding_balance) WHERE loan_status IN ('active','delinquent','defaulted')",
        "data_source": "loans (warehouse.mart.fact_loans)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-006",
        "metric_name": "Net Revenue",
        "domain_owner": "Finance",
        "business_definition": "Total revenue from interest income and fees, net of expected credit losses (ECL provisions).",
        "formula": "SUM(interest_income) + SUM(fee_income) - SUM(expected_credit_losses)",
        "data_source": "financial_summary (warehouse.mart.fact_revenue)",
        "refresh_cadence": "Monthly (1st business day)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-007",
        "metric_name": "Payment Transaction Volume",
        "domain_owner": "Product (Payments)",
        "business_definition": "Total value of successful payment transactions (P2P, Bill Pay, Merchant) in the period.",
        "formula": "SUM(amount) WHERE payment_status = 'success' AND payment_date within period",
        "data_source": "payments (warehouse.mart.fact_payments)",
        "refresh_cadence": "Hourly",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-008",
        "metric_name": "Savings AUM",
        "domain_owner": "Product (Savings)",
        "business_definition": "Total balance across all active savings accounts (Assets Under Management).",
        "formula": "SUM(current_balance) WHERE savings_status = 'active'",
        "data_source": "savings_accounts (warehouse.mart.fact_savings)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-009",
        "metric_name": "Non-Performing Loan Ratio",
        "domain_owner": "Credit & Lending",
        "business_definition": "Outstanding balance on loans more than 90 days past due, as a percentage of gross loan portfolio.",
        "formula": "SUM(outstanding_balance WHERE days_past_due > 90) / SUM(outstanding_balance WHERE status IN ('active','delinquent','defaulted')) * 100",
        "data_source": "loans (warehouse.mart.fact_loans)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-010",
        "metric_name": "Customer Acquisition Cost",
        "domain_owner": "Finance",
        "business_definition": "Total marketing spend divided by number of new customers acquired in the period.",
        "formula": "SUM(marketing_spend) / COUNT(customer_id WHERE signup_date within period)",
        "data_source": "marketing_spend, customers (warehouse.mart)",
        "refresh_cadence": "Monthly (1st business day)",
        "status": "Exploratory"
    },
    {
        "metric_id": "KPI-011",
        "metric_name": "Average Loan Ticket Size",
        "domain_owner": "Credit & Lending",
        "business_definition": "Average principal amount disbursed per loan in the period.",
        "formula": "SUM(principal) / COUNT(loan_id WHERE disbursement_date within period)",
        "data_source": "loans (warehouse.mart.fact_loans)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-012",
        "metric_name": "Payment Success Rate",
        "domain_owner": "Product (Payments)",
        "business_definition": "Percentage of payment attempts that completed successfully.",
        "formula": "COUNT(payment_id WHERE status='success') / COUNT(payment_id) * 100",
        "data_source": "payments (warehouse.mart.fact_payments)",
        "refresh_cadence": "Hourly",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-013",
        "metric_name": "Portfolio at Risk (PAR30)",
        "domain_owner": "Credit & Lending",
        "business_definition": "Outstanding balance on loans more than 30 days past due, as a percentage of gross loan portfolio.",
        "formula": "SUM(outstanding_balance WHERE days_past_due > 30) / SUM(outstanding_balance WHERE status IN ('active','delinquent','defaulted')) * 100",
        "data_source": "loans (warehouse.mart.fact_loans)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-014",
        "metric_name": "Average Credit Score",
        "domain_owner": "Credit & Lending",
        "business_definition": "Average credit score of all credit applications submitted in the period.",
        "formula": "AVG(credit_score) WHERE app_date within period",
        "data_source": "credit_applications (warehouse.mart.fact_credit_applications)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Exploratory"
    },
    {
        "metric_id": "KPI-015",
        "metric_name": "Savings Account Growth Rate",
        "domain_owner": "Product (Savings)",
        "business_definition": "Month-over-month percentage change in Savings AUM.",
        "formula": "(Savings AUM current month - Savings AUM previous month) / Savings AUM previous month * 100",
        "data_source": "savings_accounts (warehouse.mart.fact_savings)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Exploratory"
    },
    {
        "metric_id": "KPI-016",
        "metric_name": "Loan Default Rate",
        "domain_owner": "Credit & Lending",
        "business_definition": "Percentage of loans disbursed in the period that have since defaulted.",
        "formula": "COUNT(loan_id WHERE status='defaulted' AND disbursement_date within period) / COUNT(loan_id WHERE disbursement_date within period) * 100",
        "data_source": "loans (warehouse.mart.fact_loans)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    },
    {
        "metric_id": "KPI-017",
        "metric_name": "Cost per Transaction",
        "domain_owner": "Finance",
        "business_definition": "Total operating cost (marketing + infrastructure) divided by number of successful transactions in the period.",
        "formula": "SUM(operating_cost) / COUNT(txn_id WHERE status='success')",
        "data_source": "transactions, financial_summary (warehouse.mart)",
        "refresh_cadence": "Monthly (1st business day)",
        "status": "Exploratory"
    },
    {
        "metric_id": "KPI-018",
        "metric_name": "Total Disbursement Volume",
        "domain_owner": "Credit & Lending",
        "business_definition": "Total principal amount disbursed across all loans in the period.",
        "formula": "SUM(principal) WHERE disbursement_date within period",
        "data_source": "loans (warehouse.mart.fact_loans)",
        "refresh_cadence": "Daily (06:00 UTC)",
        "status": "Certified"
    }
]

# ============================================================
# WRITE CSV FILES
# ============================================================
def write_csv(filename, data):
    path = os.path.join(OUTPUT_DIR, filename)
    if not data:
        return
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"  → {filename}: {len(data)} rows")

print("\nWriting CSV files...")
write_csv("customers.csv", customers)
write_csv("credit_applications.csv", credit_apps)
write_csv("loans.csv", loans)
write_csv("payments.csv", payments)
write_csv("savings_accounts.csv", savings)
write_csv("transactions.csv", transactions)
write_csv("monthly_kpis.csv", monthly_kpis)
write_csv("kpi_dictionary.csv", kpi_dictionary)

# ============================================================
# WRITE JSON FOR DASHBOARD (consolidated)
# ============================================================
print("\nWriting dashboard JSON...")

# Compute additional aggregates for the dashboard
latest_month = monthly_kpis[-1]
prev_month = monthly_kpis[-2] if len(monthly_kpis) > 1 else monthly_kpis[-1]

# Credit funnel data
total_apps = len(credit_apps)
pending_apps = len([a for a in credit_apps if a["status"] == "pending"])
approved_apps_count = len([a for a in credit_apps if a["status"] == "approved"])
rejected_apps = len([a for a in credit_apps if a["status"] == "rejected"])
withdrawn_apps = len([a for a in credit_apps if a["status"] == "withdrawn"])
disbursed_loans = len(loans)

# DPD distribution
dpd_buckets = {"Current (0 DPD)": 0, "1-30 DPD": 0, "31-60 DPD": 0, "61-90 DPD": 0, "90+ DPD": 0}
dpd_amounts = {"Current (0 DPD)": 0, "1-30 DPD": 0, "31-60 DPD": 0, "61-90 DPD": 0, "90+ DPD": 0}
for l in loans:
    if l["status"] == "closed":
        continue
    d = l["days_past_due"]
    bal = l["outstanding_balance"]
    if d == 0:
        dpd_buckets["Current (0 DPD)"] += 1
        dpd_amounts["Current (0 DPD)"] += bal
    elif d <= 30:
        dpd_buckets["1-30 DPD"] += 1
        dpd_amounts["1-30 DPD"] += bal
    elif d <= 60:
        dpd_buckets["31-60 DPD"] += 1
        dpd_amounts["31-60 DPD"] += bal
    elif d <= 90:
        dpd_buckets["61-90 DPD"] += 1
        dpd_amounts["61-90 DPD"] += bal
    else:
        dpd_buckets["90+ DPD"] += 1
        dpd_amounts["90+ DPD"] += bal

# Portfolio by product
portfolio_by_product = {}
for l in loans:
    if l["status"] in ["active", "delinquent", "defaulted"]:
        p = l["product_type"]
        portfolio_by_product[p] = portfolio_by_product.get(p, 0) + l["outstanding_balance"]

# Approval rate by product — uses decided apps only (approved + rejected)
approval_by_product = {}
for p in CREDIT_PRODUCTS:
    p_apps = [a for a in credit_apps if a["product_type"] == p]
    p_decided = [a for a in p_apps if a["status"] in ("approved", "rejected")]
    p_approved = [a for a in p_apps if a["status"] == "approved"]
    approval_by_product[p] = round(len(p_approved) / len(p_decided) * 100, 1) if p_decided else 0

# Avg credit score: approved vs rejected
avg_score_approved = round(sum(a["credit_score"] for a in credit_apps if a["status"] == "approved") / len([a for a in credit_apps if a["status"] == "approved"]), 1)
avg_score_rejected = round(sum(a["credit_score"] for a in credit_apps if a["status"] == "rejected") / max(1, len([a for a in credit_apps if a["status"] == "rejected"])), 1)

# Payment by type
payment_by_type = {}
for p in payments:
    if p["status"] == "success":
        pt = p["payment_type"]
        payment_by_type[pt] = payment_by_type.get(pt, 0) + p["amount"]

# Savings growth rate
savings_growth = round((latest_month["savings_aum"] - prev_month["savings_aum"]) / prev_month["savings_aum"] * 100, 2) if prev_month["savings_aum"] else 0

# Customer segment distribution
segment_dist = {}
for c in customers:
    s = c["segment"]
    segment_dist[s] = segment_dist.get(s, 0) + 1

# Dashboard JSON
dashboard_data = {
    "meta": {
        "company": "Mal",
        "data_period": "Sep 2024 – Aug 2025",
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "note": "All data is synthetic. No real bank data is used."
    },
    "executive_kpis": {
        "active_customers": latest_month["active_customers_product"],
        "active_customers_prev": prev_month["active_customers_product"],
        "credit_approval_rate": latest_month["approval_rate"],
        "credit_approval_rate_prev": prev_month["approval_rate"],
        "gross_loan_portfolio": latest_month["gross_loan_portfolio"],
        "gross_loan_portfolio_prev": prev_month["gross_loan_portfolio"],
        "net_revenue": latest_month["net_revenue"],
        "net_revenue_prev": prev_month["net_revenue"],
        "payment_volume": latest_month["payment_volume"],
        "payment_volume_prev": prev_month["payment_volume"],
        "savings_aum": latest_month["savings_aum"],
        "savings_aum_prev": prev_month["savings_aum"],
        "npl_ratio": latest_month["npl_ratio"],
        "npl_ratio_prev": prev_month["npl_ratio"],
        "avg_ticket_size": latest_month["avg_ticket_size"],
        "avg_ticket_size_prev": prev_month["avg_ticket_size"],
        "payment_success_rate": latest_month["payment_success_rate"],
        "payment_success_rate_prev": prev_month["payment_success_rate"],
        "new_customers": latest_month["new_customers"],
        "total_customers": latest_month["total_customers"]
    },
    "monthly_trends": monthly_kpis,
    "credit_funnel": {
        "Applied": total_apps,
        "Under Review": pending_apps,
        "Approved": approved_apps_count,
        "Disbursed": disbursed_loans
    },
    "approval_by_product": approval_by_product,
    "dpd_distribution": {
        "labels": list(dpd_buckets.keys()),
        "counts": list(dpd_buckets.values()),
        "amounts": [round(v, 2) for v in dpd_amounts.values()]
    },
    "portfolio_by_product": {k: round(v, 2) for k, v in portfolio_by_product.items()},
    "avg_credit_score": {
        "approved": avg_score_approved,
        "rejected": avg_score_rejected
    },
    "payment_by_type": {k: round(v, 2) for k, v in payment_by_type.items()},
    "segment_distribution": segment_dist,
    "metric_conflict": {
        "product": {
            "count": latest_month["active_customers_product"],
            "definition": "Customers with at least 1 successful transaction (any type) in the reporting month",
            "owner": "Product Team",
            "status": "Certified"
        },
        "finance": {
            "count": latest_month["active_customers_finance"],
            "definition": "Customers with revenue-generating activity (interest payment, fee, or loan repayment) in the reporting month",
            "owner": "Finance Team",
            "status": "Exploratory"
        },
        "credit": {
            "count": latest_month["active_customers_credit"],
            "definition": "Customers with an active loan OR a credit application submitted in the reporting month",
            "owner": "Credit & Lending Team",
            "status": "Exploratory"
        },
        "certified": "Product",
        "rationale": "The Product definition is certified because it captures the broadest engagement signal (any successful transaction) and aligns with the company-wide North Star metric. Finance and Credit definitions are valid for domain-specific analysis but are narrower and exclude engaged customers who do not generate direct revenue or hold credit products."
    },
    "savings_growth_rate": savings_growth,
    "kpi_dictionary": kpi_dictionary,
    "datasets": [
        {
            "name": "fact_transactions",
            "description": "All customer transactions across payments, transfers, and internal movements.",
            "owner": "Data Platform Team",
            "row_count": NUM_TRANSACTIONS,
            "refresh": "Hourly",
            "access": "Open to all analysts",
            "columns": "txn_id, customer_id, txn_date, amount, type, channel, category, status"
        },
        {
            "name": "fact_credit_applications",
            "description": "Credit application lifecycle from submission to decision.",
            "owner": "Credit & Lending Team",
            "row_count": NUM_CREDIT_APPS,
            "refresh": "Daily (06:00 UTC)",
            "access": "Credit team + Finance (read-only)",
            "columns": "app_id, customer_id, app_date, product_type, loan_amount, credit_score, status, interest_rate, term_months"
        },
        {
            "name": "fact_loans",
            "description": "Disbursed loans with outstanding balances and delinquency status.",
            "owner": "Credit & Lending Team",
            "row_count": NUM_LOANS,
            "refresh": "Daily (06:00 UTC)",
            "access": "Credit team + Finance (read-only)",
            "columns": "loan_id, app_id, customer_id, disbursement_date, principal, interest_rate, term_months, outstanding_balance, status, days_past_due, product_type"
        },
        {
            "name": "fact_payments",
            "description": "Payment transactions including P2P transfers, bill payments, and merchant payments.",
            "owner": "Product (Payments) Team",
            "row_count": NUM_PAYMENTS,
            "refresh": "Hourly",
            "access": "Open to all analysts",
            "columns": "payment_id, customer_id, payment_date, amount, payment_type, channel, status"
        },
        {
            "name": "fact_savings",
            "description": "Savings account balances and activity metrics.",
            "owner": "Product (Savings) Team",
            "row_count": NUM_SAVINGS,
            "refresh": "Daily (06:00 UTC)",
            "access": "Open to all analysts",
            "columns": "account_id, customer_id, open_date, current_balance, interest_rate, status, deposit_count_30d, withdrawal_count_30d"
        },
        {
            "name": "dim_customers",
            "description": "Customer dimension with signup, segment, and demographic attributes.",
            "owner": "Data Platform Team",
            "row_count": NUM_CUSTOMERS,
            "refresh": "Daily (06:00 UTC)",
            "access": "Open to all analysts",
            "columns": "customer_id, signup_date, country, segment, age_band, status"
        },
        {
            "name": "fact_monthly_kpis",
            "description": "Pre-computed monthly KPI snapshot used by executive dashboards.",
            "owner": "BI Team",
            "row_count": len(monthly_kpis),
            "refresh": "Monthly (1st business day)",
            "access": "Open to all analysts",
            "columns": "month, active_customers_product, active_customers_finance, active_customers_credit, approval_rate, total_disbursements, net_revenue, ..."
        }
    ],
    "sla": {
        "freshness": "Data is refreshed per the cadence listed for each dataset. The BI team monitors pipeline health via automated alerts.",
        "request_access": "Submit a ticket via the internal Data Access Portal (JIRA: DAP project). Approvals are processed within 2 business days.",
        "new_dataset_request": "Submit a JIRA ticket under the DATA project. Include: business question, required fields, expected refresh cadence, and downstream consumers.",
        "dashboard_request": "Submit a request via the BI Request Form. Include: audience, key questions, required filters, and desired refresh cadence.",
        "support_sla": "P1 (dashboard down): 1 hour. P2 (data incorrect): 4 hours. P3 (enhancement): 2 business days."
    }
}

json_path = os.path.join(os.path.dirname(__file__), "js", "dashboard_data.json")
with open(json_path, 'w') as f:
    json.dump(dashboard_data, f, indent=2)
print(f"\n  → js/dashboard_data.json ({len(json.dumps(dashboard_data))} bytes)")

print("\n✓ All data generated successfully!")
print(f"  Customers: {len(customers)}")
print(f"  Credit Applications: {len(credit_apps)}")
print(f"  Loans: {len(loans)}")
print(f"  Payments: {len(payments)}")
print(f"  Savings Accounts: {len(savings)}")
print(f"  Transactions: {len(transactions)}")
print(f"  Monthly KPIs: {len(monthly_kpis)}")
print(f"  KPI Dictionary: {len(kpi_dictionary)}")
