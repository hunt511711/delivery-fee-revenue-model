"""Fee policies and the static (no behavior change) fee calculation."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class FeePolicy:
    name: str
    min_order: float          # orders below this pay the small-order fee
    small_order_fee: float
    empty_slot_fee: float     # charged when a scheduled delivery has no order
    waiver_purchases: float   # stores buying at least this much a year pay no fees
    per_delivery_fee: float = 0.0  # flat fee on every delivered order (0 = none)


POLICIES = [
    FeePolicy("A: $1,000 minimum, $45 fee", 1000, 45, 75, 500_000),
    FeePolicy("B: $1,500 minimum, $35 fee", 1500, 35, 75, 500_000),
    FeePolicy("C: $15 per delivery", 0, 0, 50, 750_000, per_delivery_fee=15),
]


def annual_purchases(slots: pd.DataFrame) -> pd.Series:
    return slots.groupby("store_id").order_value.sum().rename("annual_purchases")


def charge(slots: pd.DataFrame, policy: FeePolicy, purchases: pd.Series | None = None) -> pd.DataFrame:
    """Add fee columns to each slot. Waiver status uses last year's purchases."""
    purchases = annual_purchases(slots) if purchases is None else purchases
    out = slots.copy()
    waived = out.store_id.map(purchases).fillna(0) >= policy.waiver_purchases
    ordered = out.order_value > 0
    out["small_order_fee"] = np.where(~waived & ordered & (out.order_value < policy.min_order), policy.small_order_fee, 0.0)
    out["empty_slot_fee"] = np.where(~waived & ~ordered, policy.empty_slot_fee, 0.0)
    out["per_delivery_fee"] = np.where(~waived & ordered, policy.per_delivery_fee, 0.0)
    out["fee"] = out.small_order_fee + out.empty_slot_fee + out.per_delivery_fee
    out["waived"] = waived
    return out


def store_summary(charged: pd.DataFrame) -> pd.DataFrame:
    g = charged.groupby("store_id")
    s = pd.DataFrame({
        "annual_purchases": g.order_value.sum(),
        "orders": g.order_value.apply(lambda v: int((v > 0).sum())),
        "empty_slots": g.order_value.apply(lambda v: int((v == 0).sum())),
        "fees": g.fee.sum(),
        "waived": g.waived.first(),
    })
    s["fee_pct_of_purchases"] = s.fees / s.annual_purchases.where(s.annual_purchases > 0)
    return s.reset_index()
