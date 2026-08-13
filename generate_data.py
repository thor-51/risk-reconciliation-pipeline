"""
generate_data.py
Generates two synthetic 'source' datasets simulating a trade blotter vs. GL ledger
reconciliation scenario, with planted discrepancies of known type and count.

This mirrors a real reconciliation problem: two systems that are supposed to
agree on the same set of transactions but drift due to timing, data entry,
or system errors.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_RECORDS = 5000
DISCREPANCY_RATE = 0.04  # ~4% of records will have a planted issue

DESKS = ["Rates", "FX", "Credit", "Equities", "Commodities"]
COUNTERPARTIES = [f"CPTY_{i:03d}" for i in range(1, 61)]

def generate_base_records(n):
    base_date = datetime(2026, 1, 1)
    records = []
    for i in range(n):
        trade_id = f"TRD{i:06d}"
        trade_date = base_date + timedelta(days=int(np.random.randint(0, 180)))
        amount = round(np.random.lognormal(mean=10.5, sigma=1.2), 2)  # skewed, realistic trade sizes
        desk = np.random.choice(DESKS)
        cpty = np.random.choice(COUNTERPARTIES)
        records.append({
            "trade_id": trade_id,
            "trade_date": trade_date,
            "desk": desk,
            "counterparty": cpty,
            "amount": amount,
        })
    return pd.DataFrame(records)

def plant_discrepancies(base_df):
    """
    Splits base_df into source_a (blotter) and source_b (ledger), then plants
    controlled discrepancies into source_b so the two sources disagree in
    known, categorized ways. Returns both sources plus a ground-truth label
    for validation.
    """
    source_a = base_df.copy()
    source_b = base_df.copy()

    n = len(base_df)
    n_discrepant = int(n * DISCREPANCY_RATE)

    # Split the discrepancy budget across 4 categories (roughly 40/30/20/10)
    n_amount = int(n_discrepant * 0.40)
    n_timing = int(n_discrepant * 0.30)
    n_missing = int(n_discrepant * 0.20)
    n_duplicate = n_discrepant - n_amount - n_timing - n_missing

    all_idx = np.random.permutation(n)
    idx_amount = all_idx[:n_amount]
    idx_timing = all_idx[n_amount:n_amount + n_timing]
    idx_missing = all_idx[n_amount + n_timing:n_amount + n_timing + n_missing]
    idx_duplicate = all_idx[n_amount + n_timing + n_missing:n_amount + n_timing + n_missing + n_duplicate]

    ground_truth = {}  # trade_id -> planted category

    # 1. Amount variance: perturb the amount in source_b by a random % (some large, some small)
    for i in idx_amount:
        tid = source_b.loc[i, "trade_id"]
        pct_shift = np.random.choice([0.02, 0.05, 0.10, 0.25, 0.5], p=[0.35, 0.25, 0.2, 0.15, 0.05])
        direction = np.random.choice([-1, 1])
        source_b.loc[i, "amount"] = round(source_b.loc[i, "amount"] * (1 + direction * pct_shift), 2)
        ground_truth[tid] = "amount_variance"

    # 2. Timing variance: shift trade_date in source_b by 1-5 days
    for i in idx_timing:
        tid = source_b.loc[i, "trade_id"]
        shift_days = int(np.random.randint(1, 6))
        source_b.loc[i, "trade_date"] = source_b.loc[i, "trade_date"] + timedelta(days=shift_days)
        ground_truth[tid] = "timing_variance"

    # 3. Missing record: drop from source_b entirely (one-sided break)
    missing_ids = source_b.loc[idx_missing, "trade_id"].tolist()
    source_b = source_b.drop(index=idx_missing).reset_index(drop=True)
    for tid in missing_ids:
        ground_truth[tid] = "missing_record"

    # 4. Duplicate: duplicate the row in source_b with a suffixed trade_id issue
    dup_rows = source_b[source_b["trade_id"].isin(base_df.loc[idx_duplicate, "trade_id"])] \
        if len(idx_duplicate) else pd.DataFrame(columns=source_b.columns)
    # safer: pick from remaining source_b rows directly
    dup_candidates = source_b.sample(n=min(n_duplicate, len(source_b)), random_state=7)
    source_b = pd.concat([source_b, dup_candidates], ignore_index=True)
    for tid in dup_candidates["trade_id"].tolist():
        ground_truth[tid] = "duplicate_entry"

    return source_a, source_b, ground_truth, {
        "amount_variance": n_amount,
        "timing_variance": n_timing,
        "missing_record": n_missing,
        "duplicate_entry": n_duplicate,
    }

def main():
    base_df = generate_base_records(N_RECORDS)
    source_a, source_b, ground_truth, planted_counts = plant_discrepancies(base_df)

    source_a.to_csv("data/source_a_blotter.csv", index=False)
    source_b.to_csv("data/source_b_ledger.csv", index=False)

    gt_df = pd.DataFrame(list(ground_truth.items()), columns=["trade_id", "planted_category"])
    gt_df.to_csv("data/ground_truth.csv", index=False)

    print(f"Generated {len(source_a)} records in source_a (blotter)")
    print(f"Generated {len(source_b)} records in source_b (ledger)")
    print(f"Planted discrepancies: {planted_counts}")
    print(f"Total planted: {sum(planted_counts.values())}")

if __name__ == "__main__":
    main()
