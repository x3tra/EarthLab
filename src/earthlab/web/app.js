/*
 * Run through the prototype server started with
 * uv run --frozen uvicorn earthlab.prototype:app --port 8015.
 * Handles field drawing, map layers, browser-local saves and comparisons.
 * Crop conditions and financial scenarios are illustrative examples.
 */
const $ = (id) => document.getElementById(id)
const icon = (name) =>
  `<svg class="icon" aria-hidden="true"><use href="/static/icons.svg#${name}"/></svg>`
document
  .querySelectorAll('[data-i]')
  .forEach((node) => (node.outerHTML = icon(node.dataset.i)))
const dialog = document.querySelector('dialog')
function modal(title, html) {
  $('title').textContent = title
  $('content').innerHTML = html
  dialog.showModal()
}
$('close').onclick = () => dialog.close()
$('help').onclick = () =>
  modal(
    'How it works',
    `
<p>Start with the saved Urgench example or select Draw field, tap at least three corners and finish. Drag or zoom to move around Uzbekistan.</p>
<p>Set the season, seasonal irrigation per hectare, whole-field budget and root-zone salinity. Choose Unknown if you lack a soil test. Save keeps a copy in this browser.</p>
<p>Compare two winter grains, then change the yield and price scenario. All crop rules and financial inputs are fictional examples. A different season changes the planning dates only.</p>
<p>Use the layer menu to switch between satellite imagery and OpenStreetMap streets. Live maps request the visible area from the selected provider. Pilot imagery works locally around the example field.</p>`,
  )
$('info').onclick = () =>
  modal(
    'Soil salinity',
    '<p>ECe is the electrical conductivity of a saturated soil paste extract at 25 °C. Use a root-zone lab result in dS/m. Soil pH cannot supply this measurement.</p><p>3.5 is a sample value. Choose Unknown to see how missing evidence affects the comparison.</p>',
  )
$('sources').onclick = () =>
  modal(
    'Data sources',
    !field.snapshot?.land_cover ? '<p>SoilGrids supplies modelled soil properties. The server calculates area-weighted values within your boundary. Open-Meteo provides ERA5-Land temperature and ERA5 precipitation at a representative point. Seasonal weather totals require complete coverage. Unknown values remain blank until usable data is available.</p>' :
    `
<p>The Urgench rectangle is synthetic. Its area uses the WGS84 ellipsoid. ESA WorldCover 2021 maps the rectangle as cropland. Current boundaries and land use are unverified.</p>
<p>SoilGrids provides modelled pH in water at the centre, 0–5 cm depth, nominal 250 m grid. Temperature and precipitation are nearby Open-Meteo reanalysis values for October 2024 through June 2025, from ERA5-Land and ERA5 respectively.</p>
<p>Maps use Esri World Imagery, OpenStreetMap contributors or modified Copernicus Sentinel-2 data from 1 June 2025. Maps are for orientation only.</p>
<p>Canal-fed surface irrigation is assumed. Salinity, water, prices, yields, costs and budget are examples. No GIS values determine crop eligibility in this demo.</p>`,
  )

async function request(path, data) {
  const response = await fetch(
    path,
    data && {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    },
  )
  const result = await response.json()
  if (!response.ok)
    throw new Error(
      typeof result.detail === 'string'
        ? result.detail
        : 'Check the inputs and keep all corners within the Uzbekistan map extent.',
    )
  return result
}
function error(e) {
  modal('Check your plan', '<p></p>')
  $('content').firstChild.textContent = e.message
}
const fmt = (n) => n.toLocaleString('en-US')
const money = (n) => fmt(Math.round(n)) + ' UZS'
const map = L.map('map', {
  zoomControl: false,
  scrollWheelZoom: false,
  fadeAnimation: false,
  minZoom: 5,
  maxZoom: 19,
  zoomSnap: 0.25,
  maxBounds: [
    [35, 53],
    [48, 76],
  ],
  attributionControl: true,
})
map.attributionControl.setPrefix(false)
L.control.scale({ imperial: false }).addTo(map)
const tiles = L.tileLayer(
  'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
  {
    attribution: 'Esri · Maxar · Earthstar Geographics',
    maxZoom: 19,
  },
)
const streets = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
  maxZoom: 19,
  updateWhenZooming: false,
})
const local = L.imageOverlay(
  '/static/pilot.jpg',
  [
    [41.53, 60.46],
    [41.59, 60.54],
  ],
  {
    attribution: 'Modified Copernicus Sentinel-2 data 2025',
  },
)
const overlay = L.layerGroup().addTo(map)
let field = {points: []},
  drawing = false,
  corners = [],
  comparison,
  plan
