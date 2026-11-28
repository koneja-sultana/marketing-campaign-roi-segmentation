-- Q1b. Acceptance rate for each of the 6 campaigns, by RFM segment.
WITH long_form AS (
    SELECT s.rfm_segment, 1 AS campaign_no, 'Cmp1' AS campaign, c.AcceptedCmp1 AS accepted FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 2, 'Cmp2', c.AcceptedCmp2 FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 3, 'Cmp3', c.AcceptedCmp3 FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 4, 'Cmp4', c.AcceptedCmp4 FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 5, 'Cmp5', c.AcceptedCmp5 FROM customers c JOIN rfm_segments s ON s.ID = c.ID
    UNION ALL SELECT s.rfm_segment, 6, 'Last (Response)', c.Response FROM customers c JOIN rfm_segments s ON s.ID = c.ID
)
SELECT rfm_segment, campaign_no, campaign,
       COUNT(*) AS customers,
       SUM(accepted) AS acceptances,
       ROUND(100.0 * SUM(accepted) / COUNT(*), 2) AS acceptance_rate_pct
FROM long_form
GROUP BY rfm_segment, campaign_no, campaign
ORDER BY rfm_segment, campaign_no;
