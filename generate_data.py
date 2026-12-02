"""
Generate synthetic enquiries moving through a lead to paid appointment funnel.

Each lead has a TRUE channel, which is how it really arrived, and a RECORDED
lead source, which is what the CRM wrote down. The two differ, because the
recorded value comes from a short picklist filled in at creation and every
campaign parameter on the inbound link is discarded at that point.

The true channel exists here only so the cost of that loss can be measured. In
a real system it is not available, which is the point.

Nothing here is real. No real organisation or person is represented.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

RANDOM_SEED = 20261202
N = 40_000
START = date(2026, 1, 5)
DAYS = 180
OUT = Path(__file__).parent / "data"

# true channel -> (share of inbound volume, stage-by-stage conversion)
# Stages: contacted -> triaged -> booked -> attended -> paid
CHANNELS = {
    "Paid search, Google": (0.17, [0.82, 0.66, 0.54, 0.80, 0.93]),
    "Paid search, Bing":   (0.04, [0.88, 0.78, 0.68, 0.86, 0.95]),
    "Organic search":      (0.14, [0.85, 0.74, 0.62, 0.84, 0.94]),
    "Email":               (0.19, [0.80, 0.70, 0.58, 0.82, 0.93]),
    "Webinar":             (0.37, [0.46, 0.22, 0.11, 0.72, 0.90]),
    "Referral":            (0.05, [0.92, 0.86, 0.79, 0.89, 0.96]),
    "Direct":              (0.04, [0.70, 0.55, 0.42, 0.76, 0.90]),
}

# How the CRM records each true channel. The picklist cannot express everything,
# so several true channels collapse onto one value and some are lost entirely.
#   - Bing is written down as Google, because the picklist has one paid entry
#   - Email links carry no tracking, so most email arrives looking like Direct
#   - A webinar registrant with no record type set leaves the field blank
RECORDING = {
    "Paid search, Google": [("Google AdWords", 1.00)],
    "Paid search, Bing":   [("Google AdWords", 1.00)],
    "Organic search":      [("Organic Search", 0.94), ("", 0.06)],
    "Email":               [("Direct", 0.81), ("Email Campaign", 0.19)],
    "Webinar":             [("Webinar", 0.58), ("", 0.42)],
    "Referral":            [("Referral", 0.97), ("", 0.03)],
    "Direct":              [("Direct", 1.00)],
}

STAGES = ["contacted", "triaged", "booked", "attended", "paid"]


def main() -> None:
    rng = random.Random(RANDOM_SEED)
    OUT.mkdir(exist_ok=True)

    names = list(CHANNELS)
    weights = [CHANNELS[c][0] for c in names]
    rows = []

    for i in range(1, N + 1):
        true_channel = rng.choices(names, weights=weights, k=1)[0]
        rates = CHANNELS[true_channel][1]

        opts = RECORDING[true_channel]
        recorded = rng.choices([o for o, _ in opts],
                              weights=[w for _, w in opts], k=1)[0]

        created = START + timedelta(days=rng.randrange(DAYS))

        reached = {}
        alive = True
        for stage, rate in zip(STAGES, rates):
            alive = alive and rng.random() < rate
            reached[stage] = 1 if alive else 0

        rows.append({
            "lead_id": f"LEAD-{i:06d}",
            "created_date": created.isoformat(),
            "true_channel": true_channel,
            "recorded_lead_source": recorded,
            **reached,
        })

    path = OUT / "leads.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"{len(rows):,} leads written to {path}")
    blank = sum(1 for r in rows if r["recorded_lead_source"] == "")
    paid = sum(r["paid"] for r in rows)
    print(f"  recorded source blank   {blank:>6,}  {100 * blank / len(rows):>5.1f}%")
    print(f"  reached paid            {paid:>6,}  {100 * paid / len(rows):>5.1f}%")


if __name__ == "__main__":
    main()
