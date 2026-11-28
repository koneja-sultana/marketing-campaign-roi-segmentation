-- Q4a. How big is each RFM segment, what does it look like, and how does it respond to the last campaign?
SELECT s.rfm_segment,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_customers,
       ROUND(AVG(s.Recency), 1) AS avg_recency_days,
       ROUND(AVG(s.frequency), 1) AS avg_purchases,
       ROUND(AVG(s.monetary), 0) AS avg_spend,
       ROUND(AVG(c.Income), 0) AS avg_income,
       ROUND(AVG(c.Children), 2) AS avg_children,
       SUM(c.Response) AS responders,
       ROUND(100.0 * AVG(c.Response), 2) AS response_rate_pct
FROM rfm_segments s
JOIN customers c ON c.ID = s.ID
GROUP BY s.rfm_segment
ORDER BY response_rate_pct DESC;
