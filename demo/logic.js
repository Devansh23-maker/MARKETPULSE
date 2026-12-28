/* Pure calculations shared by the dashboard and Node tests. */
const MP_LOGIC = (() => {
  function ratio(n, d) {
    if (!Number.isFinite(n) || !Number.isFinite(d) || d <= 0) return null;
    return 100 * n / d;
  }
  function replaySummary(rows, period) {
    const chosen = period === 'all' ? rows : rows.filter(r => r.period === period);
    if (!chosen.length) throw new RangeError('Unknown period');
    const totals = chosen.reduce((a, r) => ({all:a.all+r.all, volume:a.volume+r.volume, weighted:a.weighted+r.weighted}),
      {all:0, volume:0, weighted:0});
    return {...totals, periods:chosen.length, difference:totals.volume-totals.weighted,
      volumeShare:ratio(totals.volume, totals.all), weightedShare:ratio(totals.weighted, totals.all)};
  }
  function capacitySummary(rows, capacity, confirmedLate) {
    const r = rows.find(x => x.percent === Number(capacity));
    if (!r) throw new RangeError('Unknown published capacity');
    const choices = [['Random','random'],['Highest price','price'],['Seller history','history'],['Calibrated ML','model'],['Risk × price','riskValue']];
    return {...r, strategies:choices.map(([name,key]) => ({name, key, hits:r[key],
      yield:ratio(r[key],r.slots), coverage:ratio(r[key],confirmedLate)}))};
  }
  return {ratio, replaySummary, capacitySummary};
})();
if (typeof module !== 'undefined') module.exports = MP_LOGIC;
