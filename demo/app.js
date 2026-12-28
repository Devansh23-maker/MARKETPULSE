(() => {
  'use strict';
  const d = MP_DATA, calc = MP_LOGIC, $ = id => document.getElementById(id);
  const n = value => Number(value).toLocaleString('en-US');
  const money = value => 'R$ ' + Number(value).toLocaleString('en-US', {minimumFractionDigits:2,maximumFractionDigits:2});
  const pct = value => value === null ? 'N/A' : Number(value).toFixed(2) + '%';
  function node(tag, cls, content) {
    const el = document.createElement(tag); if(cls) el.className=cls;
    if(content !== undefined) el.textContent=content; return el;
  }
  function text(id, value) { $(id).textContent = value; }
  function bar(label, value, scale, display, color='') {
    const row=node('div','barrow'), head=node('div','barlabel');
    head.append(node('span','',label),node('span','',display));
    const track=node('div','track'), fill=node('i',color); track.setAttribute('aria-hidden','true');
    fill.style.width=Math.min(100,Math.max(0,100*value/(scale||1)))+'%'; track.append(fill);row.append(head,track);return row;
  }
  function pair(label, a, b, max, fmt, labels) {
    const wrap=node('div','dual');const title=node('div','barlabel');title.append(node('span','',label));wrap.append(title,
      bar(labels[0],a,max,fmt(a)),bar(labels[1],b,max,fmt(b),'blue'));return wrap;
  }
  function trs(id, rows){
    $(id).replaceChildren(...rows.map(values=>{
      const tr=node('tr');values.forEach((v,i)=>{const td=node(i===0?'th':'td','',v);if(i===0)td.scope='row';tr.append(td);});return tr;
    }));
  }
  text('orders',n(d.orders));text('gmv','R$ '+(d.gmv/1e6).toFixed(2)+'M');
  text('late-rate',pct(calc.ratio(d.late,d.eligible)));text('late-detail',n(d.late)+' / '+n(d.eligible)+' eligible');
  text('exposure',money(d.exposure));
  const periods=$('period');
  periods.append(new Option('All seven periods','all'),...d.replay.map(r=>new Option(r.period,r.period)));
  function replay(){
    const selected=periods.value, r=calc.replaySummary(d.replay,selected);
    const cells=[['Late-volume ranking',r.volume,r.volumeShare,''],['Weighted ranking',r.weighted,r.weightedShare,'second']];
    $('replay-result').replaceChildren(...cells.map(([label,val,share,cl])=>{
      const div=node('div',cl);div.append(node('span','',label),node('strong','',n(val)),node('small','',pct(share)+' coverage'));return div;
    }));
    text('replay-note',n(r.difference)+' additional incidents reached by volume of '+n(r.all)+' eligible single-seller late incidents. '+(r.periods*25)+' seller review slots across '+r.periods+' period(s). Repeated sellers and variable order volume limit inference.');
    const showing=selected==='all'?d.replay:d.replay.filter(r=>r.period===selected);
    $('replay-chart').replaceChildren(...showing.map(x=>pair(x.period,calc.ratio(x.volume,x.all),calc.ratio(x.weighted,x.all),30,pct,['Volume','Weighted'])));
    trs('replay-table',showing.map(x=>[x.period,n(x.all),n(x.volume),n(x.weighted)]));
  }
  periods.addEventListener('change',replay);replay();
  function regions(){
    const rate=$('region-metric').value==='rate';
    const max=rate?15:Math.max(...d.regions.map(r=>r.late));
    $('regions').replaceChildren(...d.regions.map(r=>{
      const value=rate?calc.ratio(r.late,r.eligible):r.late;
      const block=bar(r.name,value,max,rate?pct(value):n(value));
      block.append(node('div','muted',n(r.late)+' late / '+n(r.eligible)+' eligible'));return block;
    }));
  }
  $('region-metric').addEventListener('change',regions);regions();
  $('reviews').replaceChildren(...d.reviews.map(r=>{
    const block=bar(r.name,r.score,5,r.score.toFixed(2)+' / 5',r.name==='Late'?'amber':'good');
    block.append(node('div','muted',n(r.reviewed)+' reviewed / '+n(r.total)+' eligible in group'));return block;
  }));
  $('categories').replaceChildren(...d.categories.map(r=>bar(r.name,r.exposure,100000,money(r.exposure))));
  text('conversion',pct(calc.ratio(d.acquisition.converted90,d.acquisition.validLeads)));
  text('conversion-detail',n(d.acquisition.converted90)+' closed / '+n(d.acquisition.validLeads)+' valid leads');
  $('acquisition').replaceChildren(bar('Matched sellers activated',d.acquisition.active,d.acquisition.matched,n(d.acquisition.active)+' / '+n(d.acquisition.matched),'good'));
  function capacity(){
    const result=calc.capacitySummary(d.capacities,$('capacity').value,d.holdout.late);
    text('capacity-detail',n(result.slots)+' review slots across '+n(d.holdout.approvals)+' approvals');
    const max=Math.max(...result.strategies.map(s=>s.hits));
    $('capacity-chart').replaceChildren(...result.strategies.map(s=>bar(s.name,s.hits,max,n(s.hits),s.key==='model'?'amber':s.key==='history'?'good':'')));
    trs('capacity-table',result.strategies.map(s=>[s.name,n(s.hits),pct(s.yield),pct(s.coverage)]));
  }
  $('capacity').addEventListener('change',capacity);capacity();
  function models(){
    const ap=$('model-metric').value==='ap', key=ap?'ap':'brier';
    const max=ap?6:0.05;
    $('model-chart').replaceChildren(...d.models.map(r=>bar(r.name,r[key],max,ap?r[key].toFixed(2)+'%':r[key].toFixed(5),r.name.includes('history')?'good':r.name==='Calibrated logistic'?'amber':'')));
  }
  $('model-metric').addEventListener('change',models);models();
  $('drift').replaceChildren(...d.drift.map(r=>pair(r.month,r.observed,r.predicted,7,pct,['Observed','Predicted'])));
})();
