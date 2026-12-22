# Interview practice

## Python

1. **Why read identifiers as strings?** Numeric decoding removes meaningful leading zeros.
2. **Why disable default NA tokens?** Literal category names can look like missing markers.
3. **What does na_values add?** It marks empty source fields as missing.
4. **Why convert prices with Decimal?** Binary floating point cannot represent many cents exactly.
5. **Why nullable Int64?** It holds integer cents and unknown values together.
6. **What does min_count=1 prevent?** An entirely unknown sum becoming zero.
7. **What does join on order_id match?** An order column to the grouped child index.
8. **Why validate one-to-one?** It catches repeated keys on either side.
9. **What does a left join preserve?** Orders that lack matching child rows.
10. **How is a child average weighted?** Each review contributes once within its order.
11. **Why sort indices before comparison?** Database extraction order is not a business key.
12. **How are float scores compared?** Allclose tolerates conversion noise and matches missing positions.
13. **How are cents compared?** Exact equality, including missing positions.
14. **How are timestamps normalized?** Convert to datetime then reset the clock to midnight.
15. **What does where do to canceled GMV?** It leaves a missing value.
16. **How can invalid dates be caught?** Use errors=raise during reconstruction.
17. **Why separate parsing from profiling?** Profiling counts bad inputs before strict conversion.
18. **Why use transform for peer counts?** It broadcasts group totals back to order rows.
19. **How are own observations removed?** Subtract seller-specific counts and incidents from the cell.
20. **What does dropna=False preserve?** Leads without a known origin form a visible group.
21. **How does rank handle ties?** Average assigns tied records their shared midrank.
22. **Why keep seller_id after grouping?** It is the stable key for lookup and tie-breaking.
23. **How are quarters derived?** Convert purchase months to quarterly periods.
24. **Why use a seeded random generator?** Bootstrap samples can be reproduced.
25. **Why stabilize order before resampling?** The seed fixes positions, not which record occupies each position.
26. **What does a CSV iterator save?** It avoids materializing the full source as a second frame.
27. **How can you inspect extreme baskets?** Compare the upper percentiles and maximum with the median.
28. **How is coverage loss measured?** Compare eligible or known counts with the parent count.
29. **Why isolate plotting in a function?** Batch runs can save consistent figures without notebook state.
30. **How can an analyst check alternate weights?** Apply rank to the same seller frame and compare the top sets.

## SQL

31. **Why use text staging?** Keep source representations until typed conversion.
32. **Why check the COPY header?** Column reordering could assign plausible but incorrect values.
33. **How is a BOM handled?** Skip the UTF-8 signature before validating field names.
34. **Why use numeric for BRL?** It supports exact decimal sums.
35. **Why check original precision?** Casting to scale two can silently round.
36. **What defines an item key?** Order ID plus item sequence.
37. **What defines a payment key?** Order ID plus payment sequence.
38. **Why avoid review_id alone?** An identifier can appear against different orders.
39. **What is the order fact key?** A unique order_id.
40. **What is the seller-order fact key?** One seller within an order.
41. **How does raw fan-out occur?** Each child row pairs with each row in the other children.
42. **Why avoid SUM DISTINCT on money?** Legitimate equal prices would collapse.
43. **Why use a left join for reviews?** An unreviewed order still belongs to the population.
44. **When does a WHERE clause break that join?** A condition requiring a child field excludes unmatched orders.
45. **How can FILTER avoid extra joins?** Compute conditional measures inside one grouped scan.
46. **How does count(delay) work?** Only non-null differences enter eligibility.
47. **How is an exact promise-day arrival classified?** Date subtraction yields zero.
48. **How is a missing denominator represented?** NULLIF returns null for zero.
49. **What does date_trunc provide?** The purchase month shared by all orders in that month.
50. **How does lag support growth?** Retrieve prior GMV after grouping.
51. **Why check consecutive months?** The prior observed row might skip a month.
52. **How do prefix sums compute working days?** Subtract cumulative closures at the window boundaries.
53. **How is overlapping closure counted?** The weekend OR holiday indicator contributes at most one.
54. **Why use percentile_cont?** It interpolates between adjacent sorted durations.
55. **Why filter negative spans?** A reversed event sequence cannot measure elapsed service time.
56. **What does array_agg ordering determine?** The latest review or first purchase event.
57. **How are tied timestamps resolved?** A stable secondary identifier defines the order.
58. **Why group product value before joining payments?** It prevents multiplication by settlement count.
59. **How does a single-seller check work?** Require one distinct seller and no missing seller rows.
60. **What is a conformed dimension?** One shared entity definition used across compatible facts.
61. **Why materialize the order fact?** It avoids rebuilding four joins for every dashboard export.
62. **Why refresh geography first?** The order view depends on the current representative coordinates.
63. **What protects readers during a failed reload?** The database transaction rolls back uncommitted replacements.
64. **Why use an advisory lock?** Cooperating loaders cannot replace staging simultaneously.
65. **Which index protects the order grain?** A unique B-tree on order_id.
66. **What distinguishes plan estimates from results?** EXPLAIN ANALYZE executes the query and reports actual rows.
67. **What does a buffer hit mean?** The requested page was already in shared buffers.
68. **Why keep the before plan separately?** A later rerun may already have the index.
69. **What does a lead anti-join identify?** Closed deals with no corresponding lead.
70. **How can one test seller item conservation?** Compare attributed source rows with summed seller-order units.

