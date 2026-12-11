# Delivery Fee Revenue Model

Project what a new store delivery fee would earn, and what it would cost the smallest stores, before it goes to leadership. The model compares three fee designs and shows how much of the "static" revenue survives once stores change how they order. Everything runs on seeded synthetic data.

![Scenarios](images/scenarios.png)

## The problem

A regional distributor delivers to 600 stores on fixed weekly slots. Some stores send many small orders, and some slots come up empty, but the truck still plans the stop. The distributor wants to charge for this and has three designs on the table:

| Policy | Small-order fee | Empty-slot fee | Waived for stores buying |
|:--|:--|:--|:--|
| A | $45 on orders under $1,000 | $75 | $500k a year or more |
| B | $35 on orders under $1,500 | $75 | $500k a year or more |
| C | $15 on every delivery | $50 | $750k a year or more |

The usual projection multiplies last year's small orders and empty slots by the fee. That assumes no store changes anything, which is the one thing a fee is designed to cause.

## Approach

1. **Synthetic order history** (`generator/generate_data.py`, seed 3141). 600 stores, one or two slots a week, 52 weeks: 45,968 slots and $138.5M of purchases. 14% of slots are empty.
2. **Fee rules** (`feemodel/policy.py`). One function prices every slot under a policy; waivers use last year's purchases.
3. **Store response** (`feemodel/response.py`). The more a store would pay as a share of its purchases, the more likely it is to change. A store that changes drops most of its empty slots and combines small orders into its next order. Three responses:
   - **No change:** the static projection.
   - **Expected:** half of stores change once fees reach 2% of their purchases.
   - **Strong:** half change at 1%, and they follow through more.
   
   Every removed stop saves $65 of driver time, fuel and unloading, so the model reports fee revenue, delivery cost saved and the total of the two.
4. **Scenarios and sensitivity** (`analysis/run_model.py`). Every policy under every response, plus a grid of minimums and fees.
5. **SQL** (`sql/fee_projection.sql`, run in DuckDB by `analysis/run_sql.py`). The static projection, fee burden by store size and the stores paying the most. A test checks SQL and Python agree to the cent.
6. **Excel planner** (`excel/Fee_Scenario_Planner.xlsx`, built by `analysis/build_workbook.py`). Change a minimum, a fee or a waiver level and live COUNTIFS formulas reprice last year's 45,968 slots. Recalculated in LibreOffice, it matches Python exactly.

## Results

| Policy | Static fee revenue | Expected fee revenue | Share kept | Expected total with saved stops |
|:--|--:|--:|--:|--:|
| A: $1,000 minimum, $45 fee | $763k | $508k | 67% | $750k |
| B: $1,500 minimum, $35 fee | $868k | $570k | 66% | $905k |
| C: $15 per delivery | $874k | $808k | 93% | $893k |

- **The static number overstates fee revenue by about a third for A and B.** Stores combine orders and skip empty slots, and that removes the very orders the fee was charging.
- **Saved stops make up most of the gap.** Under B, stores that change remove 5,148 stops a year, worth $335k in delivery cost. Total benefit stays between $741k and $924k across all nine scenarios.
- **C is the most predictable.** It keeps 93% of its fee revenue, because a flat fee can't be avoided by ordering bigger. It also removes the fewest stops.
- **Small stores carry the fee.** Stores buying under $100k a year are 10% of purchases but pay 49% of policy A's fees, 2.8% of what they buy.

![Fee burden](images/fee_burden.png)

- **A higher minimum earns more, and hurts more stores.** Moving A's minimum from $1,000 to $1,500 at the same $45 fee lifts the expected total from $750k to $981k, and raises the stores paying over 2% of their purchases from 45 to 67.

![Sensitivity](images/sensitivity.png)

Full tables: [docs/results.md](docs/results.md) and [docs/sql_results.md](docs/sql_results.md).

## Recommendations

1. Budget on the expected case, not the static projection, and report fee revenue and delivery cost saved side by side.
2. Choose B if the goal is fewer stops and C if the goal is predictable revenue.
3. Cap any store's fees at 2% of its purchases, or offer small stores a lower minimum, before the program starts.
4. Re-run the model after three months of real fee data, and replace the assumed response with the one stores actually showed.

## Run it

```bash
pip install -r requirements.txt
python generator/generate_data.py    # data/
python analysis/run_model.py         # output/ and docs/results.md
python analysis/run_sql.py           # docs/sql_results.md
python analysis/make_charts.py       # images/
python analysis/build_workbook.py    # excel/Fee_Scenario_Planner.xlsx
pytest
```

## Repository layout

```
generator/   synthetic stores and a year of delivery slots
feemodel/    fee rules and the store response simulation
analysis/    scenarios, SQL runner, charts and the Excel builder
sql/         DuckDB fee projection
excel/       scenario planner with live formulas
data/        stores and delivery slots
output/      scenario, size band and sensitivity tables
docs/        results tables
tests/       fee rules, consolidation, response and SQL-vs-Python checks
```

## Notes

All stores, orders, fees and costs are made up. The response curves are assumptions, not estimates from real behavior, which is why the model shows three of them.

## License

MIT
