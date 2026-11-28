# Marketing Campaign ROI and Customer Segmentation

**Personal portfolio project using public data.**

Which customers should a retailer contact in the next campaign, and does contacting everyone pay off? Using six past campaigns for 2,236 customers, I measure acceptance and ROI, segment customers two ways (RFM in SQL, K-means in Python), test whether response differs by segment, and rank customers with a logistic regression to build a targeting list.

Tools: SQL (DuckDB, ANSI-style), Python (pandas, scikit-learn, statsmodels, scipy), Plotly, Tableau-ready extract.

![Dashboard overview](images/dashboard_overview.png)

## Important caveat on ROI

ROI uses the **dataset's own constants**: `Z_CostContact = 3` per contact and `Z_Revenue = 11` per acceptance. This is a convention built into the file, not real business figures. Break-even acceptance is 3 / 11 = **27.3%**. The data does not say who was contacted in each campaign, so I assume everyone was contacted in every campaign. Read ROI as a way to compare options, not as a forecast of profit.

## Data

- Source: *Customer Personality Analysis*, Kaggle (Akash Patel): https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis
- Licence: CC0 (as listed on Kaggle; verify). TODO: confirm the licence on the Kaggle page, which was not reachable when this was built.
- Mirror used by the download script: https://github.com/AhmedYousriSobhi/customer_segmentation
- 2,240 rows, 29 columns, tab-separated. Code is MIT licensed; the data keeps its own licence.

Cleaning (`scripts/02_clean.py`): 3 customers with birth year before 1920 dropped; 1 income of 666,666 dropped as a placeholder; 24 missing incomes (1%) filled with the median (51,371) and flagged, because those customers still have valid campaign and spend data; 7 incomes above the IQR fence flagged and kept; marital oddities (Alone, Absurd, YOLO) merged into Single; "2n Cycle" merged into Master. Final: 2,236 customers.

## Key findings

All numbers below come from `outputs/` and the notebook.

1. **Contacting everyone loses money in every campaign.** Acceptance was 6.4%, 1.3%, 7.3%, 7.5%, 7.2% for campaigns 1 to 5 and 14.9% for the last one, against a 27.3% break-even. ROI ranged from -95% (campaign 2) to -45% (last campaign).
2. **Two ways of segmenting agree.** RFM Champions (531 customers) responded at 27.3% and Dormant Low-Value (568) at 4.4%. K-means found Affluent Big Spenders (483 customers, 30% respond), Deal Seekers (267, 20%), Steady Mid-Spenders (565, 10%) and Budget Families (921, 8%).
3. **Targeting one segment helps but only just.** Contacting only Champions in the last campaign breaks even (ROI +0.1%, 145 of 334 responders). The same segment loses money in campaigns 1 to 5.
4. **Channel preference separates the groups.** Catalog is 32% of purchases for Affluent Big Spenders and 8% for Budget Families, who buy in store (57%). Deal Seekers lean on the web (41%) and make about 6 deal purchases each.
5. **The differences are not chance, and they are large.** Chi-square of response vs K-means segment: chi2 = 127, p = 2.4e-27, Cramer's V = 0.24. Top segment vs the rest: 29.6% vs 10.9%, a gap of 18.7 percentage points (95% CI 14.4 to 23.0), relative risk 2.7, Cohen's h 0.48. For RFM, Champions vs the rest: 27.3% vs 11.1% (gap 16.2 pp, CI 12.1 to 20.3). Picking Champions on one half of the data and testing on the other half gave 25.6% vs 11.6%. This is an association, not an A/B test: nobody was randomly assigned to a segment.
6. **A propensity model finds a profitable list.** Logistic regression, AUC 0.89 on a 30% holdout (5-fold out-of-fold AUC 0.88). Using cross-validated scores, the top decile (224 customers) responds at 71% (lift 4.8) and the top two deciles (448 customers) at 49% (95% CI 45 to 54), a projected ROI of +81% under the dataset convention while capturing 66% of responders. Contacting everyone gives -45%. Past campaign acceptances matter: without them holdout AUC falls to 0.83.

**Recommendation.** Contact the top two score deciles next, mainly past big spenders with a campaign history. Treat +81% as an upper bound: spend and purchase counts may include purchases triggered by the last campaign, and the model has not been tested on a new campaign.

## Limitations

- ROI constants are the dataset's, not real costs and revenue. Revenue per acceptance is flat, not tied to spend.
- Campaign dates and offers are not given, so campaign differences cannot be explained.
- Observational data. Segment differences are associations.
- Possible leakage: spend and purchases cover the same two years as the campaigns.
- One holdout campaign; the model is not validated on a later campaign.

## How to run

```bash
pip install -r requirements.txt
python scripts/01_download.py      # skips if data/raw/marketing_campaign.csv exists
python scripts/02_clean.py
python scripts/03_run_sql.py       # runs sql/*.sql on DuckDB, writes outputs/*.csv
jupyter nbconvert --execute --to notebook --inplace notebooks/analysis.ipynb
python scripts/04_build_dashboard.py   # dashboard/dashboard.html, tableau_extract.csv, images/
```

Open `dashboard/dashboard.html` in a browser. To rebuild it in Tableau Public, follow `docs/TABLEAU_GUIDE.md` with `dashboard/tableau_extract.csv`.

SQL is ANSI-style (UNION ALL instead of UNPIVOT, NTILE window functions, CREATE TABLE AS). DuckDB-specific parts live only in the Python runner (loading the table through pandas).

## Repo map

```
README.md
data/raw/            original file + licence note
data/clean/          customers_clean.csv
scripts/             01_download, 02_clean, 03_run_sql, 04_build_dashboard
sql/                 00_schema + one file per business question (01 to 07)
notebooks/analysis.ipynb   executed: K-means, tests, logistic regression, lift
outputs/             CSV/JSON results from SQL and the notebook
dashboard/           dashboard.html (Plotly), tableau_extract.csv
docs/                TABLEAU_GUIDE.md
images/              PNG charts used above
```

| SQL file | Question |
|---|---|
| 01_campaign_acceptance | Acceptance rate per campaign |
| 02_campaign_roi | ROI per campaign (dataset convention) |
| 03_rfm_segments | RFM scores and segments with NTILE |
| 04_segment_profile | Size, profile and response by RFM segment |
| 05_campaign_by_segment | Acceptance per campaign by segment |
| 06_channel_by_segment | Web, catalog, store share by segment |
| 07_targeted_roi | ROI if only one segment were contacted |

## More charts

| | |
|---|---|
| ![](images/campaign_acceptance.png) | ![](images/roi_by_campaign.png) |
| ![](images/segment_response.png) | ![](images/channel_mix.png) |
| ![](images/lift_deciles.png) | ![](images/roi_by_decile.png) |

## Attribution

Dataset: Akash Patel, *Customer Personality Analysis*, Kaggle. Code: MIT, Copyright (c) 2026 Koneja Sultana.
