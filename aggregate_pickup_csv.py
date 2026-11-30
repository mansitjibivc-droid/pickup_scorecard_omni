"""Shrinks the huge order-level pickup CSV into a small summary CSV for the dashboard.

Usage:  python aggregate_pickup_csv.py  input.csv  output_summary.csv
Needs only Python 3 (no extra packages). Streams the file, so memory stays small.
Upload output_summary.csv to the dashboard instead of the raw file.
"""
import csv, sys, time
from collections import defaultdict

src, dst = sys.argv[1], sys.argv[2]
csv.field_size_limit(1 << 24)


def status_class(s):
    s = (s or "").strip().lower()
    if s == "reserved":
        return "RBND"
    if s == "dispatched":
        return "Reattempt"
    if "cancel" in s:
        return "Cancelled"
    return "Other"


agg = defaultdict(float)
t0 = time.time()
with open(src, newline="", encoding="utf-8-sig") as f:
    r = csv.reader(f)
    h = [x.strip() for x in next(r)]
    ix = {k: i for i, k in enumerate(h)}
    opt = {k: ix.get(k) for k in ("omni_flag", "fulfill_item_unit_logistics_type", "mp_status", "seller_holiday_flag")}
    need = ["dispatch_expected_date", "fulfill_item_unit_status", "seller_id", "large_ph_name",
            "ekl_nonlarge_ph_name", "large_flag", "business_unit", "units", "MP_Comments"]
    miss = [k for k in need if k not in ix]
    if miss:
        sys.exit("Missing columns: " + ", ".join(miss))
    d_, st_, s_, lp_, np_, lf_, bu_, u_, mc_ = (ix[k] for k in need)
    n = 0
    for row in r:
        n += 1
        large = (row[lf_].strip().lower() == "large")
        ph = (row[lp_] if large else row[np_]).strip() or "(blank)"
        issue = "Seller" if "seller" in row[mc_].lower() else "Ekart"
        try:
            u = float(row[u_])
        except ValueError:
            u = 0.0
        cls = status_class(row[st_])
        omni = "OMNI" if opt["omni_flag"] is not None and row[opt["omni_flag"]].strip().upper() == "OMNI" else "Non-OMNI"
        lt = row[opt["fulfill_item_unit_logistics_type"]].strip().upper() if opt["fulfill_item_unit_logistics_type"] is not None else ""
        lt = "LM3P" if lt == "LM3P" else "E2E3P" if lt == "E2E3P" else "Ekart"
        mps = row[opt["mp_status"]].strip().lower() if opt["mp_status"] is not None else ""
        hol = row[opt["seller_holiday_flag"]].strip() if opt["seller_holiday_flag"] is not None else ""
        pp = 1 if (cls == "Reattempt" and mps in ("created", "out_for_pickup") and hol == "" and issue == "Ekart") else 0
        key = (row[d_].strip()[:10], row[s_].strip() or "(blank)", ph,
               "Large" if large else "Non-Large", row[bu_].strip() or "(blank)",
               cls, issue, omni, lt, pp)
        agg[key] += u
        if n % 2_000_000 == 0:
            print(f"{n:,} rows, {len(agg):,} summary rows, {time.time() - t0:.0f}s", flush=True)

with open(dst, "w", newline="", encoding="utf-8") as o:
    w = csv.writer(o)
    w.writerow(["dispatch_expected_date", "seller_id", "ph_name", "large_flag", "business_unit",
                "status_class", "issue_type", "omni_flag", "logistics_type", "pickup_pending", "units"])
    for k, v in agg.items():
        w.writerow(list(k) + [v])
print(f"Done: {n:,} rows -> {len(agg):,} summary rows in {time.time() - t0:.0f}s. Wrote {dst}")