const basemaps = new Map([
  [tiles, 'Satellite'],
  [streets, 'OpenStreetMap'],
  [local, 'Pilot image'],
])
function view(layer) {
  $('layers').hidden = true
  for (const base of basemaps.keys()) {
    if (base !== layer) map.removeLayer(base)
  }
  $('map').classList.toggle('streets', layer === streets)
  $('layerName').textContent = basemaps.get(layer)
  layer.addTo(map)
}
for (const base of [tiles, streets]) {
  base.on('tileerror', () => {
    if (map.hasLayer(base) && local.getBounds().contains(map.getCenter()))
      view(local)
  })
}
$('layer').onclick = () => ($('layers').hidden = !$('layers').hidden)
$('satellite').onclick = () => view(tiles)
$('osm').onclick = () => view(streets)
$('offline').onclick = () => {
  view(local)
  map.setView([41.56, 60.5], 15)
}
// Leaflet ignores setZoomAround during an active CSS transition. Combine
// rapid wheel ticks and clicks into the next zoom instead of dropping them.
let queuedZoom = 0
let zoomAnchor
let busy = false
let recenter = false
let frame = 0
function flushZoom() {
  frame = 0
  if (busy || !queuedZoom) return
  const current = map.getZoom()
  const target = Math.max(
    map.getMinZoom(),
    Math.min(map.getMaxZoom(), current + queuedZoom),
  )
  queuedZoom = 0
  if (target === current) return
  busy = true
  if (zoomAnchor) map.setZoomAround(zoomAnchor, target)
  else map.setZoom(target)
}
function queueZoom(delta, anchor) {
  queuedZoom = Math.max(-4, Math.min(4, queuedZoom + delta))
  zoomAnchor = anchor
  if (!frame && !busy) frame = requestAnimationFrame(flushZoom)
}
map.on('zoomstart', () => {
  busy = true
})
map.on('zoomend', () => {
  busy = false
  if (recenter) {
    recenter = false
    requestAnimationFrame(center)
    return
  }
  if (queuedZoom && !frame) frame = requestAnimationFrame(flushZoom)
})
let remainder = 0
let lastWheel = -Infinity
function wheelZoom(event) {
  if (!event.deltaY) return
  event.preventDefault()
  // Pixel deltas are already CSS pixels, independent of screen density.
  const pixels = event.deltaY * [1, 30, 90][event.deltaMode]
  const delta = -pixels / (event.ctrlKey ? 15 : 90)
  if (event.timeStamp - lastWheel > 180 || remainder * delta < 0) remainder = 0
  lastWheel = event.timeStamp
  remainder += delta
  const snap = map.options.zoomSnap
  const steps = Math.trunc(remainder / snap) * snap
  remainder -= steps
  if (steps) queueZoom(steps, map.mouseEventToContainerPoint(event))
}
$('map').addEventListener('wheel', wheelZoom, { passive: false })
$('zoomIn').onclick = () => queueZoom(1)
$('zoomOut').onclick = () => queueZoom(-1)
const latlngs = (points) => points.map(([x, y]) => [y, x])
function center() {
  queuedZoom = remainder = 0
  if (busy) {
    recenter = true
    return
  }
  if (!field.points.length) { map.setView([41.4, 64.5], 6); return }
  map.fitBounds(latlngs(field.points), {
    padding: [55, Math.round($('map').clientHeight * 0.21)],
    animate: false,
  })
}
$('center').onclick = center
function expand(big) {
  $('mapShell').classList.toggle('big', big)
  $('expand').setAttribute('aria-label', big ? 'Shrink map' : 'Expand map')
  map.invalidateSize()
}
$('expand').onclick = () => expand(!$('mapShell').classList.contains('big'))
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !dialog.open) expand(false)
})
function paint() {
  overlay.clearLayers()
  const points = latlngs(drawing ? corners : field.points)
  const style = {
    color: '#d6fc76',
    weight: 3,
    fillColor: '#9be24f',
    fillOpacity: 0.32,
    interactive: false,
  }
  if (points.length >= 3) L.polygon(points, style).addTo(overlay)
  else if (points.length) L.polyline(points, style).addTo(overlay)
  points.forEach((point) =>
    L.circleMarker(point, {
      radius: 5,
      color: '#fff',
      weight: 2,
      fillColor: '#b8e85c',
      fillOpacity: 1,
      interactive: false,
    }).addTo(overlay),
  )
  if (!drawing && points.length) {
    L.marker(L.latLngBounds(points).getCenter(), {
      interactive: false,
      keyboard: false,
      icon: L.divIcon({
        className: 'areaLabel',
        iconSize: [98, 34],
        html: field.ha.toFixed(2) + ' ha',
      }),
    }).addTo(overlay)
  }
  $('finish').disabled = corners.length < 3
  $('undo').disabled = !corners.length
  $('hint').textContent = corners.length
    ? corners.length + ' corners · Tap to add more'
    : 'Tap at least 3 field corners'
}
function draw(active) {
  drawing = active
  corners = []
  $('drawing').hidden = !active
  $('map').style.cursor = active ? 'crosshair' : ''
  $('draw').disabled = active
  for (const id of ['submit', 'save', 'collect', 'downloadReport']) $(id).disabled = active || !field.points.length
  paint()
}
$('draw').onclick = () => draw(true)
$('cancel').onclick = () => draw(false)
$('undo').onclick = () => {
  corners.pop()
  paint()
}
map.on('click', (e) => {
  if (drawing && corners.length < 200) {
    corners.push([e.latlng.lng, e.latlng.lat])
    paint()
  }
})
$('finish').onclick = async () => {
  const points = corners.slice()
  try {
    const { ha } = await request('/area', { points })
    load({
      points,
      ha,
      name: 'Custom field',
      season: $('season').value,
      water: null,
      budget: null,
      salinity: null,
    })
    collectField()
  } catch (e) {
    $('hint').textContent = e.message
  }
}

