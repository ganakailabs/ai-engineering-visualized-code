"""Licence and cost worksheet checks (Chapter 13). Not legal advice.

The Llama 3.2 checks are a conservative practical gate, re-read on 22 November
2026 (IST). The triggers in section 1(b) are not identical: 1(b)(i) first
sentence (Agreement copy + "Built with Llama") applies when you distribute the
Llama Materials, a derivative, or a product that contains them; 1(b)(i) last
sentence (name starts with "Llama") applies when you use the materials or their
outputs to train a distributed model; 1(b)(iii) (Notice) applies to copies of
the Llama Materials you distribute. This helper still checks all four when
distributed=True. Re-read the licence before you publish anything. Not legal
advice."""
import os

# The first two lines of the Agreement as published in meta-llama/llama-models at
# models/llama3_2/LICENSE (checked 5 December 2026 IST). The check looks for both;
# it does not compare the whole text, so a real release still copies the full file.
AGREEMENT_LINES = ("LLAMA 3.2 COMMUNITY LICENSE AGREEMENT",
                   "Llama 3.2 Version Release Date: September 25, 2024")

NOTICE = ("Llama 3.2 is licensed under the Llama 3.2 Community License, "
          "Copyright \u00a9 Meta Platforms, Inc. All Rights Reserved.")


def check_release_folder(folder, model_name, distributed):
    why = []
    if not distributed:
        return ["not distributed: checks still worth doing before anyone shares it"]
    lic = os.path.join(folder, "LICENSE")
    if not os.path.exists(lic):
        why.append("missing LICENSE (copy of the Llama 3.2 Community License)")
    elif not all(x in open(lic, encoding="utf-8").read() for x in AGREEMENT_LINES):
        why.append("LICENSE lacks the Agreement title and release-date lines")
    p = os.path.join(folder, "Notice")
    if not os.path.exists(p):
        why.append("missing Notice file")
    elif NOTICE not in open(p, encoding="utf-8").read():
        why.append("Notice file lacks the required line")
    readme = os.path.join(folder, "README.md")
    if not os.path.exists(readme) or "Built with Llama" not in open(readme, encoding="utf-8").read():
        why.append("README does not display 'Built with Llama'")
    if not model_name.startswith("Llama"):
        why.append(f"model name {model_name!r} must start with 'Llama'")
    return why


def worksheet(inputs):
    """inputs: dict of the reader's own numbers. Missing ones stay missing."""
    need = ("train_hours_per_run", "runs_per_refresh", "refreshes_per_year",
            "review_hours_per_refresh", "reviewer_cost_per_hour",
            "machine_cost_per_hour", "storage_gb", "storage_cost_per_gb_month")
    missing = [k for k in need if inputs.get(k) is None]
    if missing:
        return None, missing
    i = inputs
    train = i["train_hours_per_run"] * i["runs_per_refresh"] * i["refreshes_per_year"] * i["machine_cost_per_hour"]
    review = i["review_hours_per_refresh"] * i["refreshes_per_year"] * i["reviewer_cost_per_hour"]
    store = i["storage_gb"] * i["storage_cost_per_gb_month"] * 12
    return {"training": train, "review": review, "storage": store,
            "total_per_year": train + review + store}, []
