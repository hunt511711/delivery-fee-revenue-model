import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from feemodel.policy import POLICIES, FeePolicy, charge, store_summary  # noqa: E402
from feemodel.response import RESPONSES, adoption_probability, consolidate, simulate  # noqa: E402


@pytest.fixture(scope="module")
def slots() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data" / "delivery_slots.csv.gz")


def test_fee_rules_on_hand_made_slots():
    s = pd.DataFrame({"store_id": ["X"] * 4 + ["BIG"], "week": [1, 2, 3, 4, 1], "slot": 1,
                      "order_value": [0.0, 400.0, 1000.0, 2500.0, 900_000.0]})
    out = charge(s, FeePolicy("t", 1000, 45, 75, 500_000))
    assert out.fee.tolist() == [75, 45, 0, 0, 0]          # empty, small, at minimum, large, waived store
    flat = charge(s, FeePolicy("t", 0, 0, 50, 500_000, per_delivery_fee=15))
    assert flat.fee.tolist() == [50, 15, 15, 15, 0]


def test_consolidation_moves_small_orders_forward_and_keeps_dollars():
    s = pd.DataFrame({"store_id": "X", "week": [1, 2, 3, 4], "slot": 1, "order_value": [300.0, 400.0, 0.0, 2000.0]})
    out = consolidate(s, 1000, drop_empty=1.0, follow_through=1.0, rng=np.random.default_rng(0))
    assert out.order_value.tolist() == [2700.0]
    assert out.order_value.sum() == s.order_value.sum()


def test_static_revenue_matches_sql(slots):
    import duckdb
    sys.path.insert(0, str(ROOT / "analysis"))
    from run_sql import run
    cwd = os.getcwd()
    try:
        sql = run(duckdb.connect())
    finally:
        os.chdir(cwd)
    q1 = next(v for k, v in sql.items() if k.startswith("Q1")).set_index("policy").total_fee_revenue
    for key, pol in zip("ABC", POLICIES):
        assert charge(slots, pol).fee.sum() == pytest.approx(q1[key])


def test_adoption_rises_with_fee_share():
    p = adoption_probability(pd.Series([0.0, 0.01, 0.02, 0.05]), 2.0)
    assert p.is_monotonic_increasing and p.iloc[2] == pytest.approx(0.5)
    assert (adoption_probability(pd.Series([0.05]), None) == 0).all()


def test_response_lowers_fees_and_saves_stops(slots):
    pol = POLICIES[0]
    none, exp = simulate(slots, pol, RESPONSES[0]), simulate(slots, pol, RESPONSES[1])
    assert none["fee_revenue"] == pytest.approx(store_summary(charge(slots, pol)).fees.sum())
    assert exp["fee_revenue"] < none["fee_revenue"]
    assert exp["stops_avoided"] > 0 and exp["total_benefit"] > exp["fee_revenue"]


def test_data_shape(slots):
    assert slots.store_id.nunique() == 600
    assert slots.week.between(1, 52).all()
    assert (slots.order_value >= 0).all()
