# Pickup Scorecard: Breach Dashboard (Lifestyle + OMNI)

Open the GitHub Pages link, then upload a summary CSV (or the raw order-level CSV). Everything runs in your browser; no data is uploaded.

## Monthly refresh
1. Run: `python aggregate_pickup_csv.py raw.csv summary.csv` (Python 3 only, no packages).
2. Open the dashboard and upload `summary.csv`.

Breach = RBND (reserved) + Reattempt (dispatched). Breach % = breach units / non-cancelled units.
