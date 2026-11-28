# Rebuild the dashboard in Tableau Public (30 to 45 minutes)

Personal portfolio project using public data. ROI below uses the dataset's constants (cost 3 per contact, revenue 11 per acceptance). These are not real business figures. Say so in a text box on the dashboard.

You need: free Tableau Public desktop app and a free Tableau Public account. File: `dashboard/tableau_extract.csv` (2,236 rows, 56 columns, one row per customer).

## 1. Connect and pivot (5 min)

1. Open Tableau Public, **Connect > Text file**, pick `tableau_extract.csv`.
2. On the data source page, check the data types: `Dt_Customer` should be Date, `Income` and `propensity_score` Number (decimal), `ID` should be set to String (click the icon, choose String) so it is not summed.
3. In the grid, Ctrl-click (Cmd-click) the six columns `AcceptedCmp1`, `AcceptedCmp2`, `AcceptedCmp3`, `AcceptedCmp4`, `AcceptedCmp5`, `Response`. Right-click one header and choose **Pivot**.
4. Rename `Pivot Field Names` to `Campaign` and `Pivot Field Values` to `Accepted`.
5. Expect 13,416 rows (2,236 x 6). Click **Sheet 1**.

## 2. Calculated fields (8 min)

Create each with **Analysis > Create Calculated Field**.

| Name | Formula |
|---|---|
| Campaign Label | `CASE [Campaign] WHEN 'AcceptedCmp1' THEN 'Cmp1' WHEN 'AcceptedCmp2' THEN 'Cmp2' WHEN 'AcceptedCmp3' THEN 'Cmp3' WHEN 'AcceptedCmp4' THEN 'Cmp4' WHEN 'AcceptedCmp5' THEN 'Cmp5' WHEN 'Response' THEN 'Last' END` |
| Customers | `COUNTD([ID])` |
| Acceptances | `SUM([Accepted])` |
| Acceptance Rate | `SUM([Accepted]) / COUNTD([ID])` (format as percentage, 1 decimal) |
| Cost | `SUM([Z_CostContact])` |
| Revenue | `SUM([Accepted] * [Z_Revenue])` |
| Net Profit | `[Revenue] - [Cost]` |
| ROI | `([Revenue] - [Cost]) / [Cost]` (percentage, 1 decimal) |
| Break-even Rate | `AVG([Z_CostContact]) / AVG([Z_Revenue])` (should show 27.3%) |
| Last Campaign Only | `[Campaign Label] = 'Last'` |
| Last Response Rate | `SUM(IF [Campaign Label] = 'Last' THEN [Accepted] END) / COUNTD(IF [Campaign Label] = 'Last' THEN [ID] END)` |
| Last Responders | `SUM(IF [Campaign Label] = 'Last' THEN [Accepted] END)` |
| ROI Last Campaign | `(SUM(IF [Campaign Label] = 'Last' THEN [Accepted] * [Z_Revenue] END) - SUM(IF [Campaign Label] = 'Last' THEN [Z_CostContact] END)) / SUM(IF [Campaign Label] = 'Last' THEN [Z_CostContact] END)` |
| Catalog Share | `SUM(IF [Campaign Label] = 'Last' THEN [NumCatalogPurchases] END) / SUM(IF [Campaign Label] = 'Last' THEN [TotalPurchases] END)` |
| Web Share | same pattern with `[NumWebPurchases]` |
| Store Share | same pattern with `[NumStorePurchases]` |

Why the `IF ... = 'Last'` pattern: pivoting repeats each customer six times, so any customer-level number (spend, purchases) must be restricted to one of the six rows or it is counted six times.

Create a **parameter** `Contact Scope` (String, list): `All customers`, `Top 2 deciles by score`, `Champions (RFM)`. Then a calculated field:

`In Scope` = `CASE [Contact Scope] WHEN 'All customers' THEN TRUE WHEN 'Top 2 deciles by score' THEN [score_decile] <= 2 WHEN 'Champions (RFM)' THEN [RFM_Segment] = 'Champions' END`

Right-click `Contact Scope` > **Show Parameter**. Put `In Scope` on **Filters** and select True. This makes the ROI sheet answer "what if only this group had been contacted".

## 3. Sheets (15 min)

Name each sheet exactly as below.

