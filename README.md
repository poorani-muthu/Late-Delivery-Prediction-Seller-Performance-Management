<!-- olist-decision-start -->
# Olist | Late delivery prediction and seller performance

[![Dashboard](https://img.shields.io/badge/View%20Interactive%20Dashboard-00796B?style=for-the-badge)](https://poorani-muthu.github.io/Late-Delivery-Prediction-Seller-Performance-Management/)

**Where should a marketplace focus limited delivery support?** São Paulo had the most late deliveries, but Rio de Janeiro had 871 deliveries more than seven days late compared with São Paulo’s 555. The two states call for different responses. Allocate follow-up staff by volume and prioritise Rio for a review of severe delays.

[Read the seven-page brief](powerbi/decision/Decision-Brief.pdf) · [Download the Power BI report](powerbi/decision/Olist-Delivery.pbix) · [Explore the editable project](powerbi/decision/Olist.pbip) · [See the analysis](cases/olist_delivery/README.md)

![Brazilian state priorities by delay volume and severity](powerbi/decision/previews/01.png)

## Seven decisions in Power BI

| Report page | Finding and proposed action |
|---|---|

| [State priorities](powerbi/decision/previews/01.png) | 6,534 of 96,470 dated deliveries arrived late. Compare state volume with the count more than a week late before allocating staff. |
| [City priorities](powerbi/decision/previews/02.png) | Rio city recorded 706 late orders against São Paulo’s 715 despite fewer than half as many deliveries. Investigate local dispatch and promise lengths. |
| [Shipping routes](powerbi/decision/previews/03.png) | SP to RJ recorded 1,147 late deliveries out of 8,048 (14.25%). Compare with 4.70% within SP and examine handoff scans. |
| [Customer experience](powerbi/decision/previews/04.png) | Among rated orders, one- and two-star reviews rose from 32.13% at 1–3 days late to 67.68% at 4–7 days. Pilot an update before day four. |
| [Recovery](powerbi/decision/previews/05.png) | On 15 August 2018, route 113 recent cases to carrier tracing and 31 to seller checks. Reconcile 1,627 older records separately. |
| [Seller review](powerbi/decision/previews/06.png) | 80 of 589 eligible sellers crossed the Wilson screening threshold. Investigate destination mix before attributing responsibility. |
| [Review capacity](powerbi/decision/previews/07.png) | With 2,434 review slots, the model identified 251 late orders versus 199 for the shortest-promise rule. The rule led by 38 in August. Test both on later purchases before rollout. |

## Methods and limits

The [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) contains 99,441 orders. The original project uses DuckDB. The [standalone case](cases/olist_delivery/run.py) uses Python, SQLite and scikit-learn to evaluate 24,856 scored purchases from 1 May through 22 August 2018. Each day’s 10% review limit rounds down. The 26.13% gain measures additional late orders identified. A controlled intervention would be needed to estimate delays prevented or savings.

The Power BI report uses a historical snapshot with masked merchant and case labels. Locations are approximate. Seller state represents a possible origin. The PDF and PNGs are independently rendered summaries. [Report definitions and filter tests](powerbi/decision/README.md) · [SQL](cases/olist_delivery/delivery_case/analysis.sql) · [Metric definitions](cases/olist_delivery/METRICS.md)

---

<!-- olist-decision-end -->

# Marketplace Delivery Intelligence — Late Delivery Prediction & Seller Performance Management(Olist)

An analyst's daily, weekly and monthly routine on the public Olist Brazilian e-commerce data.

## Run
1. Python 3.10+, then `pip install -r requirements.txt`
2. Put the eight Olist CSVs in `data/raw/` (original file names)
3. `python run_pipeline.py`
4. Optional: `python src/spark_etl.py` (needs `pip install pyspark` and Java)

## Routine
| When | Command or file | Decision it supports |
|---|---|---|
| Daily | `python src/daily_report.py --date 2018-08-15` | Which overdue orders to chase |
| Weekly | `outputs/seller_review.csv` | Which sellers to escalate |
| Weekly | `outputs/forecast_next_28_days.csv` | Expected order volume |
| Monthly | `outputs/olist_dashboard.xlsx` | Sales, delivery and customer review |
| Ad hoc | `outputs/cost_benefit.xlsx` | Whether an intervention pays |

## Limits
- Historical data replayed by date; it is not a live feed.
- Airflow DAG: task graph loads; not run under a scheduler.
- Power BI / Tableau: data export, DAX and Power Query provided; build the report yourself.
- Cost-benefit inputs marked ASSUMPTION are placeholders.

## Pivot dashboard
`python run_dashboard.py` runs CSVs -> DuckDB -> quality gate -> `outputs/revenue_dashboard.xlsx`.
- SQL: `sql/05_dashboard.sql` (one row per delivered item, Jan-Aug 2018)
- Python: `src/pivot_dashboard.py` (4 pivot tables, 2 averages blocks, 2 charts)
- Charts are regular Excel charts that read the pivot cells, not PivotCharts.
- Pivot tables were checked in LibreOffice, not in Microsoft Excel.
