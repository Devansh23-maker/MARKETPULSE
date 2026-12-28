/* Adapted aggregates from the tagged MARKETPULSE v1.0.0 reports.
   Olist-derived content: CC BY-NC-SA 4.0. See NOTICE.md and page attribution.
   No row-level records, identities or reconstructed private inputs. */
const MP_DATA = Object.freeze({
  release: 'v1.0.0',
  coverage: 'Sep 2016 – Oct 2018',
  orders: 99441, customers: 96096, eligible: 96470, late: 6534,
  gmv: 13221498.11, exposure: 985924.34,
  severity: { overTenDays: 2092, exposure: 326642.02 },
  checks: { reconciled: 8034, sql: 29, tests: 33 },
  regions: [
    { name: 'Rio de Janeiro', code: 'RJ', eligible: 12350, late: 1495 },
    { name: 'São Paulo', code: 'SP', eligible: 40494, late: 1820 }
  ],
  reviews: [
    { name: 'Late', score: 2.27, reviewed: 6366, total: 6518 },
    { name: 'On time', score: 4.31, reviewed: 87936, total: 88413 }
  ],
  categories: [
    { name: 'Health & beauty', exposure: 94273.39 },
    { name: 'Watches & gifts', exposure: 91298.05 }
  ],
  acquisition: { validLeads: 7999, converted90: 691, matched: 345, active: 290 },
  replay: [
    { period:'Jul–Aug 2017', all:229, volume:37, weighted:29 },
    { period:'Sep–Oct 2017', all:369, volume:74, weighted:59 },
    { period:'Nov–Dec 2017', all:1310, volume:292, weighted:187 },
    { period:'Jan–Feb 2018', all:1328, volume:309, weighted:205 },
    { period:'Mar–Apr 2018', all:1630, volume:350, weighted:205 },
    { period:'May–Jun 2018', all:513, volume:111, weighted:51 },
    { period:'Jul–Aug 2018', all:601, volume:108, weighted:60 }
  ],
  holdout: { approvals:12796, eligible:12517, late:600, prevalence:4.79 },
  capacities: [
    { percent:1, slots:127, random:4, price:7, history:5, model:10, riskValue:6 },
    { percent:5, slots:639, random:27, price:34, history:46, model:28, riskValue:32 },
    { percent:10, slots:1279, random:61, price:60, history:79, model:50, riskValue:53 },
    { percent:20, slots:2559, random:118, price:109, history:142, model:97, riskValue:111 }
  ],
  models:[
    { name:'Constant prevalence', ap:4.79, brier:0.04572 },
    { name:'Seller history', ap:5.49, brier:0.04678 },
    { name:'Logistic regression', ap:4.77, brier:0.04961 },
    { name:'Decision tree', ap:4.66, brier:0.04859 },
    { name:'Random forest', ap:4.51, brier:0.04713 },
    { name:'Histogram boosting', ap:4.59, brier:0.04847 },
    { name:'Calibrated logistic', ap:4.77, brier:0.04614 }
  ],
  drift:[
    {month:'July 2018', observed:3.21, predicted:5.38},
    {month:'August 2018', observed:6.27, predicted:4.99}
  ]
});
if (typeof module !== 'undefined') module.exports = MP_DATA;
