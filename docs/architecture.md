# Warehouse relationships
```mermaid
erDiagram
 dim_customer ||--o{ fact_orders : purchase
 dim_date ||--o{ fact_orders : purchased
 fact_orders ||--o{ fact_order_items : contains
 fact_orders ||--o{ fact_reviews : receives
 fact_orders ||--o{ fact_payments : settled
 fact_orders ||--o{ fact_seller_orders : fulfilled
 dim_geo ||--o{ dim_customer : prefix
 dim_geo ||--o{ dim_seller : prefix
 dim_product ||--o{ fact_order_items : category
 dim_seller ||--o{ fact_seller_orders : sells
 fact_leads }o--o| seller_acquisition : attribution
 seller_acquisition o|--o| dim_seller : matched
```

Original text staging is replaced in a transaction under an advisory lock on an isolated, password-protected loopback cluster. A failed conversion, hash or invariant aborts the transaction. Child sums and review averages join once per order. ZIP centroids use coordinate medians of distinct prefix-coordinate triples inside an approximate Brazil bounding box. The box is a plausibility filter only. Haversine distance uses earth radius 6371 km. Prefix medians cannot establish routes. Only single-seller orders have origin geography.

Purchase time is a naive source-local timestamp. Date role for holiday windows is (approval, promise]. Federal notices classify Good Friday as national for these calendars. Local and optional observances are excluded. Coverage stops in December 2018. Shipping limits outside it are retained without enrichment. Source marketing follow-up uses final observed close date as proxy. Seller orders end August 2018 for maturity. Attribution needs a unique deal, matching seller and nonnegative chronology. Attribution cannot prove channel effectiveness.

## Verification paths
```mermaid
flowchart LR
  O[Olist commerce] --> S[Typed staging]
  L[Marketing funnel] --> S
  H[Federal calendar] --> S
  S --> W[PostgreSQL warehouse]
  W --> V[Order and seller views]
  V --> E[Excel Power Query and Pivot]
  V --> B[Power BI import]
  B --> D[DAX exports]
  D --> A[Reconciliation]
  V --> A
  O --> P[Independent CSV and pandas checks]
  P --> A
  A --> R[Executive decision]
```

## Predictive branch
```mermaid
flowchart LR
    A[Approvals] --> F[Strict prior joins]
    H[Observed arrivals and prior closes] --> F
    F --> V[Expanding folds]
    V --> C[April and May calibration]
    C --> L[Frozen model and cutoff]
    L --> P[July and August scores]
    P --> Q[Daily capacity allocation]
    P --> E[Eligible delivery evaluation]
    Q --> R[Observed outcomes joined after ranking]
    E --> B[Predictive review]
    R --> B
```

The six predictive tables are independent historical summaries or private ranked cases. They stay disconnected from purchase-cohort slicers because their clock is approval. Test scores and operational queues are stored separately from the order warehouse.
