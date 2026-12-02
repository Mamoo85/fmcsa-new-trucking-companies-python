"""Get trucking companies that registered with FMCSA in the last few days, as a CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python new_carriers.py --states TX --days 7
    python new_carriers.py --states TX OK LA --days 3 --interstate --for-hire --max 300
    python new_carriers.py --new-only            # for a daily schedule: never the same carrier twice

Each row is one new USDOT registration from the FMCSA motor carrier census, with
contact fields as filed, fleet size, operation type and operating-authority status.
"""
import argparse
import csv
import os
import sys
from collections import Counter

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/fmcsa-new-carrier-leads"
CSV_FIELDS = [
    "legal_name", "dba_name", "usdot", "mc_number", "registered_date_iso",
    "city", "state", "zip", "phone", "email", "power_units", "total_drivers",
    "carrier_operation_label", "authority_status", "cargo_types", "safer_url",
]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--states", nargs="*", default=[], help="two-letter codes; empty = all states")
    p.add_argument("--days", type=int, default=7, help="registered in the last N days")
    p.add_argument("--max", type=int, default=100, help="hard cap on carriers returned (and paid for)")
    p.add_argument("--interstate", action="store_true", help="only interstate carriers")
    p.add_argument("--for-hire", action="store_true", help="drop private fleets that only haul their own goods")
    p.add_argument("--require-phone", action="store_true", help="only carriers with a phone number on file")
    p.add_argument("--any-email", action="store_true", help="include carriers without an email on file")
    p.add_argument("--new-only", action="store_true", help="skip carriers an earlier run already returned")
    p.add_argument("--csv", default="new_carriers.csv")
    a = p.parse_args()

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")

    run_input = {
        "mode": "newCarriers",
        "states": [s.upper() for s in a.states],
        "daysBack": a.days,
        "maxResults": a.max,
        "requireEmail": not a.any_email,
        "requirePhone": a.require_phone,
        "forHireOnly": a.for_hire,
        "onlyNewSinceLastRun": a.new_only,
    }
    if a.interstate:
        run_input["carrierOperation"] = "interstate"

    rows = run_actor(token, run_input)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            r = {k: (" | ".join(map(str, v)) if isinstance(v, list) else v) for k, v in r.items()}
            w.writerow(r)

    print(f"{len(rows)} new carriers -> {a.csv}")
    by_state = Counter(r.get("state") for r in rows)
    print("By state: " + ", ".join(f"{s} {n}" for s, n in by_state.most_common(10)))
    fleet = Counter(
        "1 truck" if (r.get("power_units") or 0) <= 1 else
        "2-5 trucks" if r["power_units"] <= 5 else "6+ trucks"
        for r in rows
    )
    print("Fleet size: " + ", ".join(f"{k} {v}" for k, v in fleet.most_common()))


if __name__ == "__main__":
    main()
