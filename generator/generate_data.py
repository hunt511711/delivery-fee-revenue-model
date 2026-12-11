"""Synthetic order history for a regional distributor and its customer stores.

Each store has one or two scheduled delivery slots a week. A slot either carries an
order (with a dollar value) or comes up empty: the truck still plans the stop, but the
store sent nothing. One year of slots (52 weeks) is written to data/.

    python generator/generate_data.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 3141
N_STORES = 600
WEEKS = 52
REGIONS = ["North", "South", "East", "West", "Central"]
ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    rng = np.random.default_rng(SEED)
    size = rng.lognormal(mean=np.log(2200), sigma=0.75, size=N_STORES)          # typical order value
    slots = np.where(size > 3500, 2, np.where(rng.random(N_STORES) < 0.25, 2, 1))  # deliveries a week
    p_empty = np.clip(rng.beta(1.6, 14, N_STORES) * (1 + 0.6 * (slots == 2)), 0, 0.6)
    stores = pd.DataFrame({
        "store_id": [f"C{1000 + i}" for i in range(N_STORES)],
        "region": rng.choice(REGIONS, N_STORES, p=[0.24, 0.22, 0.2, 0.18, 0.16]),
        "slots_per_week": slots,
        "typical_order": size.round(0),
        "p_empty": p_empty,
        "sigma": rng.uniform(0.35, 0.8, N_STORES),
    })

    rows = []
    for s in stores.itertuples(index=False):
        n = WEEKS * s.slots_per_week
        week = np.repeat(np.arange(1, WEEKS + 1), s.slots_per_week)
        slot = np.tile(np.arange(1, s.slots_per_week + 1), WEEKS)
        season = 1 + 0.22 * np.sin(2 * np.pi * (week - 10) / 52)               # spring peak
        value = rng.lognormal(np.log(s.typical_order / s.slots_per_week ** 0.3), s.sigma, n) * season
        empty = rng.random(n) < s.p_empty
        value = np.where(empty, 0.0, value.round(2))
        rows.append(pd.DataFrame({"store_id": s.store_id, "week": week, "slot": slot, "order_value": value}))
    slots_df = pd.concat(rows, ignore_index=True)

    (ROOT / "data").mkdir(exist_ok=True)
    stores.drop(columns=["p_empty", "sigma"]).to_csv(ROOT / "data" / "stores.csv", index=False)
    slots_df.to_csv(ROOT / "data" / "delivery_slots.csv.gz", index=False)
    print(f"{len(stores)} stores, {len(slots_df):,} slots, "
          f"{(slots_df.order_value == 0).mean():.1%} empty, ${slots_df.order_value.sum() / 1e6:,.1f}M purchases")


if __name__ == "__main__":
    main()
