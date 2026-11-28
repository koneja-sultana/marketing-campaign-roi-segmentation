-- Q2a. ROI per campaign under the dataset's own unit economics (NOT real business figures):
--   cost = Z_CostContact (3) x customers contacted, revenue = Z_Revenue (11) x acceptances.
-- Assumes every customer was contacted in every campaign, which the data does not confirm.
-- Break-even acceptance rate = 3 / 11 = 27.3 percent.
WITH long_form AS (
    SELECT 1 AS campaign_no, 'Cmp1' AS campaign, AcceptedCmp1 AS accepted, Z_CostContact, Z_Revenue FROM customers
    UNION ALL SELECT 2, 'Cmp2', AcceptedCmp2, Z_CostContact, Z_Revenue FROM customers
    UNION ALL SELECT 3, 'Cmp3', AcceptedCmp3, Z_CostContact, Z_Revenue FROM customers
    UNION ALL SELECT 4, 'Cmp4', AcceptedCmp4, Z_CostContact, Z_Revenue FROM customers
    UNION ALL SELECT 5, 'Cmp5', AcceptedCmp5, Z_CostContact, Z_Revenue FROM customers
    UNION ALL SELECT 6, 'Last (Response)', Response, Z_CostContact, Z_Revenue FROM customers
),
agg AS (
    SELECT campaign_no, campaign,
           COUNT(*) AS contacted,
           SUM(accepted) AS acceptances,
           SUM(Z_CostContact) AS cost,
           SUM(accepted * Z_Revenue) AS revenue
    FROM long_form
    GROUP BY campaign_no, campaign
)
SELECT campaign_no, campaign, contacted, acceptances, cost, revenue,
       revenue - cost AS net_profit,
       ROUND(100.0 * (revenue - cost) / cost, 1) AS roi_pct
FROM agg
ORDER BY campaign_no;