## Statistics

71. **What is the main delivery unit?** One observed eligible delivery per order.
72. **Why use two-sided comparisons?** Both higher and lower outcomes matter.
73. **What is the family size?** Six planned contrasts.
74. **Why adjust p-values?** Multiple comparisons increase the chance of a false positive.
75. **How does Holm order tests?** It evaluates ordered p-values from smallest to largest.
76. **Why use Welch instead of pooled variance?** Group sizes and variances may differ.
77. **How does averaging a binary indicator help?** Its mean equals the observed proportion.
78. **How do percentage points differ from percent change?** Points subtract rates, relative change divides by the baseline.
79. **What does Spearman measure?** Monotonic association between ranks.
80. **Why resample distance and freight together?** Breaking pairs removes their observed association.
81. **What does a wide Wilson interval signal?** Limited precision around a seller rate.
82. **Why avoid a Wald interval near zero?** It can collapse or extend outside valid probability limits.
83. **What is review selection bias?** Respondents may differ from nonrespondents.
84. **Why repeat the test with latest reviews?** Multiple responses can alter the order summary.
85. **What is seller clustering?** Orders from one seller may share operational shocks.
86. **Why label results exploratory?** Order-level uncertainty does not fully handle dependence.
87. **What is practical significance?** An effect large enough to change a decision.
88. **Which holiday result merits caution?** The interval spans zero and the effect is below the proposed threshold.
89. **What can confound interstate comparisons?** Distance, product mix and promise length.
90. **What does right censoring mean here?** Later orders have insufficient time to exhibit repeats.
91. **Why use first observed purchase?** The data cannot establish a lifetime first purchase.
92. **How can rank stability hide operational change?** A few swaps near the cutoff change the chosen set.
93. **What does p-value underflow mean?** Finite-precision software cannot display the tiny tail probability.
94. **Why keep genuine outliers?** Removing them can erase severe operational events.
95. **Why avoid interpreting association as prevention?** No intervention or counterfactual was observed.

## Power BI

