# Approval-time availability register

No predictive feature matrix, fitting, tuning or scoring is authorised before the full core audit.

| Candidate | Earliest plausible observation | Missing or uncertain |
|---|---|---|
| Purchase time and approval duration | Approval after valid purchase | Flag invalid chronology |
| Delivery promise | Approval if original promise is preserved | Exclude until original value is established |
| Product basket, price, freight and payment | Approval only if snapshot existed then | Exclude later adjustments |
| Customer and seller prefixes | Order-time addresses where confirmed | Unknown prefix retains a missing flag |
| Product mass and dimensions | Historical catalogue snapshot | Current-only fields excluded |
| Holidays | Publication date of applicable notice | Exclude future announcements and uncovered dates |
| Prior seller and corridor outcomes | Only known outcomes strictly before approval | No-history group separate |
| Acquisition channel | Recorded contact or close before approval | Exclude later and ambiguous mappings |
| Dispatch, actual delivery, final status, ratings | After approval | Prohibited as current-order features |

## Historical simulation decisions

Use order items as the recorded checkout basket and customer state as the order destination. These assumptions permit historical simulation only. No model can certify the data available to a live operator without a versioned checkout feed. Item counts, recorded prices, freight and timing use training medians with missing indicators where observed in training. Payment fields, original promise, seller address, product metadata and reviews are excluded. For missing amounts sort last in price-based queues. Preserve the unknown outcome count.

Prior delivery counts are based on observed arrival and an available promised date, independent of later final status. One seller plus customer state defines the lane. First eligible close must precede approval. An additional observed deal invalidates unique attribution going forward. Approval weekday, hour, current national holiday and previous seven days require no future calendar. Full details are in [the locked design](protocol.md).
