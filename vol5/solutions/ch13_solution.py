"""Chapter 13 exercise: Fill the worksheet.

`licence.worksheet` takes a dict of YOUR numbers; a missing number stays missing and the
worksheet refuses to total. Put your own inputs in INPUTS below, each with a date and a
source in a comment, then run this file.

Predict first: which line will be the largest? Multiply review hours per refresh by
refreshes per year before you look.

The self-test uses ILLUSTRATIVE numbers (invented, not measured, not prices) only to check
the arithmetic of the worksheet. They are not a cost estimate for anything.
"""
import _path  # noqa: F401

import licence

# YOUR inputs. Leave None until you have a dated source for each one.
INPUTS = {
    "train_hours_per_run": None,        # e.g. from your own run record, date, command
    "runs_per_refresh": None,
    "refreshes_per_year": None,         # your refresh plan
    "review_hours_per_refresh": None,   # hours you will really spend reviewing labels
    "reviewer_cost_per_hour": None,     # your own rate, date, source
    "machine_cost_per_hour": None,      # your own machine or rental, date, source
    "storage_gb": None,
    "storage_cost_per_gb_month": None,
}

total, missing = licence.worksheet(INPUTS)
if total is None:
    print("your worksheet is incomplete; missing:", ", ".join(missing))
else:
    for k, v in total.items():
        print(f"  {k}: {v:,.2f}")
    print("largest line:", max((k for k in total if k != "total_per_year"), key=total.get))

# Arithmetic self-test with ILLUSTRATIVE numbers.
demo = {"train_hours_per_run": 2, "runs_per_refresh": 3, "refreshes_per_year": 4,
        "review_hours_per_refresh": 10, "reviewer_cost_per_hour": 5,
        "machine_cost_per_hour": 1, "storage_gb": 50, "storage_cost_per_gb_month": 0.1}
t, miss = licence.worksheet(demo)
print("self-test (illustrative numbers, not a cost estimate):", t)
assert miss == []
assert t["training"] == 2 * 3 * 4 * 1 and t["review"] == 10 * 4 * 5 and t["storage"] == 50 * 0.1 * 12
assert t["total_per_year"] == t["training"] + t["review"] + t["storage"]
assert licence.worksheet(dict(demo, storage_gb=None)) == (None, ["storage_gb"])   # a gap stays a gap
print("Compare each line with your own inputs; the largest one is where to look first.")
print("ch13 solution: OK")
