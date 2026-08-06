# Mal — Enterprise BI Foundation Prototype

A working prototype of an enterprise BI foundation for **Mal**, a fintech launching credit, payments, and savings products simultaneously. The prototype addresses the core challenge: three domain teams (Finance, Product, Credit) each report different numbers for the same metrics because there is no KPI dictionary, no BI platform, and no certified definitions.

## Live Dashboard

The BI dashboard is deployed and publicly accessible (no login required):

**Live Dashboard URL:** https://www.perplexity.ai/computer/a/mal-enterprise-bi-dashboard-NmLf_nx9T42R.xAKbBbuPA

**GitHub Repository:** https://github.com/navrav81-debug/mal-bi-dashboard

## Stack Choice

| Component | Technology | Why |
|-----------|------------|-----|
| Frontend | HTML5, CSS3, vanilla JavaScript | Zero build step, instant deployment, easy to maintain |
| Charts | Chart.js 4.4 | Lightweight, responsive, professional defaults |
| Fonts | Inter (body), JetBrains Mono (code/formulas) | Clean, data-dense readability |
| Data | Python-generated synthetic CSVs + JSON | Reproducible, realistic distributions |
| Hosting | Static site (S3-backed) | Public URL, no login, no server cost |

### Why Not Native Looker Studio?

Looker Studio report creation requires a logged-in Google account and has no practical programmatic report-creation API. To satisfy the hard constraint of a **public, no-login URL**, this prototype uses a BI-equivalent static web dashboard. The included CSV data files are structured for direct import into Looker Studio (Google Sheets connector) if native Looker Studio reports are needed later.

## Data Model

All data is **100% synthetic**. No real bank data is used. The data covers 12 months (Sep 2024 – Aug 2025).

### Fact Tables

| Table | Rows | Description |
|-------|------|-------------|
| `fact_transactions` | 25,000 | All customer transactions (transfers, payments, deposits, repayments) |
| `fact_credit_applications` | 3,200 | Credit application lifecycle: submitted → pending → approved/rejected |
| `fact_loans` | 1,394 | Disbursed loans with outstanding balances, DPD, and status |
| `fact_payments` | 18,000 | Payment transactions (P2P, bill pay, merchant) |
| `fact_savings` | 2,600 | Savings account balances and activity |
| `fact_monthly_kpis` | 12 | Pre-computed monthly KPI snapshot for executive dashboards |

### Dimension Tables

| Table | Rows | Description |
|-------|------|-------------|
| `dim_customers` | 5,000 | Customer dimension: signup date, country, segment, age band, status |

### Entity Relationships

```
dim_customers (1) ──── (*) fact_transactions
                  ──── (*) fact_credit_applications (1) ──── (1) fact_loans
                  ──── (*) fact_payments
                  ──── (*) fact_savings
                  ──── (*) fact_monthly_kpis (aggregate)
```

## Dashboard Views

### 1. Executive Dashboard
Eight enterprise KPIs across Credit, Finance, and Product domains:
- Active Customers (Product — Certified)
- Credit Approval Rate (Certified)
- Gross Loan Portfolio (Certified)
- Net Revenue (Certified)
- Payment Transaction Volume (Certified)
- Savings AUM (Certified)
- Non-Performing Loan Ratio (Certified)
- Payment Success Rate (Certified)

Each KPI card shows the current value, month-over-month delta, domain owner, and certification status.

### 2. Credit & Lending Domain Dashboard
- **Approval Funnel**: Applied → Under Review → Approved → Disbursed
- **Portfolio Quality**: Portfolio by product type, DPD distribution
- **Risk Indicators**: NPL ratio, PAR30, DPD buckets (Current/1-30/31-60/61-90/90+)
- Approval rate by product, credit score comparison (approved vs rejected)
- Monthly disbursement trend

### 3. Metric Conflict Resolution
Shows "Active Customers" defined three ways side by side:

| Definition | Owner | Formula | Status |
|-----------|-------|---------|--------|
| **Product** | Product Team | Customers with ≥1 successful transaction (any type) in last 30 days | **Certified** |
| Finance | Finance Team | Customers with revenue-generating activity in last 30 days | Exploratory |
| Credit | Credit & Lending | Customers with active loan OR credit application in last 30 days | Exploratory |

