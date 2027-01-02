// Pure ranking logic shared by the field comparison UI and Node tests.
(function (root) {
  const finite = value => typeof value === 'number' && Number.isFinite(value)
  const nonnegative = value => finite(value) && value >= 0
  function scenarioMargin(tonnes, price, cost) {
    if (![tonnes, price, cost].every(nonnegative)) return null
    const result = tonnes * price - cost
    return finite(result) ? result : null
  }
  function referenceWater(row) {
    const range = row.need_mm
    return Array.isArray(range) && range.length === 2 &&
      range.every(nonnegative) && range[0] <= range[1] ? (range[0] + range[1]) / 2 : null
  }
  function waterBasis(rows) {
    return rows.some(row => nonnegative(row.estimated_demand_mm)) ? 'modelled' : 'reference'
  }
  function metric(row, criterion, basis, margins) {
    if (criterion === 'gaez_v5') return nonnegative(row.gaez_v5_score) ? row.gaez_v5_score : null
    if (criterion === 'water') return basis === 'modelled'
      ? (nonnegative(row.estimated_demand_mm) ? row.estimated_demand_mm : null)
      : referenceWater(row)
    if (criterion === 'economics') {
      if (basis === 'historical') {
        const e = row.economics
        return e && e.fictional === false ? scenarioMargin(e.tonnes_ha, e.price_uzs_t, e.cost_uzs_ha) : null
      }
      const value = margins.get(row.crop)
      return finite(value) ? value : null
    }
    return nonnegative(row.score) ? row.score : null
  }
  function rank(rows, criterion, economicBasis, margins = new Map()) {
    const basis = criterion === 'water' ? waterBasis(rows) : economicBasis
    const entries = rows.map(row => ({row, value: metric(row, criterion, basis, margins)}))
    entries.sort((a, b) => {
      if (a.value == null && b.value != null) return 1
      if (b.value == null && a.value != null) return -1
      if (a.value != null && b.value != null && a.value !== b.value)
        return criterion === 'water' ? a.value - b.value : b.value - a.value
      return a.row.crop.localeCompare(b.row.crop, 'en')
    })
    return {basis, entries}
  }
  const api = {rank, metric, scenarioMargin, waterBasis, referenceWater}
  if (typeof module !== 'undefined' && module.exports) module.exports = api
  else root.EarthLabComparison = api
})(globalThis)
