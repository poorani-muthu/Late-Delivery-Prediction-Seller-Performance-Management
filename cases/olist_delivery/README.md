# Olist delivery reliability | Which orders should operations review first?

**Recommendation.** Route the 144 recent exceptions by handoff status. Audit the older records for missing closure information. Pilot the risk ranking alongside a simple promise rule and check monthly performance before switching policies.

[Olist source data](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [SQL](delivery_case/analysis.sql) · [Features and training](run.py) · [Monthly comparison](delivery_case/results/Monthly.csv) · [Validation](verify.py)

## Why prioritise delivery reliability?

Of 99,441 unique orders, 96,470 were marked delivered with both dates. Of those, 6,534 arrived after their promised calendar day (6.77%). Using the latest review by answer timestamp, 3,983 of 6,381 reviewed late orders received one or two stars (62.4%), compared with 8,289 of 89,443 reviewed on-time orders (9.3%). The 53.2 percentage point gap is an association. Products, routes and response behaviour could affect it.

## Recover overdue orders • 15 August 2018, end of day

| Days overdue | Carrier trace | Seller check | Total | Known item value, BRL |
|---|---:|---:|---:|---:|
| 1–3 | 50 | 15 | 65 | 8,279.05 |
| 4–7 | 40 | 11 | 51 | 7,609.97 |
| 8–14 | 23 | 5 | 28 | 4,329.37 |
| **1–14** | **113** | **31** | **144** | **20,218.39** |
| 15+ | 1,039 | 588 | 1,627 | 258,429.59 |

The replay includes purchases with a promise before the snapshot and no delivery by that day. A carrier scan by the cutoff routes an order to carrier tracing. Missing scans trigger seller checks. Final canceled or unavailable statuses exclude 1,120 further candidates. Actual status at the time is uncertain. Item value excludes freight and eight older cases lack amounts. No financial loss is inferred.

Only 19 older cases have a later recorded arrival. Another eight were marked delivered without an arrival timestamp. Reconcile missing timestamps and stale statuses before initiating outreach. Later arrivals were used only for this retrospective audit.

## Screen for recurring seller issues

Of 92,024 dated deliveries by snapshot, 90,822 involved one seller. Among sellers with at least 30 such orders, 80 of 589 had a 95% Wilson lower bound above the single-seller pooled late rate. Compare each seller’s observed rate with its destination-state mix before investigating scans and routes. These flags cannot establish fault.

## Prevent delays | Equal daily capacity

Trained a gradient-boosting classifier on 68,318 outcomes delivered before 1 May 2018. Tested on 24,856 purchases from 1 May to 22 August 2018 with known delivery outcomes, including 1,112 late arrivals. Features include order details, promise length, location, calendar and seller history from deliveries strictly before purchase. The highest-price item determines the primary seller, with item sequence breaking ties.

| Daily budget | Slots | Model hits | Shortest promise | Random expectation | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| 5% | 1,189 | 141 | 111 | 53.39 | 11.86% | 12.68% |
| 10% | 2,434 | 251 | 199 | 109.12 | 10.31% | 22.57% |
| 20% | 4,918 | 436 | 343 | 220.34 | 8.87% | 39.21% |

Capacity rounds down daily. Each method gets the same slots. Random expectation sums each day’s slots multiplied by its late rate. A hit means a selected purchase subsequently arrived late. ROC AUC was 0.724 and average precision was 0.108.

**10% decision.** The model identified 52 additional late orders (+26.1% versus the rule, 2.30× random expectation). Monthly model versus rule counts were 94 versus 37 in May, 19 versus 9 in June, 52 versus 29 in July and 86 versus 124 on 1–22 August. Check changes in destination mix, promise lengths and data completeness. August is partial and the evaluation excludes undelivered orders. Future bookings may differ.

**Next test.** Run both rankings on all new purchases without intervening. After outcomes mature, compare week by week. If stable, randomise extra follow-up versus usual handling among flagged orders. Measure late deliveries, cancellations, complaints and cost per contact. No intervention or measured savings are claimed.

## Reproduce

This standalone version rebuilds the inputs from Kaggle using pandas, scikit-learn and SQLite. It independently implements the analysis and does not require the original DuckDB project. Model settings and feature handling may differ from the original repository.

1. Extract the Kaggle CSVs directly into raw/ beside run.py. Use Python 3.11 or 3.12 in a virtual environment.
2. Run the commands below from the package root. The final step adds commentary specific to this archive and snapshot. Change it before using a different dataset.
3. Open delivery_case/results/dashboard.html locally. The page defaults to 1–14 days. Clear the age filter to reconcile all 1,771 records. The seller panel covers the snapshot, while the prevention panel uses the purchase holdout.
4. For Power BI Desktop use the included Load.pq and Measures.dax. Set FolderPath to delivery_case/results. Create separate Recovery, Sellers, Delivery and PolicyDay queries. Also load Reviews.csv as Reviews. Use one capacity at a time. Filter Recovery to days_overdue <= 14 for the recent page. Use a separate 15+ audit view.

```sh
python -m pip install -r requirements.txt
python run.py
python verify.py
python delivery_case/check_policy.py
python reporting.py
```

Keep raw CSVs, row-level exports and the embedded dashboard local. Publish the aggregate brief, source code and Monthly.csv.
