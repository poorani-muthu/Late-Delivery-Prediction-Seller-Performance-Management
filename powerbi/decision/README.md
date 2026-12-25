# Olist | Delivery decisions across Brazil

Where would an operations team send help first? São Paulo recorded 1,820 late deliveries. Rio de Janeiro recorded fewer late deliveries but more than a week of delay on 871 orders, compared with 555 in São Paulo. A volume ranking alone would miss the difference.

![State priorities](previews/01.png)

## Open this project

Extract the whole folder to a short local path. Open Olist.pbip in Power BI Desktop and choose Home → Refresh. All tables use self-contained Power Query literal rows, as in the working v3 project. This is a historical snapshot. Refresh does not retrieve new purchases. Select File → Save As to create a PBIX after testing. Keep the previous working copy until the new report reopens successfully.

## Decisions and acceptance tests

Use a blank area to clear chart selections. Clear dropdown filters between tests. Filters are local to each page. The bottom strips are fixed reference findings for the baseline population. Charts and KPI cards respond to selection. The two merchant headline counts on page 6 remain fixed.

|Page and preview|Decision|Test in Desktop|
|---|---|---|
|[01 State priorities](previews/01.png)|Assign capacity using count and severity.|Select Rio de Janeiro. Check 12,350 deliveries, 1,495 late, 12.11% late and 871 over seven days late. Clear this, then select Northeast and expect 9,044 deliveries and 1,150 late.|
|[02 City priorities](previews/02.png)|Plan a city-level investigation.|Choose Salvador / BA. Check 174 late out of 1,188. Clear filters for 134 city and state pairs with at least 100 eligible orders each.|
|[03 Shipping routes](previews/03.png)|Compare quoted time and handoff performance across state pairs.|Choose SP as seller state and RJ as customer state. Expect 8,048 orders, 1,147 late and 14.25%. The reverse direction is a different route.|
|[04 Customer experience](previews/04.png)|Choose when to pilot proactive updates.|With all destinations selected, check 32.13% poor reviews at 1–3 days late and 67.68% at 4–7 days.|
|[05 Recovery](previews/05.png)|Assign cases to follow-up teams.|Recent should show 144 cases, 113 carrier traces and 31 seller checks. SP alone gives 74. Clear SP, switch to Audit for 1,627 and restore Recent.|
|[06 Seller review](previews/06.png)|Prioritise merchants for investigation.|Selecting Review filters the merchant detail to 80. The overall trend uses 92,024 deliveries. Clear the flag when finished.|
|[07 Review capacity](previews/07.png)|Compare scoring with the shortest-promise rule.|At 10%, expect 251 vs 199 hits. Select 2018-08 for 86 vs 124. Clear month and day. Restore 10%.|

## Interpretation

- Eligibility uses delivered orders with both arrival and promised dates. A same-day arrival is on time. Severe means 8 or more calendar days late. Average days late is conditional on lateness. Item values are BRL excluding freight. They do not measure losses.
- Markets aggregates by purchase month and destination. Gap pp compares each state’s late rate with all Brazil for the selected purchase period. Points in the offline scatter plot use median latitude and longitude across postal prefixes after coordinate bounds checks. These are location proxies, not boundaries, customer addresses or GPS traces. The PDF adds a postal density background. Compare volumes because small denominators can produce volatile rates.
- Cities uses the dataset's city text with state, grouped across time. The 100-order filter is a display choice. These 134 markets cover 64,131 deliveries. City poor share covers all rated orders in the city.
- Routes uses 95,195 single-seller orders. Seller registration state approximates origin. A pair represents a direction, not a measured path, carrier or warehouse. The volume filter applies to each route. Validate scans, item mix and promise lengths before renegotiating service levels.
- Reviews use the latest score per order and exclude missing ratings. The observed pattern cannot establish that outreach prevents poor ratings. A pilot could randomise three-day-overdue orders to an update or normal handling, then measure contact volume, complaints, response rates and ratings.
- Recovery is an end-of-day reconstruction for 15 August 2018. Final canceled and unavailable cases were excluded using hindsight. Handoffs determine initial routing. Older cases may be stale. Merchant and case IDs are masked.
- Seller screening uses a minimum of 30 completed single-seller orders through 15 August. Review requires the 95% Wilson lower endpoint above the pooled single-seller rate. Watch requires the raw rate above the pool only. A positive mix gap means more late deliveries than expected for the destination-state mix, without identifying fault.
- Prediction uses a held-out purchase window from 1 May through 22 August 2018. Only eventually delivered orders with labels are included. Each daily budget rounds down. Random expectation sums slots multiplied by the daily late rate. Recall divides hits by all late outcomes. Precision divides hits by slots. Identification does not measure delays prevented.

## Files and source

The previews are independently rendered data summaries for GitHub, not Desktop screenshots. The project uses independent tables for different analysis populations. The original rating summaries remain available in the model. Table contents, field references and layout bounds were checked outside Desktop. Test refresh and visual rendering locally before publication.

Source data by Olist, [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Derived tables include geographic aggregates, masked case details and seller metrics. Retain attribution and review the source terms before redistribution.
