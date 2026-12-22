# Modern Excel alternative
The saved scenario list uses bounded INDEX and MATCH formulas keyed by volume_rank. They support sessions in which dynamic arrays are unavailable. To evaluate the Microsoft 365 variant on a separate copy, use an empty three-column area on Scenarios. Keep its spill range clear and compare at capacities 0, 10 and 25.

```excel
=IF(OR(C6="",C6<=0,C6>ROWS(MP_queue[rank]),INT(C6)<>C6),"",LET(ids_,MP_queue[seller_id],counts_,MP_queue[late],prices_,MP_queue[exposure],ordered_,SORTBY(CHOOSE({1,2,3},ids_,counts_,prices_),counts_,-1,ids_,1),FILTER(ordered_,SEQUENCE(ROWS(ids_))<=C6)))
```

The current desktop session rejected Formula2 during compatibility testing. Treat this alternative as unverified. The seller lookup uses XLOOKUP with a guarded exact INDEX and MATCH fallback. Unmatched IDs produce Outside queue.
