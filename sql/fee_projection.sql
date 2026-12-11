-- Static fee projection in DuckDB: last year's orders priced under each policy, with no change
-- in how stores order. Paths are relative to the repository root.

-- V1: slots with each store's annual purchases (drives the fee waiver)
CREATE OR REPLACE VIEW v_slots AS
SELECT s.*, SUM(order_value) OVER (PARTITION BY store_id) AS annual_purchases
FROM read_csv_auto('data/delivery_slots.csv.gz') s;

-- V2: the policies, same values as feemodel/policy.py
CREATE OR REPLACE TABLE policy AS
SELECT * FROM (VALUES
    ('A', 1000, 45, 75, 500000, 0),
    ('B', 1500, 35, 75, 500000, 0),
    ('C',    0,  0, 50, 750000, 15)
) t(policy, min_order, small_order_fee, empty_slot_fee, waiver_purchases, per_delivery_fee);

-- V3: every slot priced under every policy
CREATE OR REPLACE VIEW v_priced AS
SELECT p.policy, s.store_id, s.order_value, s.annual_purchases,
       s.annual_purchases >= p.waiver_purchases AS waived,
       CASE WHEN s.annual_purchases < p.waiver_purchases AND s.order_value > 0 AND s.order_value < p.min_order
            THEN p.small_order_fee ELSE 0 END AS small_order_fee,
       CASE WHEN s.annual_purchases < p.waiver_purchases AND s.order_value = 0
            THEN p.empty_slot_fee ELSE 0 END AS empty_slot_fee,
       CASE WHEN s.annual_purchases < p.waiver_purchases AND s.order_value > 0
            THEN p.per_delivery_fee ELSE 0 END AS per_delivery_fee
FROM v_slots s CROSS JOIN policy p;

-- Q1: revenue by policy and fee type
SELECT policy,
       SUM(small_order_fee) AS small_order_revenue,
       SUM(empty_slot_fee) AS empty_slot_revenue,
       SUM(per_delivery_fee) AS per_delivery_revenue,
       SUM(small_order_fee + empty_slot_fee + per_delivery_fee) AS total_fee_revenue
FROM v_priced
GROUP BY policy
ORDER BY policy;

-- Q2: fee burden by store size band
SELECT policy,
       CASE WHEN annual_purchases < 100000 THEN '1 Under $100k'
            WHEN annual_purchases < 250000 THEN '2 $100k-250k'
            WHEN annual_purchases < 500000 THEN '3 $250k-500k'
            ELSE '4 $500k and over' END AS size_band,
       COUNT(DISTINCT store_id) AS stores,
       SUM(small_order_fee + empty_slot_fee + per_delivery_fee) AS fees,
       ROUND(SUM(small_order_fee + empty_slot_fee + per_delivery_fee) / SUM(order_value), 4) AS fee_share_of_purchases
FROM v_priced
GROUP BY policy, size_band
ORDER BY policy, size_band;

-- Q3: the 10 stores paying the most as a share of purchases under policy B
SELECT store_id, ROUND(annual_purchases) AS annual_purchases,
       SUM(small_order_fee + empty_slot_fee) AS fees,
       ROUND(SUM(small_order_fee + empty_slot_fee) / annual_purchases, 4) AS fee_share
FROM v_priced
WHERE policy = 'B'
GROUP BY store_id, annual_purchases
ORDER BY fee_share DESC
LIMIT 10;
