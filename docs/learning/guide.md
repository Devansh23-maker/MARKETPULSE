# Learn the project

## Pandas joins

Pehle har child table ko order_id par group karo. Phir orders se left join karo. Agar teen items, do payments aur do reviews ko seedha jodoge, ek order ki baarah rows banengi. Isliye price baar-baar jud jayega.

Group item prices, payments and reviews independently at order grain. The build function in src/analysis.py accepts four frames, converts amounts to cents and returns one record per original order. validate='1:1' protects both sides. min_count=1 preserves all-missing sums. Exercise: use tests/test_core.py to reproduce BRL 6.06 of items and BRL 9.06 paid. Explain why a distinct sum fails when two real items have equal prices.

## Dates and grouping

Promise ke din raat ko delivery aaye toh late mat gino. Pehle dono dates ko calendar day par lao. Jahan delivery ka time missing hai, us order ko eligible group se alag rakho.

Normalize local timestamps to dates before subtracting. Group eligible records by purchase month and state. Recompute the rate from late and eligible counts. Exercise: compare the simple average of state rates with the national rate. Identify how São Paulo affects the difference.

## Independent reproduction

SQL ke result ko dobara group karna independent check nahi hai. Original CSV se price aur dates dobara nikalo. Regional totals bhi milao, kyunki national sum sahi reh sakta hai jab states galat hon.

src/audit.py reconstructs order status, addresses, values and dates using CSV records, dictionaries and Decimal. Compare the results with the vectorized pandas approach. Exercise: swap two state assignments in an in-memory copy and identify which checks fail.

## Decision logic

Volume list me zyada incidents wale sellers pehle aate hain. Weighted list me peer gap aur severity bhi judte hain. Dono ka goal alag hai. Chhote sample ko alag dekho.

The volume list maximizes observed incidents within a fixed capacity and eligibility pool. Composite ranking adds other dimensions. Compare overlap at 10 and 25. Explain why correlated inputs may overweight scale. Recalculate one priority from its five p_ columns.

## Excel exercises

1. On Scenarios, set a 15% target and confirm zero required reduction. Clear the target and explain the blank. Set 2% and reconcile 4,604.6 expected orders before rounding to an operational count.
2. Filter the Pareto PivotTable to RJ. Check 12,350 eligible deliveries. Reset the slicer and check 96,470.
3. Compare the top 25 by rank with the first 25 by late count. Retrieve one ID in Seller Lookup, read its confidence limits and articulate a diagnostic action.

## Walkthrough scripts

**30 seconds.** A marketplace team can review 25 sellers. I preserved one order per purchase, checked the money in three independent calculations and compared volume with a five-component score. Volume covered more past incidents. I would use it for the first pass and use the peer gaps to investigate uncommon patterns.

**Two minutes.** Begin with the 30-second story. Spend 30 seconds drawing the fan-out example and the independent child aggregations. Spend 30 seconds on same-day delivery and missing dates. Finish with 27.46% versus 14.68% incident coverage. State that ranking on observed history does not demonstrate future impact.

**Five minutes.** Use the first two minutes above. Show the monthly trend for a minute, contrasting sparse final months with the analysis window. For one minute filter RJ in Excel and explain denominators. In the final minute change a capacity, inspect the top seller and explain why Wilson limits and peer matching cannot identify blame.

**Fifteen minutes.** Give the five-minute demo. Spend two minutes on acquisition chronology and 90-day censoring, two on ZIP consolidation and approximate distance, two on Holm correction and repeated sellers, two on the audit and transaction rollback, one on the Desktop drill-through and fixed cohort and one on conditions for a later approval-time analysis.

## Time-aware evaluation

Approval ke baad jo information mili, usko current order ki prediction mein mat daalo. Pehle wale order ka result tabhi use karo jab uski delivery ho chuki thi. July aur August ke results dekh kar threshold badalna bhi leakage hai.

In features.py, a strict as-of join attaches known outcomes to approvals. In predict.py, fold-specific pipelines estimate medians and encode categories. The saved model and threshold precede holdout scoring. In operations.py, the allocator only receives approval-time fields. Exercise — move one arrival to exactly the next approval and explain why the history count falls. Compare the 639 operational slots with 625 retrospectively eligible slots. Explain how both comparisons can be useful for different questions.

For a fifteen-minute interview, use the final minute to show why calibration improved Brier error but failed to improve the ordering. Compare July and August on the fifth page.
