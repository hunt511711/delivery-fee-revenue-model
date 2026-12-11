# Delivery fee results (synthetic data)

45,968 scheduled delivery slots from 600 stores over 52 weeks, $138.5M of purchases. A stop costs $65.

## Scenarios

| policy                     | response   | fee_revenue   |   stores_paying |   stores_changing |   stops_avoided | stop_cost_saved   | total_benefit   |   stores_over_2pct | purchases_over_2pct   |
|:---------------------------|:-----------|:--------------|----------------:|------------------:|----------------:|:------------------|:----------------|-------------------:|:----------------------|
| A: $1,000 minimum, $45 fee | No change  | $762,855      |             539 |                 0 |               0 | $0                | $762,855        |                135 | $8,624,971            |
| A: $1,000 minimum, $45 fee | Expected   | $508,065      |             539 |               151 |            3725 | $242,125          | $750,190        |                 45 | $2,405,756            |
| A: $1,000 minimum, $45 fee | Strong     | $294,630      |             523 |               269 |            6868 | $446,420          | $741,050        |                  4 | $181,685              |
| B: $1,500 minimum, $35 fee | No change  | $868,040      |             541 |                 0 |               0 | $0                | $868,040        |                165 | $11,090,961           |
| B: $1,500 minimum, $35 fee | Expected   | $570,085      |             541 |               178 |            5148 | $334,620          | $904,705        |                 53 | $2,826,520            |
| B: $1,500 minimum, $35 fee | Strong     | $336,640      |             538 |               294 |            9038 | $587,470          | $924,110        |                  7 | $323,843              |
| C: $15 per delivery        | No change  | $873,555      |             581 |                 0 |               0 | $0                | $873,555        |                 92 | $5,169,054            |
| C: $15 per delivery        | Expected   | $808,455      |             581 |               127 |            1302 | $84,630           | $893,085        |                 62 | $2,928,003            |
| C: $15 per delivery        | Strong     | $716,955      |             581 |               296 |            3132 | $203,580          | $920,535        |                 35 | $1,325,511            |

## Expected response compared with the static projection

- A: $1,000 minimum, $45 fee: fee revenue $508,065, 67% of the static $762,855; total benefit with stop savings $750,190.
- B: $1,500 minimum, $35 fee: fee revenue $570,085, 66% of the static $868,040; total benefit with stop savings $904,705.
- C: $15 per delivery: fee revenue $808,455, 93% of the static $873,555; total benefit with stop savings $893,085.

## Fee burden by store size (static)

| policy                     | band           |   stores | purchases   | fees     | fee_pct_of_purchases   |
|:---------------------------|:---------------|---------:|:------------|:---------|:-----------------------|
| A: $1,000 minimum, $45 fee | Under $100k    |      206 | $13,321,320 | $371,955 | 2.79%                  |
| A: $1,000 minimum, $45 fee | $100k-250k     |      209 | $32,156,514 | $237,150 | 0.74%                  |
| A: $1,000 minimum, $45 fee | $250k-500k     |      127 | $46,482,453 | $153,750 | 0.33%                  |
| A: $1,000 minimum, $45 fee | $500k and over |       58 | $46,560,209 | $0       | 0.00%                  |
| B: $1,500 minimum, $35 fee | Under $100k    |      206 | $13,321,320 | $400,595 | 3.01%                  |
| B: $1,500 minimum, $35 fee | $100k-250k     |      209 | $32,156,514 | $290,510 | 0.90%                  |
| B: $1,500 minimum, $35 fee | $250k-500k     |      127 | $46,482,453 | $176,935 | 0.38%                  |
| B: $1,500 minimum, $35 fee | $500k and over |       58 | $46,560,209 | $0       | 0.00%                  |
| C: $15 per delivery        | Under $100k    |      206 | $13,321,320 | $247,610 | 1.86%                  |
| C: $15 per delivery        | $100k-250k     |      209 | $32,156,514 | $284,685 | 0.89%                  |
| C: $15 per delivery        | $250k-500k     |      127 | $46,482,453 | $261,065 | 0.56%                  |
| C: $15 per delivery        | $500k and over |       58 | $46,560,209 | $80,195  | 0.17%                  |

## Sensitivity, policy A family, expected response

|   min_order | 25       | 35         | 45         | 55         |
|------------:|:---------|:-----------|:-----------|:-----------|
|         500 | $485,250 | $503,945   | $519,060   | $533,070   |
|         750 | $568,985 | $603,775   | $631,665   | $659,895   |
|        1000 | $653,400 | $705,670   | $750,190   | $792,800   |
|        1250 | $733,410 | $806,450   | $866,585   | $920,895   |
|        1500 | $815,275 | $904,705   | $980,975   | $1,050,535 |
|        2000 | $955,130 | $1,075,375 | $1,183,045 | $1,273,945 |
