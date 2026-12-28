const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const data = require('../demo/data.js');
const {ratio,replaySummary,capacitySummary}=require('../demo/logic.js');
test('Published counts reconcile and rates are denominator safe',()=>{
  assert.equal(ratio(data.late,data.eligible).toFixed(2),'6.77');
  assert.equal(ratio(0,0),null);
  assert.equal(ratio(data.acquisition.converted90,data.acquisition.validLeads).toFixed(2),'8.64');
  assert.equal(ratio(data.regions[0].late,data.regions[0].eligible).toFixed(2),'12.11');
});
test('All-period and single-period seller filtering reconcile',()=>{
  const all=replaySummary(data.replay,'all');
  assert.deepEqual([all.periods,all.all,all.volume,all.weighted,all.difference],[7,5980,1281,796,485]);
  assert.equal(all.volumeShare.toFixed(2),'21.42');
  assert.equal(all.weightedShare.toFixed(2),'13.31');
  assert.equal(replaySummary(data.replay,'Jul–Aug 2018').volume,108);
  assert.throws(()=>replaySummary(data.replay,'future'),RangeError);
});
test('All four review capacities use the published denominator',()=>{
  const expected=[127,639,1279,2559];
  data.capacities.forEach((r,i)=>{
    const x=capacitySummary(data.capacities,r.percent,data.holdout.late);
    assert.equal(x.slots,expected[i]); assert.equal(x.strategies.length,5);
    x.strategies.forEach(s=>assert.ok(s.hits<=x.slots&&s.hits<=data.holdout.late));
  });
  const scenario=capacitySummary(data.capacities,'5',data.holdout.late);
  assert.equal(scenario.history,46);assert.equal(scenario.model,28);
  assert.equal(scenario.strategies.find(s=>s.key==='history').yield.toFixed(2),'7.20');
  assert.throws(()=>capacitySummary(data.capacities,15,600),RangeError);
});
test('Model data and coverage are unchanged from public evidence',()=>{
  assert.equal(data.models.find(x=>x.name==='Calibrated logistic').ap,4.77);
  assert.equal(data.models.find(x=>x.name==='Seller history').ap,5.49);
  assert.equal(data.holdout.eligible,12517);
});
test('Demo includes required controls, sources and license notice',()=>{
  const html=fs.readFileSync('demo/index.html','utf8');
  for(const id of ['period','capacity','region-metric','model-metric','replay-table','capacity-table'])assert.ok(html.includes('id="'+id+'"'));
  for(const name of ['style.css','data.js','logic.js','app.js'])assert.ok(fs.existsSync('demo/'+name));
  assert.ok(html.includes('CC BY-NC-SA 4.0'));assert.ok(html.includes('does not connect to a live marketplace'));
});
