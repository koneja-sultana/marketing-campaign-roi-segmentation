-- Q2b. ROI if only one RFM segment had been contacted, per campaign (dataset convention: cost 3, revenue 11).
-- Compare with the all-customer ROI in 02_campaign_roi. In-sample: segments are built from the same data.
WITH long_form AS (
    SELECT s.rfm_segment, 1 AS campaign_no, 'Cmp1' AS campaign, c.AcceptedCmp1 AS accepted, c.Z_CostContact AS cost_each, c.Z_Revenue AS rev_each FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 2, 'Cmp2', c.AcceptedCmp2, c.Z_CostContact, c.Z_Revenue FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 3, 'Cmp3', c.AcceptedCmp3, c.Z_CostContact, c.Z_Revenue FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 4, 'Cmp4', c.AcceptedCmp4, c.Z_CostContact, c.Z_Revenue FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 5, 'Cmp5', c.AcceptedCmp5, c.Z_CostContact, c.Z_Revenue FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 6, 'Last (Response)', c.Response, c.Z_CostContact, c.Z_Revenue FROM customers c JOIN rfm_segments s ON s.ID = c.ID
)
SELECT rfm_segment, campaign_no, campaign,
       COUNT(*) AS contacted,
       SUM(accepted) AS acceptances,
       SUM(cost_each) AS cost,
       SUM(accepted * rev_each) AS revenue,
       ROUND(100.0 * (SUM(accepted * rev_each) - SUM(cost_each)) / SUM(cost_each), 1) AS roi_pct
FROM long_form
GROUP BY rfm_segment, campaign_no, campaign
ORDER BY rfm_segment, campaign_no;