function snapshot() {
  const data = field.snapshot
  const season = $('season').value === (field.snapshotSeason ?? field.season)
  const stats = [
    ['layers', 'Land cover', data?.land_cover ?? 'Unknown'],
    ['sprout', 'Topsoil pH', data?.ph ?? 'Unknown'],
    [
      'thermometer',
      'Mean temp.',
      data?.temp != null && season ? data.temp + ' °C' : 'Unknown',
    ],
    [
      'cloud-rain',
      'Precipitation',
      data?.rain != null && season ? data.rain + ' mm' : 'Unknown',
    ],
  ]
  $('stats').innerHTML = stats
    .map(
      ([i, k, v]) =>
        `<div class="stat"><div class="tile">${icon(i)}</div><div>${k}<b>${v}</b></div></div>`,
    )
    .join('')
}
$('season').onchange = () => { snapshot(); if (field.points.length) collectField() }
function saltState() {
  $('salt').disabled = $('unknown').checked
  $('saltMethod').disabled = $('unknown').checked
  $('salt').placeholder = $('unknown').checked ? 'Unknown' : 'Enter ECe'
  if ($('unknown').checked) $('salt').value = ''
}
$('unknown').onchange = saltState
function edit() {
  $('planner').hidden = false
  $('results').hidden = true
  map.invalidateSize()
  window.scrollTo(0, 0)
}
function load(saved) {
  collectionVersion++
  $('collectionStatus').textContent = 'Finishing a field saves its boundary and GIS data on the server.'
  field = saved
  edit()
  expand(false)
  $('sampleInputs').hidden = !field.snapshot?.land_cover
  $('name').textContent = field.name
  $('region').textContent = field.snapshot?.land_cover
    ? 'Khorezm, Uzbekistan'
    : 'Unverified boundary'
  $('size').textContent = field.ha.toFixed(2) + ' ha'
  const c = L.latLngBounds(latlngs(field.points)).getCenter()
  $('coords').textContent =
    c.lat.toFixed(4) + '° N, ' + c.lng.toFixed(4) + '° E'
  $('season').value = field.season
  for (const key of ['water', 'budget']) {
    $(key).value = field[key] == null ? '' : fmt(field[key])
    $(key).setCustomValidity('')
  }
  $('unknown').checked = field.salinity == null
  $('salt').value = field.salinity ?? ''
  $('saltMethod').value = field.salinity_method ?? 'unknown'
  saltState()
  snapshot()
  draw(false)
  if (map.hasLayer(local) && !local.getBounds().contains(c)) view(tiles)
  center()
}
$('reset').onclick = async () => {
  try { load(await request('/demo')); view(local) } catch (e) { error(e) }
}
$('back').onclick = $('plannerNav').onclick = edit
function number(id) {
  return Number($(id).value.replaceAll(',', ''))
}
for (const [id, max] of [
  ['water', 100000],
  ['budget', 1e15],
]) {
  const input = $(id)
  input.oninput = () => {
    const valid =
      /^(\d+|\d{1,3}(,\d{3})+)$/.test(input.value) && number(id) <= max
    input.setCustomValidity(
      valid || !input.value ? '' : 'Enter a whole number from 0 to ' + fmt(max),
    )
  }
  input.onfocus = () => {
    if (input.validity.valid) input.value = input.value.replaceAll(',', '')
  }
  input.onblur = () => {
    if (input.value && input.validity.valid) input.value = fmt(number(id))
  }
}
function read() {
  return {
    points: field.points,
    season: $('season').value,
    water: number('water'),
    budget: number('budget'),
    salinity: $('unknown').checked ? null : Number($('salt').value),
    salinity_method: $('unknown').checked ? null : $('saltMethod').value,
  }
}