**Why Product's definition is certified**: It captures the broadest engagement signal (any successful transaction) and aligns with the company-wide North Star metric. Finance and Credit definitions are valid for domain-specific analysis but are narrower — they exclude engaged customers who don't generate direct revenue or hold credit products.

### 4. KPI Dictionary
18 metrics with:
- Metric ID and name
- Domain owner
- Business definition
- Formula
- Data source (warehouse table)
- Refresh cadence
- Certified vs Exploratory status

Filterable by status and domain. Searchable by name, definition, or owner.

### 5. Self-Service Data Portal
- **Available Datasets**: 7 datasets with owner, row count, refresh cadence, access level, and key columns
- **Access Request Process**: JIRA-based workflow with 2-business-day SLA
- **SLA Tiers**: P1 (1 hour), P2 (4 hours), P3 (2 business days)
- **Onboarding Guide**: 4-step process for new analysts

## How to Interpret the Metric Conflict Resolution View

The Metric Conflict Resolution view is the centerpiece of this prototype. It demonstrates how the same business question ("How many active customers do we have?") produces three different numbers depending on who's asking and why.

### The Three Numbers (Latest Month)

| Definition | Count | % of Certified |
|-----------|-------|----------------|
| Product (Certified) | ~1,645 | 100% |
| Finance | ~500 | ~30% |
| Credit | ~1,200 | ~73% |

### Key Insight

The Finance definition produces the lowest count because it only counts customers generating direct revenue (loan repayments, bill payments with fees). The Credit definition is higher because it includes all customers with active loans, even if they haven't transacted this month. The Product definition is highest because it counts any successful transaction — the truest measure of engagement.

### Resolution

The certified definition (Product) is used in all executive dashboards. Domain teams may use their own definitions for internal analysis, but when reporting to leadership, they must use the certified definition. The KPI Dictionary makes this explicit: each metric's status (Certified vs Exploratory) is visible to all analysts.

## KPI Consistency Guarantee

All KPI definitions in the dictionary are **internally consistent** with the dashboard values:

1. The Python data generator (`generate_data.py`) computes every KPI using the exact formula from the dictionary
2. The dashboard renders values from the same JSON output
3. The dictionary's formula text matches the code's computation logic
4. No metric appears on a dashboard without a corresponding dictionary entry

## File Structure

```
mal-bi-dashboard/
├── index.html              # Main dashboard (5 views, tab navigation)
├── css/
│   └── style.css           # Dark-mode fintech design system
├── js/
│   ├── data.js             # Embedded JSON data (auto-generated)
│   ├── dashboard_data.json # Raw JSON data
│   └── app.js              # Chart rendering & view logic
├── data/                   # CSV files (Looker Studio-ready)
│   ├── customers.csv
│   ├── credit_applications.csv
│   ├── loans.csv
│   ├── payments.csv
│   ├── savings_accounts.csv
│   ├── transactions.csv
│   ├── monthly_kpis.csv
│   └── kpi_dictionary.csv
├── generate_data.py        # Synthetic data generator
└── README.md               # This file
```

## Importing to Looker Studio

1. Upload each CSV from `data/` to a separate Google Sheet
2. In Looker Studio, create a new report and add each Google Sheet as a data source
3. Build charts using the same KPI definitions from the KPI Dictionary tab
4. Share the report with "Anyone with link can view" for public access

## Regenerating Data

```bash
python3 generate_data.py
```

This regenerates all CSV files and the dashboard JSON with new random data (seeded for reproducibility).

## Constraints Met

- [x] Synthetic data only — no real bank data
- [x] Publicly accessible via live URL (no login required)
- [x] All KPI definitions internally consistent
- [x] README explains stack choice, data model, and metric conflict resolution
- [x] Executive Dashboard with 8+ KPIs across Credit, Finance, and Product
- [x] Credit & Lending Domain Dashboard with approval funnel, portfolio quality, and risk indicator
- [x] Metric Conflict Resolution view with 3 definitions and certified definition
- [x] KPI Dictionary with 18 metrics (name, owner, definition, formula, source, refresh, status)
- [x] Self-Service Landing Page with datasets, access process, and SLAs
