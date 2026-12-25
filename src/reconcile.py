"""
reconcile.py
Core reconciliation logic: matches records between source_a (blotter) and
source_b (ledger) on trade_id, then classifies each comparison outcome into
one of: clean_match, amount_variance, timing_variance, missing_record,
duplicate_entry. Applies a dollar-threshold severity flag to variances.

This is the analytical core of the project -- the part that would map to
a Risk Reporting / Middle Office reconciliation workflow.
"""

import pandas as pd
import numpy as np

AMOUNT_TOLERANCE = 0.01      # treat <1% amount diff as noise, not a break
HIGH_PRIORITY_THRESHOLD = 50000  # flag variances above this $ amount as high priority

def load_data():
    source_a = pd.read_csv("data/source_a_blotter.csv", parse_dates=["trade_date"])
    source_b = pd.read_csv("data/source_b_ledger.csv", parse_dates=["trade_date"])
    return source_a, source_b

def reconcile(source_a, source_b):
    # Detect duplicates in source_b first (same trade_id appearing >1x)
    dup_counts = source_b["trade_id"].value_counts()
    duplicate_ids = set(dup_counts[dup_counts > 1].index)

    # Collapse duplicates to a single row for matching purposes, but keep the flag
    source_b_dedup = source_b.drop_duplicates(subset="trade_id", keep="first")

    a_ids = set(source_a["trade_id"])
    b_ids = set(source_b_dedup["trade_id"])

    missing_ids = a_ids - b_ids          # present in blotter, absent from ledger
    common_ids = a_ids & b_ids

    a_idx = source_a.set_index("trade_id")
    b_idx = source_b_dedup.set_index("trade_id")

    results = []

    for tid in common_ids:
        row_a = a_idx.loc[tid]
        row_b = b_idx.loc[tid]

        amount_a, amount_b = row_a["amount"], row_b["amount"]
        date_a, date_b = row_a["trade_date"], row_b["trade_date"]

        amount_diff = abs(amount_a - amount_b)
        pct_diff = amount_diff / amount_a if amount_a else 0
        date_diff_days = abs((date_a - date_b).days)

        is_duplicate = tid in duplicate_ids
        is_amount_break = pct_diff > AMOUNT_TOLERANCE
        is_timing_break = date_diff_days > 0

        if is_duplicate:
            category = "duplicate_entry"
        elif is_amount_break:
            category = "amount_variance"
        elif is_timing_break:
            category = "timing_variance"
        else:
            category = "clean_match"

        results.append({
            "trade_id": tid,
            "desk": row_a["desk"],
            "counterparty": row_a["counterparty"],
            "amount_a": amount_a,
            "amount_b": amount_b,
            "amount_diff": round(amount_diff, 2),
            "date_diff_days": date_diff_days,
            "category": category,
            "is_duplicate_flag": is_duplicate,
            "high_priority": amount_diff > HIGH_PRIORITY_THRESHOLD,
        })

    for tid in missing_ids:
        row_a = a_idx.loc[tid]
        results.append({
            "trade_id": tid,
            "desk": row_a["desk"],
            "counterparty": row_a["counterparty"],
            "amount_a": row_a["amount"],
            "amount_b": np.nan,
            "amount_diff": row_a["amount"],  # full amount is "at risk" if missing
            "date_diff_days": np.nan,
            "category": "missing_record",
            "is_duplicate_flag": False,
            "high_priority": row_a["amount"] > HIGH_PRIORITY_THRESHOLD,
        })

    return pd.DataFrame(results)

def summarize(recon_df):
    total = len(recon_df)
    clean = (recon_df["category"] == "clean_match").sum()
    exceptions = recon_df[recon_df["category"] != "clean_match"]
    n_exceptions = len(exceptions)

    category_breakdown = exceptions["category"].value_counts().to_dict()

    total_exception_value = exceptions["amount_diff"].sum()
    high_priority = exceptions[exceptions["high_priority"]]
    hp_value = high_priority["amount_diff"].sum()
    hp_value_pct = (hp_value / total_exception_value * 100) if total_exception_value else 0

    summary = {
        "total_records_compared": total,
        "clean_matches": int(clean),
        "clean_match_rate_pct": round(clean / total * 100, 2),
        "total_exceptions": n_exceptions,
        "exception_rate_pct": round(n_exceptions / total * 100, 2),
        "category_breakdown": category_breakdown,
        "total_exception_value": round(total_exception_value, 2),
        "high_priority_count": len(high_priority),
        "high_priority_value": round(hp_value, 2),
        "high_priority_value_pct_of_total": round(hp_value_pct, 2),
    }
    return summary

def main():
    source_a, source_b = load_data()
    recon_df = reconcile(source_a, source_b)
    recon_df.to_csv("outputs/reconciliation_results.csv", index=False)

    summary = summarize(recon_df)

    print("=== RECONCILIATION SUMMARY ===")
    for k, v in summary.items():
        print(f"{k}: {v}")

    # Save summary as CSV too, for easy Tableau/reporting import
    summary_rows = []
    for k, v in summary.items():
        if isinstance(v, dict):
            for cat, cnt in v.items():
                summary_rows.append({"metric": f"category_{cat}", "value": cnt})
        else:
            summary_rows.append({"metric": k, "value": v})
    pd.DataFrame(summary_rows).to_csv("outputs/summary_metrics.csv", index=False)

if __name__ == "__main__":
    main()