1. **KPI Customers**: drag `Customers` to Text. Filter `Campaign Label` = Last (otherwise it still shows 2,236, which is fine). Show `Last Response Rate`, `ROI Last Campaign` and `Break-even Rate` as three more text sheets, or one sheet with Measure Names filtered to those.
2. **Acceptance by Campaign**: Columns `Campaign Label` (sort Cmp1 to Cmp5, Last manually), Rows `Acceptance Rate`. Bar. Labels on. Add a **reference line** on the axis: constant 0.2727, label "break-even 27.3%", dashed grey.
3. **ROI by Campaign**: Columns `Campaign Label`, Rows `ROI`. Put `In Scope` on Filters (True) and show the parameter. Colour: single blue; add a zero reference line.
4. **Segment Response (K-means)**: Rows `KMeans_Segment`, Columns `Last Response Rate`. Sort descending. Add `Customers` to Tooltip.
5. **Segment Response (RFM)**: same with `RFM_Segment`.
6. **Segment Profile**: Rows `KMeans_Segment`. Columns Measure Names; Measure Values: `AVG(Income)`, `AVG(TotalSpend)`, `AVG(Children)`, `AVG(NumDealsPurchases)`. Careful: after the pivot, wrap each in a `Last Campaign Only` filter (put `Last Campaign Only` on Filters, True) so each customer counts once. Show as text table.
7. **Channel Mix**: Rows `KMeans_Segment`, Columns Measure Values = `Store Share`, `Web Share`, `Catalog Share`. Use stacked bars (Analysis > Stacked Marks > On) and Measure Names on Color.
8. **Lift by Decile**: Filter `Last Campaign Only` = True. Columns `score_decile` (as Dimension, discrete), Rows `Last Response Rate`. Bar, with a 0.2727 reference line.

Colours (colour-blind safe): blue `#257de0`, orange `#f47230`, aqua `#00b894`, yellow `#f2a600`. Use one hue per measure, not per bar rank. Edit via **Color > Edit Colors**.

## 4. Dashboard (8 min)

1. **New Dashboard**, size **Fixed, 1200 x 900** (Automatic breaks layouts on Public).
2. Layout, top to bottom with horizontal containers:
   - Row 1 (height 90): title text "Marketing campaign ROI and segmentation" and the KPI sheets side by side.
   - Row 2: `Acceptance by Campaign` | `ROI by Campaign` (with the `Contact Scope` parameter control under it).
   - Row 3: `Segment Response (K-means)` | `Segment Response (RFM)`.
   - Row 4: `Segment Profile` | `Channel Mix`.
   - Row 5: `Lift by Decile`.
   - Footer text box: "ROI uses the dataset's constants: cost 3 per contact, revenue 11 per acceptance. Not real business figures. Data: Kaggle, Customer Personality Analysis (CC0 as listed; verify)."
3. **Filters**: on `Segment Response (K-means)` click the funnel icon on the sheet > **Use as Filter**. Add a quick filter for `Education` and `Income_Band` from any sheet (right-click field > Show Filter), then set each to **Apply to Worksheets > Selected Worksheets** and tick all eight sheets.
4. **Actions** (Dashboard > Actions > Add Action > Filter): Source `Segment Response (K-means)`, Target `Channel Mix`, `Segment Profile`, `Lift by Decile`; Run on Select; clearing shows all values.
5. Add a **tooltip** on the ROI sheet that shows `Customers`, `Acceptances`, `Cost`, `Revenue`.

## 5. Publish to Tableau Public (4 min)

1. **File > Save to Tableau Public As...**, sign in, name it "Marketing Campaign ROI and Segmentation".
2. The browser opens the published view. Check the dashboard loads, the parameter works and filters apply.
3. Click **Share** and copy the link into the README. Tableau Public workbooks are public: no private data (this dataset is public).

## 6. Checklist of expected numbers

Use these to check your build. Unfiltered unless stated.

| Check | Expected |
|---|---|
| Rows before / after pivot | 2,236 / 13,416 |
| Distinct customers | 2,236 |
| Acceptance rate Cmp1 to Cmp5, Last | 6.4%, 1.3%, 7.3%, 7.5%, 7.2%, 14.9% |
| Acceptances Cmp1 to Cmp5, Last | 144, 30, 163, 167, 162, 334 |
| ROI Cmp1 to Cmp5, Last (all customers) | -76.4%, -95.1%, -73.3%, -72.6%, -73.4%, -45.2% |
| Cost / revenue / net, last campaign | 6,708 / 3,674 / -3,034 |
| Break-even rate | 27.3% |
| Scope = Champions (RFM), ROI Last | +0.1% (531 customers, 145 responders) |
| Scope = Top 2 deciles, ROI Last | +80.9% (448 customers, 221 responders, 49.3%) |
| K-means segment sizes | Budget Families 921, Steady Mid-Spenders 565, Affluent Big Spenders 483, Deal Seekers 267 |
| K-means last response | Affluent 29.6%, Deal Seekers 20.2%, Steady 10.4%, Budget 8.5% |
| RFM segment sizes | Recent Light Buyers 587, Dormant Low-Value 568, At-Risk Big Spenders 550, Champions 531 |
| RFM last response | Champions 27.3%, At-Risk 14.6%, Recent Light 14.3%, Dormant 4.4% |
| Catalog share of purchases | Affluent 32.4%, Steady 19.0%, Deal Seekers 16.8%, Budget 7.8% |
| Store share of purchases | Budget 56.7%, Steady 45.8%, Affluent 42.6%, Deal Seekers 42.6% |
| Top decile response | 71.4% (224 customers) |
| `Target_Flag` counts | Contact 448, Do not contact 1,788 |

Note: the score deciles are cross-validated model scores computed in the notebook (`propensity_score`), so Tableau shows them as given. It does not refit the model.

If a number is off by a factor of 6, a customer-level measure is counting the pivoted rows. Add the `Last Campaign Only` filter.
