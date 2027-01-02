const {test} = require('node:test')
const assert = require('node:assert/strict')
const {rank, scenarioMargin} = require('../src/earthlab/web/crop-comparison.js')
const rows = [
  {crop:'Rice', score:92, estimated_demand_mm:900, need_mm:[600,900],
    economics:{fictional:false, tonnes_ha:5, price_uzs_t:200, cost_uzs_ha:700}},
  {crop:'Wheat', score:75, estimated_demand_mm:350, need_mm:[300,500],
    economics:{fictional:false, tonnes_ha:3, price_uzs_t:200, cost_uzs_ha:100}},
  {crop:'Bean', score:null, estimated_demand_mm:null, need_mm:[100,200],
    economics:{fictional:true, tonnes_ha:100, price_uzs_t:200, cost_uzs_ha:0}},
  {crop:'Maize', score:0, estimated_demand_mm:500, need_mm:[400,600]},
]
const order = (criterion, basis, margins, data=rows) => rank(data,criterion,basis,margins).entries.map(e=>e.row.crop)
test('suitability descending, zero score valid, unknown last', () => {
  assert.deepEqual(order('suitability'), ['Rice','Wheat','Maize','Bean'])
})
test('modelled water ascending; reference-only is never silently mixed', () => {
  assert.equal(rank(rows,'water').basis,'modelled')
  assert.deepEqual(order('water'), ['Wheat','Maize','Rice','Bean'])
})
test('reference midpoint fallback only when all estimates missing', () => {
  const data=rows.map(row=>({...row,estimated_demand_mm:null}))
  assert.equal(rank(data,'water').basis,'reference')
  assert.deepEqual(order('water',null,null,data), ['Bean','Wheat','Maize','Rice'])
})
test('historical margins exclude fictional values and rank actual case formula', () => {
  assert.deepEqual(order('economics','historical'), ['Wheat','Rice','Bean','Maize'])
})
test('scenario margins include negative and zero, exclude missing/invalid inputs', () => {
  assert.equal(scenarioMargin(3,200,700),-100)
  assert.equal(scenarioMargin(3,200,600),0)
  assert.equal(scenarioMargin(3,200,null),null)
  assert.equal(scenarioMargin(3,200,-1),null)
  assert.equal(scenarioMargin(3,200,NaN),null)
  assert.equal(scenarioMargin(3,Infinity,0),null)
  assert.deepEqual(order('economics','scenario',new Map([['Rice',-100],['Wheat',0],['Bean',NaN]])),
    ['Wheat','Rice','Bean','Maize'])
})
test('empty comparison and ties are safe and deterministic', () => {
  assert.deepEqual(rank([],'water').entries,[])
  assert.deepEqual(order('suitability',null,null,[{crop:'Z',score:70},{crop:'A',score:70}]),['A','Z'])
})
test('GAEZ is independent of EarthLab and never falls back to the local score', () => {
  const data = rows.map((row, i) => ({...row, gaez_v5_score: [null, 31, 85, 0][i]}))
  assert.deepEqual(order('gaez_v5',null,null,data), ['Bean','Wheat','Maize','Rice'])
  assert.deepEqual(order('suitability',null,null,data), ['Rice','Wheat','Maize','Bean'])
})