96. **What stores the report layout?** The PBIR definition directory.
97. **What stores the semantic model?** The local model.bim file.
98. **What does ExportRoot control?** The folder from which M reads local CSVs.
99. **Why use an explicit numeric locale?** The exports use decimal points regardless of device locale.
100. **Why convert empty text to null?** Typed numeric columns need missing values to remain unknown.
101. **What filters order months?** The Months dimension.
102. **What filters customer destinations?** The Regions dimension.
103. **How is seller filtering shared?** Sellers connects to both orders and the queue.
104. **Why single-direction links?** They avoid ambiguous filter propagation.
105. **Why avoid fact-to-fact joins?** Repeated keys on both sides can inflate results.
106. **Why use DISTINCTCOUNT for customers?** A buyer may appear in several orders.
107. **What does DIVIDE return for zero denominator?** Blank without an alternate value.
108. **Why count delay instead of orders?** Only observed delivery differences are eligible.
109. **Why use KEEPFILTERS?** Intersect a condition with the current selection.
110. **What does a card summarize?** One measure within current filter context.
111. **Why separate lead conversion?** Its cohort is first contact, independent of purchase month.
112. **Why keep stages disconnected?** The exported stage rows are full-history summaries.
113. **Why label the queue fixed?** A region filter must not imply percentile recalculation.
114. **What does an empty state explain?** No eligible records match that selection.
115. **What should a reset control restore?** Documented defaults for every page slicer.
116. **How should seller drill-through work?** Pass the selected seller key to a detail view.
117. **Which tooltip helps rate interpretation?** Eligible count, peer coverage and interval.
118. **How should mixed categories be tested?** Allocate item value once and count distinct selected orders.
119. **Why test RJ separately?** It checks destination propagation beyond a correct grand total.
120. **What proves native acceptance?** A successful refresh, interaction checks and matched exported totals.

## Business

121. **What decision does the queue support?** Choosing sellers for limited investigations.
122. **Why prioritize volume first?** It captured more past incidents at the tested capacity.
123. **When is a peer gap useful?** It highlights unusual outcomes after coarse mix adjustment.
124. **Why separate low-evidence sellers?** Sparse rates are unstable.
125. **What is exposed value?** Known prices attached to late deliveries.
126. **Can exposure be called loss?** No refund or counterfactual loss was measured.
127. **Why separate freight from GMV?** Product prices and delivery charges answer different questions.
128. **Why distinguish payment from product value?** Payments can include freight and multiple tenders.
129. **Why exclude missing seller cancellations from scores?** Attribution would be speculative.
130. **What makes RJ worth examining?** Its late rate exceeds São Paulo's despite smaller volume.
131. **Why examine São Paulo too?** A low rate on a large base still yields many incidents.
132. **Which categories carry the most late value?** Health and beauty, then watches and gifts.
133. **Why split severe delay bands?** Short misses and long disruptions require different investigations.
134. **Why examine approval separately?** It precedes the seller and carrier milestones.
135. **What limits route estimates?** Postal centroids omit roads, hubs and actual travel paths.
136. **What counts as activation?** At least one observed order within the post-close window.
137. **Why include zero-order sellers?** They belong to the matched, mature denominator.
138. **Why avoid acquisition ROI?** No complete channel cost data exists.
139. **What does an earlier second purchase imply?** It cannot be a response to a later delivery.
140. **What should happen after a seller is flagged?** Review concrete cases and timing before prescribing an intervention.

## Engineering

141. **What isolates the database?** A dedicated data directory, loopback port and generated password.
142. **Why keep secrets outside Git?** Repository history can outlive accidental disclosures.
143. **What identifies changed source bytes?** A SHA-256 fingerprint per file.
144. **Why lock tested packages?** Rebuilds should use known compatible versions.
145. **How does the loader bound memory?** COPY streams byte blocks rather than constructing inserts per row.
146. **What makes the checkpoint atomic?** The new JSON replaces the old file only after writing.
147. **Why retain run snapshots?** They preserve the chronology of failures and recoveries.
148. **When should resume rebuild?** When fingerprints, environment or audited dependencies change.
149. **Why fail on invalid timestamps?** Silent coercion changes the eligible population.
150. **How does a regression fixture help?** It repeats an edge case after every code change.
151. **What does a skipped integration test mean?** Private inputs or generated evidence are absent.
152. **Why verify exported files again?** Serialization can alter types, precision or formulas.
153. **Why close test workbooks without saving?** Boundary edits must not replace intended defaults.
154. **What is a safe recovery from a locked workbook?** Close the generated copy and rerun the affected build.
155. **Why check the staged diff?** Only intended source and reviewed documents should enter history.

## Architecture

