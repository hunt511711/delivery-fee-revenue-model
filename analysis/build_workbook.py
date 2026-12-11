"""Build excel/Fee_Scenario_Planner.xlsx: change a minimum or a fee and the revenue updates.

The workbook prices last year's orders with live COUNTIFS formulas over the Data sheet, so
anyone can try a new policy without Python. The expected-response factor comes from the
Python simulation (output/scenarios.csv).

    python analysis/build_workbook.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
HEAD, BLUE = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="257DE0")
INPUT = PatternFill("solid", fgColor="FFF2CC")


def main() -> None:
    slots = pd.read_csv(ROOT / "data" / "delivery_slots.csv.gz")
    slots["annual_purchases"] = slots.groupby("store_id").order_value.transform("sum").round(2)
    scen = pd.read_csv(ROOT / "output" / "scenarios.csv")
    static = scen[scen.response == "No change"].set_index("policy").fee_revenue
    expected = scen[scen.response == "Expected"].set_index("policy").fee_revenue
    factors = (expected / static).round(3).tolist()

    wb = Workbook()
    ws = wb.active
    ws.title = "Planner"
    ws["A1"], ws["A1"].font = "Delivery fee scenario planner", Font(bold=True, size=14)
    ws["A2"] = "Yellow cells are inputs. Revenue prices last year's orders (Data sheet). Synthetic data."
    n = len(slots) + 1
    rng = {"val": f"Data!$C$2:$C${n}", "buy": f"Data!$D$2:$D${n}"}

    rows = [
        ("Minimum order ($)", [1000, 1500, 0], True),
        ("Small-order fee ($)", [45, 35, 0], True),
        ("Empty-slot fee ($)", [75, 75, 50], True),
        ("Fee waived at annual purchases of ($)", [500000, 500000, 750000], True),
        ("Fee on every delivery ($)", [0, 0, 15], True),
    ]
    ws["A4"] = "Policy"
    for j, name in enumerate(["A", "B", "C"]):
        c = ws.cell(row=4, column=2 + j, value=name)
        c.font, c.fill = HEAD, BLUE
    ws["A4"].font, ws["A4"].fill = HEAD, BLUE
    for i, (label, vals, is_input) in enumerate(rows, start=5):
        ws.cell(row=i, column=1, value=label)
        for j, v in enumerate(vals):
            c = ws.cell(row=i, column=2 + j, value=v)
            c.fill, c.number_format = INPUT, "#,##0"
    calc = [
        ("Small orders charged", lambda L: f'=COUNTIFS({rng["val"]},">0",{rng["val"]},"<"&{L}5,{rng["buy"]},"<"&{L}8)', "#,##0"),
        ("Empty slots charged", lambda L: f'=COUNTIFS({rng["val"]},0,{rng["buy"]},"<"&{L}8)', "#,##0"),
        ("Deliveries charged the flat fee", lambda L: f'=IF({L}9>0,COUNTIFS({rng["val"]},">0",{rng["buy"]},"<"&{L}8),0)', "#,##0"),
        ("Static fee revenue ($)", lambda L: f"={L}11*{L}6+{L}12*{L}7+{L}13*{L}9", "$#,##0"),
        ("Expected-response factor", None, "0.0%"),
        ("Expected fee revenue ($)", lambda L: f"={L}14*{L}15", "$#,##0"),
    ]
    for i, (label, f, fmt) in enumerate(calc, start=11):
        ws.cell(row=i, column=1, value=label).font = Font(bold=label.startswith(("Static", "Expected fee")))
        for j, L in enumerate("BCD"):
            c = ws.cell(row=i, column=2 + j, value=factors[j] if f is None else f(L))
            c.number_format = fmt
            if f is None:
                c.fill = INPUT
    ws["A18"] = ("The expected-response factor is fee revenue after stores change how they order, divided by the "
                 "static revenue, from the Python simulation. Change it if you assume a different response.")
    ws.column_dimensions["A"].width = 38
    for L in "BCD":
        ws.column_dimensions[L].width = 14
    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0")
    ws.add_data_validation(dv)
    dv.add("B5:D9")

    data = wb.create_sheet("Data")
    data.append(["store_id", "week", "order_value", "annual_purchases"])
    for r in slots[["store_id", "week", "order_value", "annual_purchases"]].itertuples(index=False):
        data.append(list(r))
    data.freeze_panes = "A2"
    out = ROOT / "excel" / "Fee_Scenario_Planner.xlsx"
    out.parent.mkdir(exist_ok=True)
    wb.save(out)
    print(f"wrote {out.relative_to(ROOT)} ({len(slots):,} data rows)")


if __name__ == "__main__":
    main()
