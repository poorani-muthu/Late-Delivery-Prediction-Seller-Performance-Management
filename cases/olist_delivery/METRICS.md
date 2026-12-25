## Delivery reliability case

|Measure|Definition and boundary|Proposed owner|
|---|---|---|
|Late share|Delivered orders with arrival day after promise day divided by delivered orders with both dates. Full period for Reviews and through 15 August 2018 for Delivery.|Service quality|
|Poor share|Latest score of 1 or 2 divided by reviewed orders within the group. Latest by review answer timestamp then ID.|Customer experience|
|Recent overdue|At end of 15 August 2018, purchased, promised 1–14 days earlier, no arrival by cutoff, excluding final canceled or unavailable statuses. Older records go to Audit.|Operations|
|Open BRL|Known item prices summed once per open order. Freight excluded. Missing values reported separately. Actual loss unknown.|Operations|
|Review sellers|Lower endpoint of a 95% Wilson interval exceeds the pooled single-seller late rate. At least 30 eligible single-seller deliveries through cutoff.|Seller performance|
|Expected rate|Mean of destination-state late rates weighted by the seller's order distribution. Descriptive only.|Seller performance|
|Daily slots|Floor of daily scored purchases times capacity. Evaluation covers 1 May through 22 August 2018 inclusive, with observed deliveries only.|Analytics|
|Precision and recall|Total selected late outcomes divided by total slots and by all scored late outcomes respectively.|Analytics|
|Random lift|Model hits divided by the sum of daily slots times daily late share.|Analytics|
|Relative gain|Difference in model and shortest-promise hits divided by shortest-promise hits.|Analytics|
