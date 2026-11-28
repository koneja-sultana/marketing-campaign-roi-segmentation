-- Q1a. What share of all customers accepted each of the 6 campaigns (Cmp1-5 and the last campaign, Response)?
-- Campaign order follows the column numbering. The dataset does not state dates or offers.
-- Portable form: UNION ALL instead of UNPIVOT.
WITH long_form AS (
    SELECT 1 AS campaign_no, 'Cmp1' AS campaign, ID, AcceptedCmp1 AS accepted FROM customers
    UNION ALL SELECT 2, 'Cmp2', ID, AcceptedCmp2 FROM customers
    UNION ALL SELECT 3, 'Cmp3', ID, AcceptedCmp3 FROM customers
    UNION ALL SELECT 4, 'Cmp4', ID, AcceptedCmp4 FROM customers
    UNION ALL SELECT 5, 'Cmp5', ID, AcceptedCmp5 FROM customers
    UNION ALL SELECT 6, 'Last (Response)', ID, Response FROM customers
)
SELECT campaign_no,
       campaign,
       COUNT(*) AS customers_contacted,
       SUM(accepted) AS acceptances,
       ROUND(100.0 * SUM(accepted) / COUNT(*), 2) AS acceptance_rate_pct
FROM long_form
GROUP BY campaign_no, campaign
ORDER BY campaign_no;
