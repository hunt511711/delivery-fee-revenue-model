"""Project fee revenue for each policy under each behavior response.

    python analysis/run_model.py
Writes output/ tables and docs/results.md.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from feemodel.policy import POLICIES, FeePolicy, charge, store_summary  # noqa: E402
from feemodel.response import COST_PER_STOP, RESPONSES, simulate  # noqa: E402

OUT = ROOT / "output"
BANDS = [0, 100_000, 250_000, 500_000, float("inf")]
BAND_LABELS = ["Under $100k", "$100k-250k", "$250k-500k", "$500k and over"]


def money(x: float) -> str:
    return f"${x:,.0f}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    slots = pd.read_csv(ROOT / "data" / "delivery_slots.csv.gz")

    scen = pd.DataFrame([simulate(slots, p, r) for p in POLICIES for r in RESPONSES])
    scen.to_csv(OUT / "scenarios.csv", index=False)

    bands = []
    for p in POLICIES:
        s = store_summary(charge(slots, p))
        s["band"] = pd.cut(s.annual_purchases, BANDS, labels=BAND_LABELS, right=False)
        b = s.groupby("band", observed=False).agg(stores=("store_id", "size"), purchases=("annual_purchases", "sum"),
                                                  fees=("fees", "sum")).reset_index()
        b["fee_pct_of_purchases"] = b.fees / b.purchases
        b.insert(0, "policy", p.name)
        bands.append(b)
    bands = pd.concat(bands)
    bands.to_csv(OUT / "fee_by_store_size.csv", index=False)

    grid = []
    for m in [500, 750, 1000, 1250, 1500, 2000]:
        for f in [25, 35, 45, 55]:
            pol = FeePolicy(f"min {m} fee {f}", m, f, 75, 500_000)
            r = simulate(slots, pol, RESPONSES[1])
            grid.append({"min_order": m, "small_order_fee": f, "fee_revenue": r["fee_revenue"],
                         "total_benefit": r["total_benefit"], "stores_over_2pct": r["stores_over_2pct"]})
    grid = pd.DataFrame(grid)
    grid.to_csv(OUT / "sensitivity.csv", index=False)

    static = scen[scen.response == "No change"].set_index("policy").fee_revenue
    exp = scen[scen.response == "Expected"].set_index("policy")
    lines = ["# Delivery fee results (synthetic data)", "",
             f"{len(slots):,} scheduled delivery slots from 600 stores over 52 weeks, "
             f"${slots.order_value.sum() / 1e6:,.1f}M of purchases. A stop costs ${COST_PER_STOP:.0f}.", "",
             "## Scenarios", ""]
    show = scen.copy()
    for c in ["fee_revenue", "stop_cost_saved", "total_benefit", "purchases_over_2pct"]:
        show[c] = show[c].map(money)
    lines += [show.to_markdown(index=False), "", "## Expected response compared with the static projection", ""]
    for pol in static.index:
        lines.append(f"- {pol}: fee revenue {money(exp.loc[pol, 'fee_revenue'])}, "
                     f"{exp.loc[pol, 'fee_revenue'] / static[pol]:.0%} of the static {money(static[pol])}; "
                     f"total benefit with stop savings {money(exp.loc[pol, 'total_benefit'])}.")
    b = bands.copy()
    b["purchases"], b["fees"] = b.purchases.map(money), b.fees.map(money)
    b["fee_pct_of_purchases"] = b.fee_pct_of_purchases.map("{:.2%}".format)
    lines += ["", "## Fee burden by store size (static)", "", b.to_markdown(index=False), "",
              "## Sensitivity, policy A family, expected response", ""]
    g = grid.pivot(index="min_order", columns="small_order_fee", values="total_benefit").map(money)
    lines += [g.to_markdown(), ""]
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "results.md").write_text("\n".join(lines))
    print(scen[["policy", "response", "fee_revenue", "stops_avoided", "total_benefit", "stores_over_2pct"]].round(0).to_string())
    print(grid.pivot(index="min_order", columns="small_order_fee", values="total_benefit").round(-3))


if __name__ == "__main__":
    main()