156. **Why separate staging and core?** Original text remains inspectable beside typed business records.
157. **What belongs in analytics?** Reusable transformations that combine typed facts.
158. **What belongs in reporting?** Stable consumer-facing tables at documented grains.
159. **Why separate audit storage?** Validation and execution history must survive business refreshes.
160. **What is the main source of truth for dates?** Source-local purchase and event timestamps with explicit roles.
161. **Why preserve purchase addresses?** A buyer may ship to different destinations.
162. **What links leads to marketplace activity?** Verified deal seller identifiers.
163. **Why retain ambiguous mappings?** Forcing one channel can misattribute outcomes.
164. **What can a disconnected sensitivity table support?** Comparison of precomputed scenarios without altering live facts.
165. **Why keep notebooks thin?** Reusable calculations belong in tested modules.
166. **What distinguishes a desktop artifact from its generator?** One is consumed by a manager, the other rebuilds it.
167. **Why separate local output from source control?** Data rights, identifiers and machine paths require isolation.
168. **What does the independent audit protect against?** Shared mistakes in transformation logic.
169. **Why separate core and predictive gates?** Model results depend on validated history and reliable labels.
170. **What makes a release reproducible?** Source contracts, version locks, commands, checks and recorded limitations.

## Predictive analysis

171. What does the model estimate? The chance of arriving after the estimated date given eventual delivery with valid timestamps.
172. Why retain cancellations in the approval list? Future cancellation status was unknown when capacity had to be allocated.
173. What anchors the clock? The source approval timestamp in local time, with no reconstructed timezone conversion.
174. Why omit the promise from features? The extract cannot prove which version of the estimate was visible at approval.
175. How did you test geography? Adding destination state to transactions raised mean validation AP from 16.04% to 21.47%.
176. How was the corridor defined? One seller and one destination state. A current seller address could reflect a later move.
177. What breaks a naive expanding mean? Sorting only by approval leaks later outcomes of earlier purchases.
178. What if arrival equals approval? Exclude the tied observation from history and treat same-order nonpositive duration as invalid.
179. How do you handle cold start? Use one pseudo-event in 15 observations, retain history counts and report the subgroup separately.
180. Why distinguish missing sellers? A mixed basket is different from a known seller with zero prior outcomes.
181. Can late reviews help? They occur after approval. No current review enters the model.
182. What if a seller has two deals? Suppress ambiguous attribution once both deals are observed, preserving earlier feature rows.
183. Why does the first imputer omit acquisition age? That training window contained no valid ages. Later folds fit their own imputers.
184. What was the validation schedule? Expanding historical fits predicted January, February and March 2018 separately.
185. Why leave 45 days before each fit? It reduces preferential inclusion of fast outcomes. It cannot guarantee complete labels.
186. How was leakage tested? Synthetic time ties and future edits complemented a full replay of 86,484 earlier feature rows.
187. Why compare a constant model? Its AP equals the positive share and it supplies a probability error benchmark.
188. What was the strongest feature block? Transactions, destination and histories together achieved 21.70% mean validation AP in the logistic ablation.
189. Why use sigmoid calibration? It reduced validation Brier error and preserved rank order.
190. What does calibration fail to fix? The order of cases. Holdout AP stayed at 4.77%.
191. How did you freeze the decision? Hash the pipeline, source, parameters and validation record before invoking the separate scoring command.
192. What rule set the threshold? Maximum F1 on the calibration period, independent of the later capacity comparison.
193. What did the confusion matrix reveal? The rule flagged 3,016 false positives while finding 132 of 600 positives.
194. Why compare month by month? Actual risk nearly doubled between July and August while the model average fell.
195. How precise was the history advantage? The weekly resampling interval for the AP difference crossed zero.
196. Why carry fractional slots? Rounding up daily would spend too much capacity on small batches.
197. How do you measure confirmed yield? Divide observed late cases by all selected slots. Separately show precision among known outcomes.
198. When did the model lead? At 1% of approvals it captured ten incidents. At larger capacities seller history found more.
199. Why test probability times price? It prioritises conditional exposure. Pure price captured more late value at all four capacities.
200. What would justify another deployment review? Versioned approval snapshots, a fresh future cohort, cost estimates and prospective evidence of useful intervention.
