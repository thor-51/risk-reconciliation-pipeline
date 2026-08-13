# Risk Reconciliation & Exception Reporting Pipeline

An automated reconciliation pipeline that matches transaction records across
two data sources (a trade blotter and a general ledger), detects and
categorizes breaks, applies threshold-based severity flagging, and produces
a stakeholder-ready summary.

This project simulates a core Risk Reporting / Middle Office function:
ensuring two systems of record agree, and surfacing exceptions for
investigation and remediation.

## Pipeline Overview

1. **`src/generate_data.py`** — Generates two synthetic datasets (5,000
   trades) simulating a blotter vs. ledger scenario, with controlled,
   known discrepancies planted across 4 categories (amount variance,
   timing variance, missing record, duplicate entry).
2. **`src/reconcile.py`** — Matches records on trade ID, classifies each
   comparison outcome, and applies a $50,000 high-priority threshold flag.
   Outputs a full exception report and summary metrics.
3. **`src/build_dashboard.py`** — Generates a 4-panel visual dashboard
   (exceptions by category, value by desk, value concentration, top
   counterparties) and a clean CSV ready for import into Tableau.
4. **`outputs/stakeholder_memo.md`** — Narrative summary of findings and
   recommended remediation steps, written for a risk stakeholder audience.

## Results

- **5,000** records compared across two sources
- **96.04%** clean match rate
- **198** exceptions identified across 4 categories
- **75.1%** of total exception value ($2.30M of $3.06M) concentrated in
  **21** high-priority accounts — informing prioritized remediation

## How to Run

```bash
pip install pandas numpy matplotlib
python src/generate_data.py      # generates data/source_a_blotter.csv, source_b_ledger.csv
python src/reconcile.py          # produces outputs/reconciliation_results.csv, summary_metrics.csv
python src/build_dashboard.py    # produces outputs/dashboard_preview.png, tableau_import_ready.csv
```

## Tech Stack

Python (pandas, numpy, matplotlib), CSV-based data interchange,
Tableau-ready export for BI dashboarding.

## Files

```
├── src/
│   ├── generate_data.py
│   ├── reconcile.py
│   └── build_dashboard.py
├── data/
│   ├── source_a_blotter.csv
│   ├── source_b_ledger.csv
│   └── ground_truth.csv
├── outputs/
│   ├── reconciliation_results.csv
│   ├── summary_metrics.csv
│   ├── tableau_import_ready.csv
│   ├── dashboard_preview.png
│   └── stakeholder_memo.md
└── README.md
```
