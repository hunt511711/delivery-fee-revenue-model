"""How stores react to a fee, and what that does to revenue and delivery cost.

Stores that pay more in fees are more likely to change how they order. A store that
adopts:
  - drops most of its empty slots (it tells the DC to skip the stop), and
  - combines most small orders: an order below the minimum is added to the store's
    next order, so the truck makes one stop instead of two.
Both remove stops, which saves delivery cost even as fee revenue falls.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from feemodel.policy import FeePolicy, annual_purchases, charge, store_summary

COST_PER_STOP = 65.0   # driver time, fuel and unload for one store stop


@dataclass(frozen=True)
class Response:
    name: str
    midpoint_pct: float | None  # fee as % of purchases at which half of stores change; None = nobody changes
    follow_through: float = 0.6  # share of a changing store's small orders that it actually combines
    empty_slots_dropped: float = 0.7


RESPONSES = [Response("No change", None), Response("Expected", 2.0), Response("Strong", 1.0, follow_through=0.85, empty_slots_dropped=0.9)]


def adoption_probability(fee_pct: pd.Series, midpoint_pct: float | None) -> pd.Series:
    """Logistic in the fee as a share of purchases. Half of stores change at midpoint_pct."""
    if midpoint_pct is None:
        return pd.Series(0.0, index=fee_pct.index)
    return 1 / (1 + np.exp(-(fee_pct.fillna(0) * 100 - midpoint_pct) * 2.2))


def consolidate(store_slots: pd.DataFrame, min_order: float, drop_empty: float, follow_through: float,
                rng: np.random.Generator) -> pd.DataFrame:
    s = store_slots.sort_values(["week", "slot"]).copy()
    values = s.order_value.to_numpy().copy()
    removed = np.zeros(len(values), dtype=bool)
    empty = np.flatnonzero(values == 0)
    removed[empty[rng.random(len(empty)) < drop_empty]] = True
    if min_order > 0:
        carry, carry_idx = 0.0, None
        for i in range(len(values)):
            if removed[i] or values[i] == 0:
                continue
            values[i] += carry
            if carry_idx is not None:
                removed[carry_idx] = True
            carry, carry_idx = 0.0, None
            if values[i] < min_order and i < len(values) - 1 and rng.random() < follow_through:
                carry, carry_idx = values[i], i
    s["order_value"] = values
    return s[~removed]


def simulate(slots: pd.DataFrame, policy: FeePolicy, response: Response, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    purchases = annual_purchases(slots)
    base = charge(slots, policy, purchases)
    summary = store_summary(base).set_index("store_id")
    p = adoption_probability(summary.fee_pct_of_purchases, response.midpoint_pct)
    adopters = p.index[(rng.random(len(p)) < p.to_numpy()) & ~summary.waived.to_numpy()]
    keep = slots[~slots.store_id.isin(adopters)]
    changed = [consolidate(g, policy.min_order, response.empty_slots_dropped, response.follow_through, rng)
               for _, g in slots[slots.store_id.isin(adopters)].groupby("store_id")]
    after = pd.concat([keep, *changed], ignore_index=True) if changed else keep
    charged = charge(after, policy, purchases)
    stops_avoided = len(slots) - len(after)
    fee_revenue = charged.fee.sum()
    final = store_summary(charged)
    return {
        "policy": policy.name, "response": response.name,
        "fee_revenue": fee_revenue,
        "stores_paying": int((final.fees > 0).sum()),
        "stores_changing": len(adopters),
        "stops_avoided": stops_avoided,
        "stop_cost_saved": stops_avoided * COST_PER_STOP,
        "total_benefit": fee_revenue + stops_avoided * COST_PER_STOP,
        "stores_over_2pct": int((final.fee_pct_of_purchases > 0.02).sum()),
        "purchases_over_2pct": float(final.loc[final.fee_pct_of_purchases > 0.02, "annual_purchases"].sum()),
    }
