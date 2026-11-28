-- Q4b. Channel preference by RFM segment: share of purchases made on web, catalog and store.
-- Also shows average web visits per month and deal-purchase share.
SELECT s.rfm_segment,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(c.NumWebPurchases) / SUM(c.TotalPurchases), 1) AS web_share_pct,
       ROUND(100.0 * SUM(c.NumCatalogPurchases) / SUM(c.TotalPurchases), 1) AS catalog_share_pct,
       ROUND(100.0 * SUM(c.NumStorePurchases) / SUM(c.TotalPurchases), 1) AS store_share_pct,
       ROUND(AVG(c.NumWebVisitsMonth), 1) AS avg_web_visits_month,
       ROUND(100.0 * SUM(c.NumDealsPurchases) / SUM(c.TotalPurchases), 1) AS deals_per_100_purchases
FROM rfm_segments s
JOIN customers c ON c.ID = s.ID
GROUP BY s.rfm_segment
UNION ALL
SELECT 'All customers', COUNT(*),
       ROUND(100.0 * SUM(NumWebPurchases) / SUM(TotalPurchases), 1),
       ROUND(100.0 * SUM(NumCatalogPurchases) / SUM(TotalPurchases), 1),
       ROUND(100.0 * SUM(NumStorePurchases) / SUM(TotalPurchases), 1),
       ROUND(AVG(NumWebVisitsMonth), 1),
       ROUND(100.0 * SUM(NumDealsPurchases) / SUM(TotalPurchases), 1)
FROM customers
ORDER BY 1;
