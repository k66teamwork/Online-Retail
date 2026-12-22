"""Generate synthetic handoff files for an end-to-end smoke run."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


EXTRA = [
    "avg_order_value", "avg_days_between_orders", "unique_products", "cancel_rate",
    "q4_purchase_share", "tenure_days", "avg_units_per_order",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    transactions = []
    for name, day in (("train", "2010-12-01"), ("validation", "2011-03-15"), ("test", "2011-09-10")):
        size = 120
        customer_ids = [f"DEMO-{index:04d}" for index in range(size)]
        tier = np.repeat(np.arange(3), size // 3)
        frame = pd.DataFrame({
            "customer_id": customer_ids, "snapshot_date": day,
            "country": np.where(np.arange(size) % 2, "Demo A", "Demo B"),
            "baseline_segment": np.array(["RFM1", "RFM2", "RFM3", "RFM4", "RFM5"])[
                np.clip(tier * 2 - rng.integers(0, 2, size), 0, 4)
            ],
            "recency": 90 - tier * 40 + rng.uniform(0, 10, size),
            "frequency": 1 + tier * 8 + rng.integers(0, 4, size),
            "monetary": 20 + tier * 200 + rng.uniform(0, 65, size),
        })
        # Include five distinct synthetic baseline labels.
        frame.loc[frame.index[:5], "baseline_segment"] = [f"RFM{i}" for i in range(1, 6)]
        for index, field in enumerate(EXTRA, start=1):
            frame[field] = rng.uniform(0, 1, size) + tier * (index % 3) / 10
        frame.to_csv(args.output / f"{name}_features.csv", index=False)
        bought = rng.random(size) < (0.20 + 0.30 * tier)
        for key, group in zip(np.asarray(customer_ids)[bought], tier[bought]):
            transactions.append((key, str(pd.Timestamp(day) + pd.Timedelta(days=30)), 30 + int(group) * 20, 1))
    transaction_frame = pd.DataFrame(
        transactions, columns=["customer_id", "invoice_date", "line_amount_gbp", "is_purchase"],
    )
    transaction_frame.loc[transaction_frame.invoice_date < "2011-09-10"].to_csv(
        args.output / "development_transactions.csv", index=False,
    )
    transaction_frame.loc[transaction_frame.invoice_date >= "2011-09-10"].to_csv(
        args.output / "test_transactions.csv", index=False,
    )


if __name__ == "__main__":
    main()
