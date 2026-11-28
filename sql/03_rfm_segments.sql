-- Q3a. RFM segmentation with NTILE.
-- Recency = days since last purchase (lower is better), Frequency = web + catalog + store purchases
-- (deal purchases are a subset of these, so they are not added), Monetary = total spend over 2 years.
-- Scores run 1 (worst) to 4 (best). ID is a tiebreaker so scores are repeatable.
-- Segment rules (first match wins):
--   Champions         : R>=3 and F>=3 and M>=3
--   At-Risk Big Spend : R<=2 and F>=3 and M>=3
--   Recent Light      : R>=3 and (F<=2 or M<=2)
--   Dormant Low-Value : everything else (R<=2 and F<=2 or M<=2)
CREATE TABLE rfm_segments AS
WITH scored AS (
    SELECT ID, Recency, TotalPurchases AS frequency, TotalSpend AS monetary,
           NTILE(4) OVER (ORDER BY Recency DESC, ID) AS r_score,
           NTILE(4) OVER (ORDER BY TotalPurchases, ID) AS f_score,
           NTILE(4) OVER (ORDER BY TotalSpend, ID) AS m_score
    FROM customers
)
SELECT ID, Recency, frequency, monetary, r_score, f_score, m_score,
       CAST(r_score AS VARCHAR) || CAST(f_score AS VARCHAR) || CAST(m_score AS VARCHAR) AS rfm_code,
       CASE
           WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
           WHEN r_score <= 2 AND f_score >= 3 AND m_score >= 3 THEN 'At-Risk Big Spenders'
           WHEN r_score >= 3 THEN 'Recent Light Buyers'
           ELSE 'Dormant Low-Value'
       END AS rfm_segment
FROM scored;

SELECT * FROM rfm_segments ORDER BY ID;