$('downloadReport').onclick = async () => {
  for (const id of ['water', 'budget', 'salt']) {
    const input = $(id)
    if (!input.validity.valid && !input.validity.valueMissing && !input.reportValidity()) return
  }
  try {
    const data = { ...read(), pilot_example: field.pilot_example === true }
    for (const [key, id] of [['water', 'water'], ['budget', 'budget'], ['salinity', 'salt']]) {
      if (!$(id).value) data[key] = null
    }
    const report = await request('/field-export', data)
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type: 'application/json'}))
    const link = document.createElement('a')
    link.href = url
    link.download = 'earthlab-field-report.json'
    document.body.append(link)
    link.click()
    link.remove()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  } catch (e) {
    error(e)
  }
}

let collectionVersion = 0
async function collectField() {
  const version = ++collectionVersion
  $('collect').disabled = true
  $('collectionStatus').textContent = 'Collecting soil and weather data on the server…'
  try {
    const result = await request('/field-data', {points: field.points, season: $('season').value})
    if (version !== collectionVersion) return
    field.field_id = result.field_id
    field.snapshot = result.snapshot
    field.snapshotSeason = $('season').value
    snapshot()
    $('collectionStatus').textContent = result.status === 'collected'
      ? 'Soil and weather data saved on the server.'
      : 'Field saved. ' + Object.values(result.issues).join(' ') + ' Collect again to retry.'
  } catch (e) {
    if (version === collectionVersion)
      $('collectionStatus').textContent = 'Could not confirm collection. Collect again to retry.'
  } finally {
    if (version === collectionVersion) $('collect').disabled = drawing
  }
}
$('collect').onclick = collectField

const storageKey = 'earthlab.demo.v1'
function savedFields() {
  try {
    const stored = JSON.parse(localStorage.getItem(storageKey) || '[]')
    return Array.isArray(stored) ? stored : []
  } catch {
    return []
  }
}
$('save').onclick = () => {
  if (!$('inputs').reportValidity()) return
  modal(
    'Save field',
    `<form><label>Field name<span class="control"><input id="fieldName" maxlength="48" required pattern=".*\\S.*"></span></label>
    <p>This browser will keep the boundary and planting inputs. Avoid sensitive information on shared devices.</p>
    <button class="primary">Save field</button></form>`,
  )
  $('fieldName').value = field.name
  $('fieldName').select()
  $('content').firstChild.onsubmit = (e) => {
    e.preventDefault()
    try {
      const copy = { ...field, ...read(), name: $('fieldName').value.trim() }
      localStorage.setItem(storageKey, JSON.stringify([copy, ...savedFields()]))
      dialog.close()
      $('saved').click()
    } catch (e) {
      error(e)
    }
  }
}
$('saved').onclick = () => {
  modal(
    'Saved fields',
    '<p>Open a plan saved in this browser.</p>',
  )
  const fields = savedFields()
  ;fields.forEach((item, i) => {
    const row = document.createElement('div')
    row.className = 'row'
    row.innerHTML =
      '<button class="outline">' + icon('bookmark') + '<span></span></button>'
    row.querySelector('span').textContent =
      item.name +
      ' · ' +
      item.ha.toFixed(2) +
      ' ha · ' +
      item.season
    row.firstChild.onclick = () => {
      dialog.close()
      load(item)
    }
    {
      const remove = document.createElement('button')
      remove.innerHTML = icon('trash-2')
      remove.setAttribute('aria-label', 'Delete ' + item.name)
      remove.onclick = () => {
        if (confirm('Delete this saved copy?')) {
          fields.splice(i, 1)
          localStorage.setItem(storageKey, JSON.stringify(fields))
          $('saved').click()
        }
      }
      row.append(remove)
    }
    $('content').append(row)
  })
}

