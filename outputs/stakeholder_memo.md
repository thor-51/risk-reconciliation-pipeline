# Reconciliation Exception Summary — Stakeholder Memo

**To:** Risk Reporting Stakeholders
**From:** Reconciliation Analysis
**Re:** Trade Blotter vs. Ledger Reconciliation — Exception Findings

## Summary

Reconciled 5,000 trade records between the trading blotter (Source A) and the
general ledger (Source B) covering five desks (Rates, FX, Credit, Equities,
Commodities). **4,802 records (96.04%) matched cleanly.** 198 exceptions
(3.96%) were identified and categorized into four break types.

## Exception Breakdown

| Category | Count | % of Exceptions |
|---|---|---|
| Amount variance | 80 | 40.4% |
| Timing variance | 58 | 29.3% |
| Missing record | 40 | 20.2% |
| Duplicate entry | 20 | 10.1% |

## Key Finding: Value Concentration

While exceptions are spread across 198 trades, **75.1% of total exception
dollar value ($2.30M of $3.06M) is concentrated in just 21 high-priority
accounts** (variances exceeding the $50,000 threshold). This means
remediation effort should be prioritized toward this small subset rather
than spread evenly — fixing the top 21 accounts resolves three-quarters of
the financial exposure represented by these breaks.

Equities and FX desks show the highest total exception value, suggesting
these desks warrant closer review of trade capture and settlement timing
processes.

## Root Cause Observations

- **Amount variances (40% of exceptions):** Largest category by count and
  value. Likely drivers include late trade amendments not propagated to the
  ledger, or FX rate differences applied at different times between systems.
- **Timing variances (29%):** Trade dates differing by 1–5 days between
  systems, consistent with settlement-date vs. trade-date capture
  mismatches.
- **Missing records (20%):** Present in the blotter but absent from the
  ledger — most likely a booking or feed failure requiring investigation
  with the trade capture team.
- **Duplicate entries (10%):** Same trade appearing more than once in the
  ledger, indicating a potential feed replay or manual re-entry issue.

## Recommended Next Steps

1. Prioritize investigation of the 21 high-priority accounts given their
   disproportionate share of exception value.
2. Route amount-variance exceptions to trade support for amendment
   verification.
3. Review feed/booking logs for the 40 missing records to confirm whether
   they represent timing lag (will self-resolve) or true booking failures.
4. Investigate duplicate-entry cases with the ledger feed team to rule out
   a systemic replay issue.
5. Re-run reconciliation after remediation to confirm exception count
   trends toward zero for addressed categories.