function scenario(index) {
  const [yieldFactor, priceFactor, description] = [
    [0.75, 0.8, 'Yield −25% · Price −20%'],
    [1, 1, 'Sample yield and price'],
    [1.15, 1.1, 'Yield +15% · Price +10%'],
  ][index]
  $('variation').textContent = description
  for (const [i, button] of [...$('modes').children].entries()) {
    button.classList.toggle('active', index === i)
    button.setAttribute('aria-pressed', index === i)
  }
  const rows = comparison.crops.map((c) => {
    const tonnes = c.tonnes * yieldFactor
    const price = Math.round(c.price * priceFactor)
    const revenue = Math.round(tonnes * price * comparison.ha)
    const margin = revenue - c.cash
    return { ...c, tonnes, price, revenue, margin }
  })
  const eligible = rows
    .filter((c) => c.suitable && c.affordable)
    .sort((a, b) => b.margin - a.margin)
  $('outcome').textContent = !eligible.length
    ? 'Neither crop clears both checks. Review the reasons below.'
    : eligible[0].margin <= 0
      ? 'No eligible crop has a positive sample gross margin.'
      : eligible[0].name +
        (eligible.length === 1
          ? ' alone meets the sample conditions and budget.'
          : ' has the higher sample gross margin among eligible crops.')
  const line = (label, value) =>
    `<div class="row"><span>${label}</span><b>${value}</b></div>`
  $('crops').innerHTML = rows
    .map(
      (c) => `
    <article class="card crop">
    <h2>${icon('wheat')}${c.name}</h2>
    <div class="${c.suitable ? 'good' : 'bad'}">${c.suitable ? 'Meets sample conditions' : c.reasons.join(' · ')}</div>
    <p>Requires ≥ ${fmt(c.water)} m³/ha and ECe ≤ ${c.limit} dS/m in this demo.</p>
    <p><span class="${c.affordable ? 'good' : 'bad'}">${c.affordable ? 'Within budget' : 'Over budget'}</span> · ${money(Math.abs(plan.budget - c.cash))} ${c.affordable ? 'remaining' : 'shortfall'}</p>
    <div class="margin">Whole-field gross margin<strong>${money(c.margin)}</strong></div>
    ${line('Marketable yield', fmt(c.tonnes) + ' t/ha')}
    ${line('Farm-gate price', money(c.price) + '/t')}
    ${line('Field revenue', money(c.revenue))}
    ${line('Variable cash costs', money(c.cash))}
    <p>Illustrative only. All costs (${money(c.cost)}/ha) are paid before sale. Margin assumes the displayed harvest even if the crop fails a check. Fixed costs excluded.</p>
    </article>`,
    )
    .join('')
}
;[...$('modes').children].forEach(
  (button, index) => (button.onclick = () => scenario(index)),
)
$('inputs').onsubmit = async (e) => {
  e.preventDefault()
  if (drawing) return
  try {
    plan = read()
    comparison = await request('/compare', plan)
    $('planner').hidden = true
    $('results').hidden = false
    $('summary').textContent = [
      field.name,
      comparison.ha.toFixed(2) + ' ha',
      $('season').selectedOptions[0].textContent,
      fmt(plan.water) + ' m³/ha',
      money(plan.budget),
      plan.salinity == null ? 'ECe unknown' : 'ECe ' + plan.salinity + ' dS/m',
    ].join(' · ')
    scenario(1)
    window.scrollTo(0, 0)
    $('back').focus()
  } catch (e) {
    error(e)
  }
}
$('name').textContent = 'Draw your field'
$('region').textContent = 'Uzbekistan'
$('size').textContent = '—'
$('unknown').checked = true
saltState()
center()
view(tiles)
draw(false)
snapshot()
