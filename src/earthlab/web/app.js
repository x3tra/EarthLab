/*
 * Run through the prototype server started with
 * uv run --frozen uvicorn earthlab.prototype:app --port 8015.
 * Handles field drawing, map layers, browser-local saves and comparisons.
 * Screening uses historical conditions. Only the economics demo uses fictional inputs.
 */
const $ = (id) => document.getElementById(id)
const icon = (name) =>
  `<svg class="icon" aria-hidden="true"><use href="/static/icons.svg#${name}"/></svg>`
document
  .querySelectorAll('[data-i]')
  .forEach((node) => (node.outerHTML = icon(node.dataset.i)))
const dialog = document.querySelector('dialog')
function modal(title, html, {wide = false} = {}) {
  dialog.classList.toggle('downloads-dialog', wide)
  $('title').textContent = title
  $('content').innerHTML = html
  dialog.showModal()
}
$('close').onclick = () => dialog.close()
$('help').onclick = () =>
  modal(
    'How it works',
    `
<p>Start with the saved Urgench example or select Draw field, tap at least three corners, finish and name the field. Select Download field data to collect all listed seasons. Drag or zoom to move around Uzbekistan.</p>
<p>Choose a completed season and select Analyze field. Irrigation is optional. Save keeps a copy in this browser.</p>
<p>Only crops with reviewed data and a planting scenario are selectable. Open unavailable crops to see missing evidence. The separate economics demo uses fictional values.</p>
<p>Use the layer menu to switch between satellite imagery and OpenStreetMap streets. Live maps request the visible area from the selected provider.</p>`,
  )
$('info').onclick = () =>
  modal(
    'Soil salinity',
    '<p>The GIS layer estimates topsoil ECe (0–30 cm) for 2024 on a 1 km grid. It provides a field-average screening value.</p><p>For a laboratory override, enter a root-zone result in dS/m and select Saturated paste extract (ECe).</p>',
  )
$('sources').onclick = () =>
  modal(
    'Data sources',
    !field.snapshot?.land_cover ? '<p>SoilGrids supplies modelled soil properties. The server calculates area-weighted values within your boundary. Open-Meteo provides ERA5-Land temperature and ERA5 precipitation at a representative point. Seasonal weather totals require complete coverage. Unknown values remain blank until usable data is available.</p>' :
    `
<p>The Urgench rectangle is synthetic. Its area uses the WGS84 ellipsoid. ESA WorldCover 2021 maps the rectangle as cropland. Current boundaries and land use are unverified.</p>
<p>SoilGrids provides modelled pH in water averaged over the polygon, 0–5 cm depth, nominal 250 m grid. Temperature and precipitation are nearby Open-Meteo reanalysis values for October 2024 through September 2025, from ERA5-Land and ERA5 respectively.</p>
<p>Maps use Esri World Imagery or OpenStreetMap contributors. Maps are for orientation only.</p>
<p>The screen uses mapped pH and weather. Irrigation is unknown unless entered. The economics demo is fictional.</p>`,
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
  maxZoom: 17,
  zoomSnap: 0.25,
  bounceAtZoomLimits: false,
  maxBounds: [
    [35, 53],
    [48, 76],
  ],
  attributionControl: true,
})
// Expanding planner sections can resize the map without resizing the window.
const mapResizeObserver = new ResizeObserver(() => {
  const container = map.getContainer()
  if (container.clientWidth && container.clientHeight) {
    map.invalidateSize({ debounceMoveend: true })
  }
})
mapResizeObserver.observe(map.getContainer())
map.attributionControl.setPrefix(false)
L.control.scale({ imperial: false }).addTo(map)
const tiles = L.tileLayer(
  'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
  {
    attribution: 'Esri · Maxar · Earthstar Geographics',
    maxZoom: 17,
    maxNativeZoom: 17,
  },
)
const streets = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
  maxZoom: 19,
  updateWhenZooming: false,
})
const overlay = L.layerGroup().addTo(map)
const qualityOverlay = L.layerGroup().addTo(map)
const qualityTooltip = L.tooltip({direction: 'top', offset: [0, -12]})
let qualitySamples = null
let mapTask = null
let mapVersion = 0
let field = {points: []},
  drawing = false,
  corners = [],
  comparison,
  plan
const basemaps = new Map([
  [tiles, 'Satellite'],
  [streets, 'OpenStreetMap'],
])
function view(layer) {
  $('layers').hidden = true
  for (const base of basemaps.keys()) {
    if (base !== layer) map.removeLayer(base)
  }
  $('map').classList.toggle('streets', layer === streets)
  $('layerName').textContent = basemaps.get(layer)
  map.setMaxZoom(layer.options.maxZoom)
  layer.addTo(map)
}
$('layer').onclick = () => ($('layers').hidden = !$('layers').hidden)
$('satellite').onclick = () => view(tiles)
$('osm').onclick = () => view(streets)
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
    fillOpacity: qualityOverlay.getLayers().length ? 0 : 0.32,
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
  if (!drawing && points.length && !qualityOverlay.getLayers().length) {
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

function removeMapLayer() {
  qualitySamples = null
  qualityTooltip.remove()
  qualityOverlay.clearLayers()
}
function clearMapLayer() {
  removeMapLayer()
  $('fieldMapViewWrap').hidden = true
  $('fieldMapLegend').hidden = true
  paint()
}
function closeFieldMap() {
  mapVersion++
  mapTask = null
  $('fieldMap').hidden = true
  $('openFieldMap').setAttribute('aria-expanded', 'false')
  removeMapLayer()
}
async function loadMapSamples(data, layer, vegetation, version) {
  const {width, height} = data.samples
  async function decode(samples) {
    if (!samples) return null
    const bytes = Uint8Array.from(atob(samples.float32_deflate), char => char.charCodeAt(0))
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))
    return new DataView(await new Response(stream).arrayBuffer())
  }
  const [values, baseline] = await Promise.all([decode(data.samples), decode(data.scenario?.baseline.samples)])
  if (version !== mapVersion) return
  const project = point => map.options.crs.project(L.latLng(point))
  const [southwest, northeast] = data.bounds.map(project)
  qualitySamples = {width, height, values, baseline, southwest, northeast, layer, vegetation}
}
function showMapValue(event) {
  if (!qualitySamples || drawing) return
  const {width, height, values, baseline, southwest, northeast, layer, vegetation} = qualitySamples
  const {x, y} = map.options.crs.project(event.latlng)
  const col = Math.floor(width * (x - southwest.x) / (northeast.x - southwest.x))
  const row = Math.floor(height * (northeast.y - y) / (northeast.y - southwest.y))
  const value = col >= 0 && col < width && row >= 0 && row < height
    ? values.getFloat32(4 * (row * width + col), true)
    : NaN
  if (!Number.isFinite(value)) {
    qualityTooltip.remove()
    return
  }
  const label = document.createElement('span')
  const digits = vegetation ? 3 : 1
  const original = baseline?.getFloat32(4 * (row * width + col), true)
  const comparison = Number.isFinite(original)
    ? `${original.toFixed(digits)} → ${value.toFixed(digits)} (Δ ${signed(value - original, digits)})`
    : value.toFixed(digits)
  label.textContent = `${layer} · ${comparison}${vegetation ? '' : '/100'}`
  qualityTooltip.setLatLng(event.latlng).setContent(label).addTo(map)
}
map.on('mousemove click', showMapValue)
map.on('zoomstart dragstart', () => qualityTooltip.remove())
// Touch browsers can synthesize mouseleave immediately after a tap.
$('map').addEventListener('pointerleave', event => {
  if (event.pointerType === 'mouse') qualityTooltip.remove()
})

const scenarioFactors = {
  ph: ['Soil pH', 'pH change', -14, 14, 0.01, 'The shift applies to every available depth. Type a larger shift to extend the slider range.'],
  temperature: ['Temperature', 'Temperature change (°C)', -30, 30, 0.1, 'The same change applies to each day in the active crop window.'],
  irrigation: ['Irrigation', 'Seasonal irrigation', 0, 100000, 1, 'Use 0 for rain only. With unknown baseline irrigation, the original score uses soil and temperature.'],
  texture: ['Soil texture fit', 'Texture suitability (%)', 0, 100, 1, 'Hypothetical texture preference fit. This is a sensitivity value, not a new texture class.'],
  salinity: ['Soil salinity', 'ECe', 0, 100, 0.1, 'Absolute saturated-paste ECe in dS/m. Crop-specific reference thresholds are applied when available.'],
  land_cover: ['Land availability', 'Land availability', 0, 1, 1, 'Use 0 to assume the field is unavailable or 1 to assume it is available.'],
  soil_moisture: ['Soil moisture', 'Volumetric moisture', 0, 1, 0.001, 'ERA5-Land volumetric soil moisture context. No crop-specific threshold is calibrated.'],
  precipitation: ['Precipitation', 'Seasonal precipitation (mm)', 0, 10000, 1, 'Hypothetical seasonal precipitation. Irrigation is added to gross supply.'],
  radiation: ['Solar radiation', 'Radiation change (MJ/m²/day)', -30, 30, 0.1, 'Shifts each daily radiation reading and recalculates crop evapotranspiration demand.'],
  elevation: ['Elevation', 'Elevation (m)', -100, 9000, 1, 'Context-only point elevation sensitivity. No crop threshold is calibrated.'],
  slope: ['Slope', 'Slope (degrees)', 0, 90, 0.1, 'Context-only field slope sensitivity. No crop threshold is calibrated.'],
  lst: ['LST', 'Land surface temperature (°C)', -50, 80, 0.1, 'Context-only MOD11A2-style surface temperature sensitivity.'],
  actual_evapotranspiration: ['Actual evapotranspiration', 'Actual ET (mm)', 0, 10000, 1, 'Context-only MOD16-style seasonal evapotranspiration sensitivity.'],
}
const indicesForReport = ['NDVI', 'EVI', 'NDMI', 'SAVI']
for (const index of indicesForReport) {
  scenarioFactors[index] = [index, `${index} change`, -2, 2, 0.001, 'This changes the satellite reading only. Crop suitability uses soil and climate inputs.']
}
function scenarioRow(id, key, onChange, onRemove) {
  const element = $('whatIfRow').content.firstElementChild.cloneNode(true)
  const factor = element.querySelector('select')
  const factorLabel = element.querySelector('.what-if-factor')
  const amount = element.querySelector('[name="amount"]')
  const sliderLabel = element.querySelector('.what-if-slider label')
  const entry = element.querySelector('[name="exactAmount"]')
  const unit = element.querySelector('.what-if-entry span')
  const entryError = element.querySelector('.what-if-error')
  const [low, high] = element.querySelectorAll('.what-if-range span')
  const remove = element.querySelector('.what-if-remove')
  const help = element.querySelector('.what-if-help')
  let active = null
  amount.id = id + 'Amount'
  sliderLabel.htmlFor = amount.id
  entryError.id = id + 'EntryError'
  entry.setAttribute('aria-describedby', entryError.id)
  function showEntryError(message) {
    entryError.textContent = message
    entry.setAttribute('aria-invalid', String(Boolean(message)))
  }
  function updateReadout(updateEntry = true) {
    const value = amount.valueAsNumber
    amount.setAttribute('aria-valuetext', scenarioValue(factor.value, value))
    if (updateEntry) {
      entry.value = factor.value === 'irrigation' ? String(value) : scenarioNumber(factor.value, value)
      showEntryError('')
    }
  }
  function syncSliderBounds(value = 0) {
    let [, , min, max] = scenarioFactors[factor.value]
    if (factor.value === 'ph') {
      max = Math.max(1, Math.ceil(Math.abs(value)))
      min = -max
    }
    Object.assign(amount, {min, max})
    low.textContent = scenarioValue(factor.value, min)
    high.textContent = scenarioValue(factor.value, max)
  }
  function configureSlider() {
    const [, label, , , step, description] = scenarioFactors[factor.value]
    sliderLabel.textContent = label
    entry.setAttribute('aria-label', `${label} value${factor.value === 'irrigation' ? ' (m³/ha)' : ''}`)
    entry.inputMode = factor.value === 'irrigation' ? 'numeric' : 'text'
    unit.hidden = factor.value !== 'irrigation'
    syncSliderBounds()
    Object.assign(amount, {step, value: '0'})
    updateReadout()
    help.textContent = description
  }
  factor.onchange = () => {
    const hadScenario = active !== null
    active = null
    configureSlider()
    onChange(hadScenario)
  }
  function scheduleScenario(value) {
    if (active?.factor === factor.value && active.value === value) return
    active = {factor: factor.value, value}
    onChange(true)
  }
  amount.oninput = () => {
    updateReadout()
    scheduleScenario(amount.valueAsNumber)
  }
  function readEntry(commit = false) {
    const raw = entry.value.trim().replace(/^−/, '-').replace(',', '.')
    if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(raw)) {
      const incomplete = /^[+-]?\.?$/.test(raw)
      showEntryError(commit || !incomplete ? 'Enter a number.' : '')
      return
    }
    const value = Number(raw)
    const [, , min, max, step] = scenarioFactors[factor.value]
    if (value < min || value > max) {
      showEntryError(`Use a value from ${scenarioValue(factor.value, min)} to ${scenarioValue(factor.value, max)}.`)
      return
    }
    if (Math.abs(Math.round(value / step) * step - value) > 1e-9) {
      showEntryError(`Use increments of ${step}.`)
      return
    }
    showEntryError('')
    syncSliderBounds(value)
    amount.value = String(value)
    updateReadout(commit)
    if (!commit) scheduleScenario(amount.valueAsNumber)
  }
  entry.oninput = () => readEntry()
  entry.onblur = () => {
    if (!entryError.textContent) readEntry(true)
  }
  entry.onkeydown = event => {
    if (event.key === 'Enter') {
      event.preventDefault()
      readEntry(true)
    }
  }
  remove.onclick = onRemove
  return {
    element,
    factor,
    amount,
    remove,
    get active() { return active },
    configure(options) {
      const current = factor.value || key
      if (options.join() !== [...factor.options].map(option => option.value).join()) {
        factor.replaceChildren(...options.map(name => new Option(scenarioFactors[name][0], name)))
        factor.value = current
      }
      factorLabel.hidden = options.length === 1 && remove.hidden
      if (!amount.hasAttribute('min')) configureSlider()
    },
  }
}

function scenarioControls(id, apply) {
  const host = $(id)
  host.append($('whatIfTemplate').content.cloneNode(true))
  host.hidden = true
  const list = host.querySelector('.what-if-rows')
  const add = host.querySelector('.what-if-add')
  const reset = host.querySelector('.what-if-reset')
  const status = host.querySelector('.what-if-status')
  const rows = []
  let factors = []
  let rowId = 0
  let timer
  function selection() {
    const adjustments = rows.flatMap(row => row.active ? [row.active] : [])
    if (adjustments.length < 2) return adjustments[0] ?? null
    return {adjustments}
  }
  function reconcile() {
    const used = new Set(rows.map(row => row.factor.value))
    for (const row of rows) {
      row.remove.hidden = rows.length === 1
      row.configure(factors.filter(key => key === row.factor.value || !used.has(key)))
    }
    add.hidden = rows.length >= factors.length
    reset.hidden = rows.length < 2 && !selection()
  }
  function update(changed) {
    reconcile()
    if (changed && timer == null) {
      timer = setTimeout(() => {
        timer = null
        apply(selection())
      }, 150)
    }
  }
  function append(key) {
    const row = scenarioRow(id + (++rowId), key, update, () => {
      rows.splice(rows.indexOf(row), 1)
      row.element.remove()
      update(Boolean(row.active))
      if (!add.hidden) add.focus()
    })
    row.configure(factors)
    rows.push(row)
    list.append(row.element)
    reconcile()
    return row
  }
  function clear() {
    clearTimeout(timer)
    timer = null
    rows.length = 0
    list.replaceChildren()
    status.textContent = ''
    if (factors.length) append(factors[0])
  }
  add.onclick = () => {
    const available = factors.find(key => !rows.some(row => row.factor.value === key))
    if (available) append(available).amount.focus()
  }
  reset.onclick = () => {
    clear()
    rows[0]?.amount.focus()
    apply(null)
  }
  return {
    status,
    clear,
    configure(available) {
      if (factors.join() === available.join()) return
      factors = available
      host.hidden = !factors.length
      for (let i = rows.length - 1; i >= 0; i--) {
        if (!factors.includes(rows[i].factor.value)) {
          rows[i].element.remove()
          rows.splice(i, 1)
        }
      }
      if (!rows.length && factors.length) append(factors[0])
      else reconcile()
    },
    get active() { return selection() },
  }
}
const mapScenario = scenarioControls('mapWhatIf', () => refreshFieldMap({keepLayer: true}))
const signed = (value, digits = 1) => (value > 0 ? '+' : '') + value.toFixed(digits)
function scenarioValue(factor, value) {
  if (factor === 'irrigation') return `${fmt(value)} m³/ha`
  if (factor === 'land_cover') return value >= 0.5 ? 'Available' : 'Unavailable'
  if (factor === 'soil_moisture') return `${value.toFixed(3)} m³/m³`
  if (factor === 'texture') return `${Math.round(value)}%`
  if (factor === 'salinity') return `${value.toFixed(1)} dS/m`
  if (factor === 'precipitation') return `${fmt(value)} mm`
  if (factor === 'radiation') return `${signed(value, 1)} MJ/m²/day`
  if (factor === 'elevation') return `${Math.round(value)} m`
  if (factor === 'slope') return `${value.toFixed(1)}°`
  if (factor === 'lst') return `${signed(value, 1)} °C`
  if (factor === 'actual_evapotranspiration') return `${fmt(value)} mm`
  return scenarioNumber(factor, value) + (factor === 'temperature' ? ' °C' : '')
}
function scenarioNumber(factor, value) {
  if (factor === 'temperature') return signed(value, 1)
  return signed(value, factor === 'ph' ? 2 : 3)
}
function scenarioLabel({factor, value}) {
  return `${scenarioFactors[factor][0]} ${scenarioValue(factor, value)}`
}
function scenarioItems(scenario) {
  return scenario?.adjustments ?? (scenario ? [scenario] : [])
}

function updateMapMonths(preferred) {
  const select = $('fieldMapMonth')
  select.replaceChildren(...mapTask.months.map(month => {
    const cached = mapTask.cached_months.includes(month)
    const option = new Option(month + (cached ? ' · saved' : ''), month)
    option.disabled = !cached && !mapTask.downloadable_months.includes(month)
    return option
  }))
  select.value = preferred || mapTask.cached_months.at(-1) || mapTask.downloadable_months.at(-1) || ''
}
function showFieldMap(task) {
  mapTask = task
  mapScenario.clear()
  $('fieldMapView').value = 'change'
  const select = $('fieldMapLayer')
  select.replaceChildren()
  for (const [label, choices, suffix] of [
    ['Crop suitability · combined', task.crops, ' · combined'],
    ['Crop suitability · soil pH', task.crops, ''],
    ['Sentinel-2 vegetation indices', task.indices, ''],
  ]) {
    if (!choices.length) continue
    const group = document.createElement('optgroup')
    group.label = label
    group.append(...choices.map(choice => new Option(choice + suffix, choice + suffix)))
    select.append(group)
  }
  if (task.cached_months.length) select.value = 'NDVI'
  updateMapMonths()
  $('fieldMap').hidden = false
  $('openFieldMap').setAttribute('aria-expanded', 'true')
  $('fieldMapLayer').disabled = false
  refreshFieldMap()
}
async function refreshFieldMap({keepLayer = false} = {}) {
  if (!mapTask) return
  const version = ++mapVersion
  const selection = $('fieldMapLayer').value
  const combined = selection.endsWith(' · combined')
  const layer = selection.split(' · ')[0]
  const month = $('fieldMapMonth').value
  const vegetation = mapTask.indices.includes(layer)
  const needsScene = vegetation && !mapTask.cached_months.includes(month)
  const status = $('fieldMapStatus')
  mapScenario.configure(vegetation ? (needsScene ? [] : [layer]) :
    combined ? ['ph', 'temperature', 'irrigation', 'salinity'] : layer ? ['ph'] : [])
  const scenario = mapScenario.active
  if (!keepLayer) clearMapLayer()
  $('fieldMapMonthWrap').hidden = !vegetation
  $('fieldMapMonth').disabled = false
  $('fieldMapDownload').hidden = !needsScene || !month
  $('fieldMapDownload').disabled = false
  if (needsScene) {
    const soilMessage = mapTask.crops.length ? '' : ' Soil pH maps become available after soil data is collected.'
    status.textContent = (month ? 'Download imagery for the selected month.' : 'Imagery is unavailable for this season yet.') + soilMessage
    return
  }
  if (!keepLayer) status.textContent = 'Loading map layer…'
  try {
    const params = new URLSearchParams({layer, ...(vegetation ? {month} : {})})
    if (combined) {
      if (!$('water').validity.valid) {
        status.textContent = 'Correct the irrigation amount in Planting inputs.'
        return
      }
      params.set('mode', 'combined')
      if ($('fertilityMode').value) params.set('fertility_mode', $('fertilityMode').value)
      if ($('water').value) params.set('irrigation_m3_ha', number('water'))
      else if ($('rainOnlyRank').checked) params.set('irrigation_m3_ha', 0)
      if (!$('salt').validity.valid) {
        status.textContent = 'Correct the soil salinity in Planting inputs.'
        return
      }
      const {salinity, salinity_method} = readSalinity()
      if (salinity != null) {
        params.set('salinity', salinity)
        params.set('salinity_method', salinity_method)
      }
    }
    if (scenario?.adjustments) {
      params.set('scenario_group', JSON.stringify(scenario))
    } else if (scenario) {
      params.set('scenario_factor', scenario.factor)
      params.set('scenario_value', scenario.value)
    }
    const data = await request(`/field-map/${mapTask.key}/layer?${params}`)
    if (version !== mapVersion) return
    if (scenario && !data.scenario?.change) {
      throw new Error('This EarthLab server needs an update to display What if scenarios.')
    }
    qualitySamples = null
    let basis = vegetation
      ? `Sentinel-2 · ${data.date?.slice(0, 10) || month} · 20 m. Higher values indicate a higher index.`
      : 'SoilGrids · 250 m · pH at 0–60 cm. This layer rates pH fit only. Yield, salinity and water are outside this score.'
    if (combined) {
      const waterFit = data.factors.Water
      const assumedRain = !$('water').value && $('rainOnlyRank').checked &&
        !scenarioItems(scenario).some(item => item.factor === 'irrigation')
      const water = waterFit == null
        ? `Irrigation unknown. Rain-only gap ${data.water_gap_mm?.join('–') ?? '—'} mm.`
        : assumedRain ? `Rain-only scenario · Water fit ${waterFit}/100.`
        : `Water fit ${waterFit}/100 with ${fmt(data.irrigation_m3_ha)} m³/ha irrigation.`
      const saltFit = data.factors['Soil salinity']
      const evidence = data.salinity_evidence
      const salt = saltFit == null ? 'Soil salinity not scored.' :
        `Soil salinity fit ${saltFit}/100 (ECe ${evidence.field_ec_e} dS/m).` +
        (evidence.input === 'gis' ? ' GIS estimate · 2024 · 0–30 cm · 1 km.' : '')
      const cover = data.land_cover_evidence?.requires_site_verification
        ? ' · Bare or sparse cover mapped. Suitability for cultivation is unverified.'
        : ''
      const fertility = data.fertility_evidence
      const fertilityText = fertility?.mode ? ` Topsoil fertility: ${fertility.rating_pct == null ? "—" : fertility.rating_pct + "/100"}. ${fertility.note}` : ''
      basis = `Combined historical score. Temperature fit ${data.factors.Temperature}/100. ${water} ${salt}${cover} Soil pH varies by mapped cell. Other factors apply across the field.${fertilityText}`
    }
    const range = data.image ? ` Field values ${data.min} to ${data.max}. ${fmt(Math.round(data.coverage * 100))}% coverage.` : ' No usable pixels inside the field.'
    const baseline = data.scenario?.baseline
    const comparison = data.scenario ? `What if · ${scenarioItems(data.scenario.input).map(scenarioLabel).join(' · ')}. ` +
      (baseline.min == null ? '' : `Baseline range ${baseline.min} to ${baseline.max}. `) : ''
    const change = data.scenario?.change
    const digits = vegetation ? 3 : 1
    const unit = vegetation ? '' : ' points'
    const impact = change?.min == null ? '' : change.min === 0 && change.max === 0
      ? ' Change at the displayed precision: 0.'
      : ` Change across the field: ${signed(change.min, digits)} to ${signed(change.max, digits)}${unit}.`
    function drawView() {
      if (version !== mapVersion) return
      const difference = change && $('fieldMapView').value === 'change'
      const display = difference ? change : data
      qualityOverlay.clearLayers()
      qualityTooltip.remove()
      if (display.image) {
        L.imageOverlay(display.image, data.bounds, {alt: `${layer} field zones`}).addTo(qualityOverlay)
      }
      paint()
      $('fieldMapRamp').replaceChildren(...display.palette.map(color => {
        const swatch = document.createElement('span')
        swatch.style.backgroundColor = color
        return swatch
      }))
      $('fieldMapLow').textContent = difference ? 'Decreased' : vegetation ? '−1 · Lower index' : '0 · Lower suitability'
      $('fieldMapNeutral').hidden = !difference
      $('fieldMapHigh').textContent = difference ? 'Increased' : vegetation ? '+1 · Higher index' : '100 · Higher suitability'
      $('fieldMapLegend').hidden = !display.image
    }
    $('fieldMapViewWrap').hidden = !change?.image
    $('fieldMapView').onchange = drawView
    drawView()
    status.textContent = comparison + basis + range + impact
    if (data.samples && typeof DecompressionStream !== 'undefined') {
      try {
        await loadMapSamples(data, layer, vegetation, version)
        if (version === mapVersion && qualitySamples) {
          status.textContent += ' Hover or tap a zone to see its value.'
        }
      } catch {
        if (version === mapVersion) status.textContent += ' Point values are unavailable in this browser.'
      }
    }
  } catch (e) {
    if (version === mapVersion) status.textContent = e.message
  }
}
$('openFieldMap').onclick = async () => {
  if (!$('fieldMap').hidden) {
    closeFieldMap()
    paint()
    return
  }
  const version = ++mapVersion
  try {
    const task = await request('/field-map/task', {
      points: field.points, season: $('season').value, pilot_example: !!field.pilot_example,
    })
    if (version === mapVersion) showFieldMap(task)
  } catch (e) {
    if (version === mapVersion) error(e)
  }
}
$('fieldMapLayer').onchange = $('fieldMapMonth').onchange = refreshFieldMap
for (const id of ['water', 'salt', 'saltMethod', 'unknown', 'rainOnlyRank', 'fertilityMode']) {
  $(id).addEventListener('change', () => {
    if (mapTask && $('fieldMapLayer').value.endsWith(' · combined')) {
      refreshFieldMap({keepLayer: true})
    }
  })
}
$('fieldMapDownload').onclick = async () => {
  const version = ++mapVersion
  const month = $('fieldMapMonth').value
  $('fieldMapDownload').disabled = true
  $('fieldMapStatus').textContent = 'Finding and preparing a usable Sentinel-2 scene…'
  try {
    const task = await request(`/field-map/${mapTask.key}/sentinel/${month}`, {})
    if (version !== mapVersion) return
    mapTask = task
    updateMapMonths(month)
    refreshFieldMap()
  } catch (e) {
    if (version !== mapVersion) return
    $('fieldMapStatus').textContent = e.message
    $('fieldMapDownload').disabled = false
  }
}

function draw(active) {
  drawing = active
  if (active) closeFieldMap()
  corners = []
  $('drawing').hidden = !active
  $('map').style.cursor = active ? 'crosshair' : ''
  $('draw').disabled = active
  for (const id of ['submit', 'save', 'downloadReport', 'sampleDemo', 'openFieldMap']) $(id).disabled = active || !field.points.length
  renderCollection()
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
function askFieldName() {
  return new Promise(resolve => {
    modal('Name your field', `<form id="nameRegionForm">
      <label>Field name<span class="control"><input id="regionName" maxlength="48" required></span></label>
      <p>Give this area a name. Data is downloaded only when you select Download field data.</p>
      <button class="primary">Use this name</button></form>`)
    $('regionName').focus()
    dialog.addEventListener('close', () => resolve(null), {once: true})
    $('regionName').oninput = () => $('regionName').setCustomValidity('')
    $('nameRegionForm').onsubmit = event => {
      event.preventDefault()
      const name = $('regionName').value.trim()
      if (!name) {
        $('regionName').setCustomValidity('Enter a field name.')
        $('regionName').reportValidity()
        return
      }
      resolve(name)
      dialog.close()
    }
  })
}
$('finish').onclick = async () => {
  const points = corners.slice()
  try {
    const { ha, salinity_gis } = await request('/area', { points })
    const name = await askFieldName()
    if (!name) return
    load({
      points,
      ha,
      name,
      selected_crops: read().selected_crops,
      season: $('season').value,
      water: null,
      budget: null,
      salinity: null,
      salinity_gis,
    })
  } catch (e) {
    $('hint').textContent = e.message
  }
}

function showGisSalinity(element, salinity) {
  element.hidden = !salinity
  if (!salinity) return
  element.textContent = Number.isFinite(salinity.ece_ds_m) ?
    `GIS estimate · ${salinity.ece_ds_m} dS/m · ${salinity.year} · ${salinity.depth_cm.join('–')} cm · ${salinity.resolution_m / 1000} km` :
    'GIS salinity unavailable for this field.'
}

function snapshot() {
  const selected = $('season').value
  const downloaded = collection.snapshots[selected]?.data
  const data = downloaded ?? field.snapshot
  const salinity = data?.salinity_gis ?? field.salinity_gis ?? field.snapshot?.salinity_gis
  showGisSalinity($('gisSalinity'), salinity)
  const season = downloaded != null || selected === (field.snapshotSeason ?? field.season)
  const stats = [
    ['layers', 'Land cover', data?.land_cover ?? field.snapshot?.land_cover ?? 'Unknown'],
    ['sprout', 'Topsoil pH', data?.ph ?? field.snapshot?.ph ?? 'Unknown'],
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
$('season').onchange = () => {
  closeFieldMap()
  paint()
  collectionVersion++
  snapshot()
  renderCollection()
  refreshCollectionSnapshot()
}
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
  $('analysis').hidden = true
  map.invalidateSize()
  window.scrollTo(0, 0)
}
function load(saved) {
  closeFieldMap()
  collectionVersion++
  clearTimeout(collection.timer)
  collection = {jobs: null, snapshots: {}}
  // Legacy saved pilots may contain fictional inputs.
  if (saved.pilot_example && !saved.screeningVersion) saved = {...saved, water:null, budget:null, salinity:null}
  field = {...saved, screeningVersion:1}
  $('fertilityMode').value = field.fertility_mode ?? ''
  restoreCrops(field.selected_crops)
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
  if (field.salinity_gis == null && field.snapshot?.salinity_gis == null) {
    const loaded = field
    request('/area', {points: loaded.points}).then(({salinity_gis}) => {
      if (field !== loaded) return
      loaded.salinity_gis = salinity_gis
      snapshot()
    }).catch(() => {})
  }
  draw(false)
  refreshCollection()
  center()
}
$('reset').onclick = async () => {
  try { load({...await request('/demo'), water:null, budget:null, salinity:null}); view(tiles) } catch (e) { error(e) }
}
$('revise').onclick = $('back').onclick = $('plannerNav').onclick = edit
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
function countCrops() {
  const all = $('cropChoices').querySelectorAll('input')
  const ready = Array.from(all).filter(input => !input.disabled)
  $('count').textContent = ready.length + ' of ' + all.length + ' ready · ' + ready.filter(input => input.checked).length + ' selected'
}
function restoreCrops(selected) {
  for (const input of $('cropChoices').querySelectorAll('input')) {
    input.checked = !input.disabled && (!selected || selected.includes(input.value))
  }
  countCrops()
}
$('selectReady').onclick = () => restoreCrops()
$('cropChoices').onchange = countCrops
const cropOptionsReady = request('/crop-options').then(options => {
  for (const option of options.sort((a,b) => Number(b.ready) - Number(a.ready))) {
    const label = document.createElement('label')
    const input = document.createElement('input')
    input.type = 'checkbox'
    input.value = option.crop
    input.disabled = !option.ready
    label.append(input, ' ' + option.crop)
    if (option.ready) {
      $('cropChoices').append(label)
    } else {
      const details = document.createElement('details')
      const summary = document.createElement('summary')
      const reason = document.createElement('p')
      summary.append(input, ' ' + option.crop + ' (Not ready)')
      reason.textContent = 'Missing: ' + option.missing.join(', ') + '.'
      details.append(summary, reason)
      $('cropChoices').append(details)
    }
  }
  restoreCrops(field.selected_crops)
})
function readSalinity() {
  const salinity = $('unknown').checked || !$('salt').value ? null : Number($('salt').value)
  return {salinity, salinity_method: salinity == null ? null : $('saltMethod').value}
}

function read() {
  return {
    points: field.points,
    season: $('season').value,
    water: $('water').value ? number('water') : null,
    budget: $('budget').value ? number('budget') : null,
    selected_crops: [...$('cropChoices').querySelectorAll('input:checked')].map(input => input.value),
    ...readSalinity(),
    fertility_mode: $('fertilityMode').value || null,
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
    downloadJSON(report, 'earthlab-field-report.json')
  } catch (e) {
    error(e)
  }
}

function downloadJSON(report, filename) {
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type: 'application/json'}))
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.append(link)
    link.click()
    link.remove()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
}

let collectionVersion = 0
let collection = {jobs: null, snapshots: {}}
const collectionActive = new Set(['running', 'pausing', 'paused', 'deleting'])

function renderCollection() {
  const seasons = [...$('season').options].map(option => option.value)
  const states = seasons.map(season => collection.jobs?.[season]?.state)
  const waitingForArchive = seasons.some(season => collection.jobs?.[season]?.archive_ready_on)
  const retryable = seasons.some(season => {
    const job = collection.jobs?.[season]
    return job?.state === 'partial' && !job.archive_ready_on
  })
  const complete = seasons.every(season => {
    const job = collection.jobs?.[season]
    return job?.state === 'collected' && !job.needs_salinity && !job.needs_soil
  })
  const active = states.some(state => collectionActive.has(state))
  const button = $('collect')
  button.disabled = drawing || !field.points.length || collection.starting ||
    (!collection.jobs && !collection.error) || complete || active
  button.textContent = complete ? 'All seasons downloaded' : 'Download field data'
  if (!field.points.length) return

  let status = 'Select Download field data to collect all listed seasons.'
  if (collection.starting) status = 'Starting collection…'
  else if (collection.error) status = 'Could not confirm collection. Check Downloads or retry.'
  else if (!collection.jobs) status = 'Checking downloaded seasons…'
  else if (complete) status = 'Field data for all seasons is saved on the server.'
  else if (states.includes('running')) status = 'Collecting field data… Manage it in Downloads.'
  else if (states.includes('pausing')) status = 'Pausing after the current request…'
  else if (states.includes('deleting')) status = 'Deleting field data…'
  else if (states.includes('paused')) status = 'Collection paused. Continue in Downloads.'
  else if (states.includes('failed')) status = 'Collection failed. You can retry collection.'
  else if (states.includes('interrupted')) status = 'Collection interrupted. You can retry collection.'
  else if (retryable) status = 'Some seasonal data is unavailable. You can retry collection.'
  else if (waitingForArchive) status = 'The weather archive is still filling for the latest season. See Downloads for coverage.'
  else if (field.pilot_example && $('season').value === '2024') status = 'Pilot data is included. Select Analyze field.'
  $('collectionStatus').textContent = status
}

async function refreshCollectionSnapshot() {
  const current = collection
  const season = $('season').value
  const job = current.jobs?.[season]
  if (!['collected', 'partial'].includes(job?.state)) return
  const existing = current.snapshots[season]
  if (existing?.job === job) return
  const entry = {job, data: existing?.data}
  current.snapshots[season] = entry
  try {
    entry.data = await request(`/downloads/${job.field_id}/snapshot`)
    if (current === collection && current.snapshots[season] === entry) snapshot()
  } catch {
    if (current.snapshots[season] === entry) delete current.snapshots[season]
  }
}

function updateCollection(jobs) {
  for (const [season, job] of Object.entries(jobs)) {
    const prior = collection.jobs?.[season]
    if (prior?.state === job.state && prior.field_id === job.field_id &&
        prior.archive_ready_on === job.archive_ready_on &&
        prior.needs_salinity === job.needs_salinity && prior.needs_soil === job.needs_soil) jobs[season] = prior
    if (['missing', 'deleting'].includes(job.state)) delete collection.snapshots[season]
  }
  collection.jobs = jobs
  collection.error = false
  renderCollection()
  snapshot()
  refreshCollectionSnapshot()
  if (Object.values(jobs).some(job => collectionActive.has(job.state))) {
    collection.timer = setTimeout(refreshCollection, 1000)
  }
}

async function refreshCollection() {
  if (!field.points.length || collection.starting) return
  const current = collection
  clearTimeout(current.timer)
  const check = current.check = {}
  try {
    const jobs = await request('/downloads/status', {points: field.points})
    if (current === collection && current.check === check) updateCollection(jobs)
  } catch {
    if (current !== collection || current.check !== check) return
    current.error = true
    renderCollection()
    if (Object.values(current.jobs ?? {}).some(job => collectionActive.has(job.state))) {
      current.timer = setTimeout(refreshCollection, 1000)
    }
  }
}

async function collectField() {
  if ($('collect').disabled) return
  const current = collection
  if (!field.name?.trim()) {
    const name = await askFieldName()
    if (!name || current !== collection) return
    field.name = name
    $('name').textContent = name
  }
  current.starting = true
  current.check = null
  clearTimeout(current.timer)
  renderCollection()
  try {
    const jobs = await request('/downloads', {points: field.points, name: field.name})
    if (current !== collection) return
    current.starting = false
    updateCollection(jobs)
  } catch {
    if (current !== collection) return
    current.starting = false
    current.error = true
    renderCollection()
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
      '<button class="outline">' + icon('bookmark') + '<span class="saved-name"></span></button>'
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

function priceSource(row) {
  if (!row) return 'No comparable price available'
  if (row.source === 'WHOLESALE_SNAPSHOT') {
    const date = /^\d{4}-\d{2}-\d{2}$/.test(row.observed_on || '') ? row.observed_on : 'dated quote'
    const product = row.crop === 'common_bean' ? ' · dry seed only; not green pods' : ''
    return 'Wholesale scenario · ' + date + ' · not a monthly/farm-gate price' + product
  }
  const source = row.source === 'SIAT_3783' ? 'SIAT · Khorezm markets' : 'FAOSTAT · Uzbekistan producers'
  const month = new Date(2000, Number(row.sale_month) - 1).toLocaleString('en', {month:'long'})
  return source + ' · ' + month + ' median · ' + row.years.split('|').join(', ') + (row.price_kind === 'sparse_monthly_history' ? ' · sparse sample' : '')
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
    const lostTonnes = Math.max(0, c.tonnes - tonnes)
    const lostRevenue = Math.max(0, c.base_revenue - revenue)
    return { ...c, tonnes, price, revenue, margin, lostTonnes, lostRevenue }
  })
  const eligible = rows
    .filter((c) => c.suitable && c.affordable)
    .sort((a, b) => b.margin - a.margin)
  $('outcome').textContent = !eligible.length
    ? 'No selected crop clears both checks. Review the reasons below.'
    : eligible[0].margin <= 0
      ? 'No eligible crop has a positive sample gross margin.'
      : eligible[0].name +
        (eligible.length === 1
          ? ' alone meets the sample conditions and budget.'
          : ' has the higher sample gross margin among eligible crops.')
  if (!rows.length) $('outcome').textContent = comparison.insufficient_evidence.length
    ? 'Insufficient evidence for a crop comparison.' : 'Select at least one available crop.'
  if (comparison.insufficient_evidence.length)
    $('outcome').textContent += ' Missing evaluated rules: ' + comparison.insufficient_evidence.join(', ') + '.'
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
    ${line('Scenario price', money(c.price) + '/t')}
    <p>${priceSource(c.price_benchmark)}</p>
    ${line('Expected field revenue', money(c.revenue))}
    ${line('Yield loss vs base', fmt(c.lostTonnes * comparison.ha) + ' t total')}
    ${line('Revenue loss vs base', money(c.lostRevenue))}
    ${line('Variable cash costs', money(c.cash))}
    <p>Illustrative only. All costs (${money(c.cost)}/ha) are paid before sale. Margin assumes the displayed harvest even if the crop fails a check. Fixed costs excluded.</p>
    </article>`,
    )
    .join('')
}
;[...$('modes').children].forEach(
  (button, index) => (button.onclick = () => scenario(index)),
)
const analysisScenario = scenarioControls('analysisWhatIf', updateAnalysisScenario)
let analysisInput
let analysisReport
let analysisVersion = 0
let comparisonRows = []
let gaezV5Version = 0
let gaezV5Busy = false
let gaezV5Report = null
const comparisonMargins = new Map()

function renderCropComparison({reorder = true} = {}) {
  const criterion = $('comparisonCriterion').value
  const economicBasis = $('comparisonEconomicBasis').value
  $('comparisonEconomicControl').hidden = criterion !== 'economics'
  $('comparisonMarginHead').textContent = economicBasis === 'historical' ? 'Historical margin (UZS/ha)' : 'Scenario margin (UZS/ha)'
  // An agronomic What if does not predict yield or price; economics stays unchanged.
  const gaezRows = new Map((gaezV5Report?.crops || []).map(row => [row.crop, row]))
  const rankedRows = comparisonRows.map(row => ({...row, gaez_v5_score: gaezRows.get(row.crop)?.score ?? null}))
  const {basis, entries} = EarthLabComparison.rank(rankedRows, criterion, economicBasis, comparisonMargins)
  const sameFactors = comparisonRows.every(row =>
    Object.keys(row.factors).filter(key => row.factors[key] != null).sort().join('|') ===
    Object.keys(comparisonRows[0].factors).filter(key => comparisonRows[0].factors[key] != null).sort().join('|'))
  const explanations = {
    gaez_v5: 'Official GAEZ v5 historical suitability, separate from EarthLab. What-if changes do not alter this reference.',
    suitability: sameFactors
      ? 'Higher historical screening score first. Not a yield forecast.'
      : 'Higher screening score first. Scored factors differ; results are not directly comparable.',
    water: basis === 'modelled'
      ? 'Lowest modelled total seasonal water demand first. Reference-only values are not ranked.'
      : 'No modelled water estimates. Ranking uses the midpoint of the seasonal reference range, not field-specific demand.',
    economics: economicBasis === 'historical'
      ? 'Historical margins use each case’s original price, yield and costs. Years and locations differ; these are not current profit forecasts.'
      : 'Scenario margin = yield × sale price − variable costs. Open crop cards to enter costs and verify yield and price. Incomplete scenarios are unranked.',
  }
  $('comparisonExplanation').textContent = explanations[criterion]
  for (const [key, id] of [['suitability','comparisonSuitabilityHead'], ['gaez_v5','comparisonGaezV5Head'], ['water','comparisonWaterHead'], ['economics','comparisonMarginHead']]) {
    $(id).setAttribute('aria-sort', criterion === key ? (key === 'water' ? 'ascending' : 'descending') : 'none')
  }
  const body = $('comparisonRows')
  body.replaceChildren()
  const top = entries[0]?.value
  const leader = entries.filter(entry => top != null && entry.value === top)
  for (const {row, value} of entries) {
    const tr = document.createElement('tr')
    if (value == null) tr.classList.add('comparison-unranked')
    if (value != null && value === top && !(['suitability', 'gaez_v5'].includes(criterion) && value === 0))
      tr.classList.add('comparison-leader')
    const cell = (value, detail, heading = false) => {
      const el = document.createElement(heading ? 'th' : 'td')
      if (heading) el.scope = 'row'
      el.textContent = value
      if (detail) {
        const small = document.createElement('small')
        small.textContent = detail
        el.append(small)
      }
      tr.append(el)
      return el
    }
    cell(row.crop, row.status, true)
    cell(row.score == null ? '—' : fmt(row.score), criterion === 'suitability' && value == null ? 'Not ranked' : '')
    const official = gaezRows.get(row.crop)
    cell(official?.score == null ? '—' : fmt(official.score), official?.status === 'available' ? 'Historical GAEZ v5' : official?.status?.replaceAll('_', ' ') || '')
    const modelled = row.estimated_demand_mm
    const water = modelled != null ? fmt(modelled * 10) :
      EarthLabComparison.referenceWater(row) != null ? row.need_mm.map(v => fmt(v * 10)).join('–') : '—'
    cell(water, modelled != null ? 'Modelled demand' :
      water !== '—' ? (criterion === 'water' && value == null ? 'Reference range · Not ranked' : 'Reference range') : 'Unavailable')
    const price = row.price_benchmark
    const priceCell = cell(price ? fmt(Number(price.base_uzs_t)) : '—',
      price?.low_uzs_t && price?.high_uzs_t ? fmt(Number(price.low_uzs_t)) + '–' + fmt(Number(price.high_uzs_t)) : '')
    if (price) {
      const link = document.createElement('a')
      link.href = '/prices'
      link.textContent = price.source === 'WHOLESALE_SNAPSHOT' ? 'Wholesale scenario' :
        price.source === 'SIAT_3783' ? 'Regional market median' : 'Producer price median'
      link.title = priceSource(price)
      const small = document.createElement('small')
      small.append(link)
      if (price.observed_on) small.append(' · ' + price.observed_on)
      else if (price.years) {
        const month = new Date(2000, Number(price.sale_month) - 1).toLocaleString('en', {month:'long'})
        small.append(' · ' + month + ' · ' + price.years.replaceAll('|', ', '))
      }
      if (price.price_kind === 'sparse_monthly_history') small.append(' · Sparse sample')
      if (price.crop === 'common_bean' && price.source === 'WHOLESALE_SNAPSHOT') small.append(' · Dry beans')
      priceCell.append(small)
    }
    const margin = EarthLabComparison.metric(row, 'economics', economicBasis, comparisonMargins)
    cell(margin == null ? '—' : fmt(Math.round(margin)), margin == null ? 'Not ranked' :
      economicBasis === 'historical' ? 'Historical case' : 'Scenario margin')
    body.append(tr)
  }
  if (reorder) {
    const cards = new Map([...$('ranking').children].map(card => [card.dataset.crop, card]))
    entries.forEach(({row}, index) => {
      const card = cards.get(row.crop)
      if (card && $('ranking').children[index] !== card)
        $('ranking').insertBefore(card, $('ranking').children[index] || null)
    })
  }
  if (top == null) $('best').textContent = 'Insufficient data for this comparison'
  else if (criterion === 'suitability' && top === 0) $('best').textContent = 'No match in the screening range'
  else if (criterion === 'gaez_v5' && top === 0) $('best').textContent = 'No positive suitability in the selected GAEZ v5 scenario'
  else {
    const title = criterion === 'gaez_v5' ? 'Highest official GAEZ v5 suitability' : criterion === 'suitability' ? (analysisReport?.land_cover_evidence?.requires_site_verification ? 'Highest preliminary fit' : 'Highest model fit') :
      criterion === 'water' ? 'Lowest seasonal water demand' :
      economicBasis === 'historical' ? 'Highest historical case margin' : 'Highest scenario margin'
    $('best').textContent = title + ': ' + leader.map(entry => entry.row.crop).join(' & ')
  }
}
$('comparisonCriterion').addEventListener('change', () => renderCropComparison())
$('comparisonEconomicBasis').addEventListener('change', () => renderCropComparison())

function updateCropCard(card, base, row, compare, water) {
  const original = card.querySelector('.crop-score-original')
  original.hidden = !compare || base.score == null && row.score == null
  original.textContent = `${base.score ?? '—'} → `
  card.querySelector('.crop-score-current').textContent = row.score == null ? '—' : `${row.score} / 100`
  const delta = card.querySelector('.crop-score-delta')
  delta.hidden = !compare || row.score_delta == null
  delta.textContent = row.score_delta == null ? '' : `${signed(row.score_delta)} points`
  delta.dataset.direction = Math.sign(row.score_delta ?? 0)

  const condition = row.missing.length ? `Missing: ${row.missing.join(', ')}` :
    `Limiting factor: ${row.limiting.join(' & ')}`
  card.querySelector('.crop-condition').textContent = `${row.status} · ${condition}`
  const factors = card.querySelectorAll('.factors > div')
  factors.forEach((element) => {
    const key = element.dataset.factor
    const current = row.factors[key]
    element.hidden = current == null && base.factors[key] == null
    const baseline = base.factors[key]
    const value = element.querySelector('b')
    value.textContent = compare && baseline !== current ?
      `${baseline ?? 'Unknown'} → ${current ?? 'Unknown'}` : current ?? 'Unknown'
    const meter = element.querySelector('meter')
    meter.hidden = current == null
    meter.value = current ?? 0
  })
  card.querySelector('.crop-demand').textContent = row.estimated_demand_mm == null ?
    (row.need_mm ? 'Water score uses the seasonal reference range (complete radiation estimate unavailable).' :
      'Water demand unavailable. Daily radiation and temperature are required.') :
    `Water demand · ${row.estimated_demand_mm} mm from daily radiation, temperature and crop stage.`
  const gap = row.gap_mm && [...new Set(row.gap_mm)]
  card.querySelector('.crop-water-gap').textContent = gap ?
    `${water == null ? 'Rain-only gap' : 'Gross water gap'} · ${gap.join('–')} mm (${gap.map(v => fmt(Math.round(v * 10))).join('–')} m³/ha)` :
    'Water gap unavailable'
  card.querySelector('.crop-temperature').textContent = row.mean_active_c ?? 'Unknown'
  const fertility = row.direct_factor_evidence?.['Topsoil fertility (GAEZ reference)']
  const fertilityNote = card.querySelector('.crop-fertility')
  fertilityNote.hidden = !fertility?.mode
  const fragments = row.direct_factor_evidence?.['Topsoil coarse fragments (GAEZ reference)']
  fertilityNote.textContent = fertility?.mode ? [fertility.note, fragments?.note].filter(Boolean).join(' ') : ''
}

function showAnalysisScenario(report) {
  const comparison = report.scenario
  const factors = scenarioItems(comparison?.input).map(item => item.factor)
  const indices = factors.filter(key => indicesForReport.includes(key))
  const compareScores = factors.length > indices.length
  const compared = new Map(comparison?.crops.map(row => [row.crop, row]))
  const rows = compareScores ? comparison.crops : report.crops
  const water = compareScores ? comparison.irrigation_m3_ha : report.irrigation_m3_ha
  const cards = new Map([...$('ranking').children].map(card => [card.dataset.crop, card]))
  for (const base of report.crops) {
    const card = cards.get(base.crop)
    const simulated = compared.get(base.crop)
    const row = compareScores && simulated ? simulated : base
    updateCropCard(card, base, row, compareScores, water)
    const panel = card.querySelector('.scenario-result')
    panel.hidden = !indices.length
    panel.replaceChildren()
    if (!indices.length) continue
    const notes = (simulated?.satellite ?? []).map(reading =>
      `${reading.index} · ${reading.source} · ${reading.date}: ${reading.value.toFixed(3)} → ${reading.scenario_value.toFixed(3)}`
    )
    if (!notes.length) notes.push(`No ${indices.join(' or ')} observations for this crop window.`)
    for (const note of notes) {
      const text = document.createElement('p')
      text.textContent = note
      panel.append(text)
    }
  }
  const baseline = new Map(report.crops.map(row => [row.crop, row]))
  comparisonRows = rows.map(row => ({...baseline.get(row.crop), ...row,
    economics: baseline.get(row.crop).economics,
    price_benchmark: baseline.get(row.crop).price_benchmark}))
  renderCropComparison()
  $('exportAnalysis').onclick = () => downloadJSON({...report, gaez_v5_reference: gaezV5Report}, 'earthlab-suitability.json')
}

async function updateAnalysisScenario(scenario) {
  const version = ++analysisVersion
  if (!scenario) {
    showAnalysisScenario(analysisReport)
    return
  }
  analysisScenario.status.textContent = 'Calculating scenario…'
  try {
    const report = await request('/suitability', {...analysisInput, scenario})
    if (version !== analysisVersion) return
    if (!report.scenario) throw new Error('This EarthLab server needs an update to calculate What if scenarios.')
    showAnalysisScenario(report)
    const items = scenarioItems(scenario)
    analysisScenario.status.textContent = `Scenario · ${items.map(scenarioLabel).join(' · ')}.` +
      (items.every(item => indicesForReport.includes(item.factor)) ? ' Suitability scores use soil and climate inputs.' : '')
  } catch (e) {
    if (version === analysisVersion) analysisScenario.status.textContent = e.message
  }
}

function resetGaezV5() {
  gaezV5Version++
  gaezV5Busy = false
  gaezV5Report = null
  $('gaezV5Mode').value = ''
  $('gaezV5Mode').disabled = false
  $('gaezV5Load').disabled = true
  $('gaezV5Criterion').disabled = true
  $('gaezV5Status').textContent = ''
  $('gaezV5Soil').replaceChildren()
  if ($('comparisonCriterion').value === 'gaez_v5') $('comparisonCriterion').value = 'suitability'
}

$('gaezV5Mode').addEventListener('change', () => {
  $('gaezV5Load').disabled = gaezV5Busy || !$('gaezV5Mode').value
})

$('gaezV5Load').addEventListener('click', async () => {
  if (!analysisInput || gaezV5Busy || !$('gaezV5Mode').value) return
  const version = ++gaezV5Version
  const mode = $('gaezV5Mode').value
  const {points, selected_crops} = analysisInput
  gaezV5Busy = true
  $('gaezV5Mode').disabled = true
  $('gaezV5Load').disabled = true
  $('gaezV5Status').textContent = 'Loading official rasters. First use may take several minutes; regional files are cached.'
  try {
    const result = await request('/gaez-v5', {points, selected_crops, mode})
    if (version !== gaezV5Version) return
    gaezV5Report = result
    $('gaezV5Criterion').disabled = false
    const count = result.crops.filter(row => row.score != null).length
    $('gaezV5Status').textContent = result.mode.replaceAll('_', ' ') + ' · ' + count +
      '/' + result.crops.length + ' crop scores available. ' + result.period + ' · ' + result.climate
    const box = $('gaezV5Soil')
    box.replaceChildren()
    const soil = result.soil_reference
    const add = text => { const p = document.createElement('p'); p.textContent = text; box.append(p) }
    add('Regional soil reference: dominant soil, maize, ' + soil.management_level + ' inputs; water system unspecified.')
    if (soil.regional_maize_ssr_interval_pct)
      add('Derived maize soil suitability interval: ' + soil.regional_maize_ssr_interval_pct.map(fmt).join('–') +
        '%. Not applied as a second crop score.')
    else add('Complete maize soil suitability interval unavailable. Joint coverage: ' + fmt(soil.valid_joint_field_fraction*100) + '%.')
    for (const [id, layer] of Object.entries(soil.layers)) {
      const classes = Object.entries(layer.class_fractions).map(([code, fraction]) =>
        (soil.class_labels[code] || code) + ': ' + fmt(Math.round(fraction*1000)/10) + '% of field')
      add(id + ' ' + layer.name + ' · ' + (classes.join(', ') || 'No rated coverage') +
        ' · rated coverage ' + fmt(Math.round(layer.rating_field_fraction*1000)/10) + '%')
    }
    add('Source: FAO/IIASA GAEZ v5, HWSD v2.01, 30 arc-sec. SQX classes are intervals; no field-scale precision is implied.')
    $('comparisonCriterion').value = 'gaez_v5'
    renderCropComparison()
  } catch (e) {
    if (version === gaezV5Version) $('gaezV5Status').textContent = e.message
  } finally {
    if (version === gaezV5Version) {
      gaezV5Busy = false
      $('gaezV5Mode').disabled = false
      $('gaezV5Load').disabled = !$('gaezV5Mode').value
    }
  }
})

function renderAnalysis(report, input) {
  analysisVersion++
  resetGaezV5()
  analysisInput = input
  analysisReport = report
  comparisonRows = []
  comparisonMargins.clear()
  analysisScenario.clear()
  analysisScenario.configure([
    'ph',
    'temperature',
    'irrigation',
    'texture',
    'salinity',
    'land_cover',
    'soil_moisture',
    'precipitation',
    'radiation',
    'elevation',
    'slope',
    'lst',
    'actual_evapotranspiration',
    ...indicesForReport,
  ])
  $('planner').hidden = true
  $('analysis').hidden = false
  $('fieldSummary').textContent = [field.name, report.area_ha.toFixed(2) + ' ha', $('season').selectedOptions[0].textContent].join(' · ')
  const top = report.crops[0]?.score
  $('basis').textContent = top == null ? 'Download field data or choose a completed season. Missing observations are listed below.' :
    report.basis + (report.irrigation_m3_ha == null ? '' : ' · ' + fmt(report.irrigation_m3_ha) + ' m³/ha') + '. The lowest factor sets the index. This is a historical comparison, not a forecast. Only scored crops are compared.'
  const siteCheck = $('landCoverWarning')
  siteCheck.hidden = !report.land_cover_evidence?.requires_site_verification
  siteCheck.textContent = 'Bare or sparse cover mapped. Suitability for cultivation is unverified. Check rooting depth, water retention, drainage, root-zone salinity and available nutrients on site.'
  $('profile').textContent = 'SoilGrids pH in water · ' + (Object.entries(report.ph_by_depth_cm).map(([depth, value]) => depth + ' cm: ' + value.toFixed(2)).join(' · ') || 'Unavailable')
  const hasLabEce = input.salinity != null && input.salinity_method === 'saturated_paste_extract'
  showGisSalinity($('salinitySummary'), hasLabEce ? null : report.salinity_gis)
  const factorTable = $('factorTable')
  factorTable.replaceChildren()
  for (const factor of report.factor_context || []) {
    const row = document.createElement('p')
    const observed = factor.value == null ? 'Not available' :
      typeof factor.value === 'number' ?
        `${factor.value}${factor.unit ? ' ' + factor.unit : ''}` :
        String(factor.value)
    row.textContent = `${factor.key} · ${factor.influence} · ${factor.status} · ${observed}${factor.source ? ' · ' + factor.source : ''}${factor.note ? ' · ' + factor.note : ''}`
    factorTable.append(row)
  }
  const sq = report.gaez_soil_qualities
  if (sq) {
    const appendClasses = (source, key, layer) => {
      const row = document.createElement('p')
      const classes = Object.entries(layer.class_fractions || {}).map(([code, fraction]) =>
        (source.class_labels?.[code] || code) + ': ' + fmt(fraction * 100) + '%')
      row.textContent = key + ' · regional context only · ' +
        (classes.length ? classes.join(', ') + ' · coverage ' + fmt(layer.valid_field_fraction * 100) + '%' :
          layer.status.replaceAll('_', ' ')) +
        ' · ' + (source.native_resolution_arc_seconds / 60) + ' arc-min'
      factorTable.append(row)
    }
    for (const [key, layer] of Object.entries(sq.layers || {}))
      appendClasses(sq, key + ' ' + layer.name, layer)
    if (sq.v4_maize_soil_only && report.crops.some(crop => crop.crop === 'Maize'))
      for (const [key, layer] of Object.entries(sq.v4_maize_soil_only.layers || {}))
        appendClasses(sq.v4_maize_soil_only, 'GAEZ v4 Maize ' + key, layer)
  }
  $('limits').textContent = report.limitations + ' Water gaps assume all rain and irrigation are usable. Actual needs depend on losses and stored soil water.' + (report.score_comparison?.same_factor_set === false ? ' Crops have different scored factors; the ranking is not a like-for-like comparison.' : '')
  $('ranking').replaceChildren()
  for (const row of report.crops) {
    const card = document.createElement('article')
    card.className = 'card match'
    card.dataset.crop = row.crop
    // Only server-defined crop names, numeric values and reviewed reference URLs.
    const range = ([a, b, c, d]) => b + '–' + c + ' preferred, ' + a + '–' + d + ' reference range'
    card.innerHTML = `
      <div class="row"><h2>${row.crop}</h2><div class="crop-score">
        <strong><span class="crop-score-original" hidden></span><span class="crop-score-current"></span></strong>
        <span class="crop-score-delta" hidden></span>
      </div></div>
      <p class="crop-condition"></p>
      <div class="factors">${Array.from(new Set([...Object.keys(row.factors), 'Water', 'Soil salinity', 'Soil texture', 'Topsoil fertility (GAEZ reference)', 'Topsoil coarse fragments (GAEZ reference)'])).filter(key => key !== 'Land cover').map(key =>
        `<div data-factor="${key}">${key} <b></b><meter aria-label="${key}" max="100"></meter></div>`
      ).join('')}
        <div data-factor="Land cover" hidden>Land availability <b></b><meter aria-label="Land availability" max="100"></meter></div>
      </div>
      ${row.economics && !row.economics.fictional ? `
      <div class="crop-economics">
        <div class="economics-heading">
          <b>Economics</b>
          <span>${row.economics.fictional ? "Sample yield and costs" : "Historical case"}</span>
        </div>
        <div class="economics-grid">
          <div><span>Yield</span><strong>${fmt(row.economics.tonnes_ha)} t/ha</strong></div>
          <div><span>${row.economics.fictional ? 'Scenario price' : 'Historical case price'}</span><strong>${money(row.economics.price_uzs_t)} / t</strong></div>
          <div><span>Production cost</span><strong>${money(row.economics.cost_uzs_ha)} / ha</strong></div>
          <div><span>Field cost</span><strong>${money(row.economics.cash_cost_uzs)}</strong></div>
          <div class="economics-revenue"><span>Expected revenue</span><strong>${money(row.economics.base_revenue_uzs)}</strong></div>
          <div class="${row.economics.base_gross_margin_uzs >= 0 ? 'economics-good' : 'economics-loss'}"><span>${row.economics.fictional ? "Gross margin" : "Revenue less costs"}</span><strong>${money(row.economics.base_gross_margin_uzs)}</strong></div>
          <div class="economics-loss"><span>Downside yield loss</span><strong>${fmt(row.economics.yield_loss_field)} t / field</strong></div>
          <div class="economics-loss"><span>Downside revenue loss</span><strong>${money(row.economics.revenue_loss_uzs)}</strong></div>
        </div>
        <small><a href="${row.economics.url || '/prices'}">${row.economics.source || priceSource(row.price_benchmark)}</a>. Loss uses yield −25% and price −20%.</small>
      </div>` : ''}
      <div class="crop-economics crop-economic-scenario">
        <div class="economics-heading"><b>Economics</b><span>Scenario inputs</span></div>
        <p>Verify reference yield and sale price; enter your current variable costs. No cost is assumed.</p>
        <div class="economics-grid">
          <label><span>Yield (t/ha)</span><input data-economic="yield" type="number" min="0" step="any" required value="${row.yield_trial?.tonnes_ha ?? (row.economics && !row.economics.fictional ? row.economics.tonnes_ha : '')}"></label>
          <label><span>Sale price (UZS/t)</span><input data-economic="price" type="number" min="0" step="any" required value="${row.price_benchmark ? Number(row.price_benchmark.base_uzs_t) : ''}"></label>
          <label><span>Variable cost (UZS/ha)</span><input data-economic="cost" type="number" min="0" step="any" required></label>
          <div><span>Field cost</span><strong data-result="cost">—</strong></div>
          <div class="economics-revenue"><span>Expected revenue</span><strong data-result="revenue">—</strong></div>
          <div><span>Gross margin</span><strong data-result="margin">—</strong></div>
          <div class="economics-loss"><span>Downside yield loss</span><strong data-result="yieldLoss">—</strong></div>
          <div class="economics-loss"><span>Downside revenue loss</span><strong data-result="revenueLoss">—</strong></div>
        </div>
        <small><a href="/prices">${priceSource(row.price_benchmark)}</a>. Loss uses yield −25% and price −20%.</small>
      </div>
      <p class="crop-demand"></p><p class="crop-water-gap"></p><p class="crop-fertility" hidden></p>
      <details class="crop-sources"><summary>Conditions &amp; sources</summary>
      <p>Assumed cycle · ${row.start} to ${row.end}</p>
      <p>pH · ${range(row.ph_range)}. Lowest fit across four depths.</p>
      <p>ERA5-Land · <span class="crop-temperature"></span> °C mean. Daily fit averaged over ${row.active_days} days excluding Dec–Feb. °C · ${range(row.temperature_range_c)}.</p>
      <p>ERA5 rain · ${row.rain_mm ?? 'Unknown'} mm. Approximate seasonal need · ${row.need_mm?.join('–') ?? row.estimated_demand_mm ?? 'unknown'} mm.</p>
      ${Object.entries(row.sources).map(([label,url]) => `<a href="${url}" target="_blank" rel="noopener">${label} ↗</a>`).join(' ')}
      </details>`
    const texture = row.direct_factor_evidence?.['Soil texture']
    if (texture?.percentages) {
      const detail = document.createElement('p')
      const fractions = Object.entries(texture.percentages)
        .map(([name, value]) => `${value.toFixed(1)}% ${name}`).join(', ')
      detail.textContent = `Soil texture · ${texture.field} (${fractions}). SoilGrids estimate for 0–5 cm. Crop preferences: ${texture.preferred.join(', ') || 'not documented'}. Context only; no calibrated texture score.`
      card.querySelector('.crop-sources').append(detail)
    }
    if (row.quality_audit?.length) {
      const audit = document.createElement('details')
      const title = document.createElement('summary')
      title.textContent = 'FAO land quality coverage (17 items; not a full FAO assessment)'
      audit.append(title)
      for (const item of row.quality_audit) {
        const detail = document.createElement('p')
        const observed = Object.entries(item.observations || {})
          .filter(([, value]) => value != null)
          .map(([key, value]) => key.replaceAll('_', ' ') + ': ' +
            (typeof value === 'object' ? JSON.stringify(value) : String(value))).join(' · ')
        detail.textContent = item.key.replaceAll('_', ' ') + ' · ' + item.status +
          ' · ' + item.note + (observed ? ' · ' + observed : '')
        audit.append(detail)
      }
      card.querySelector('.crop-sources').append(audit)
    }
    const readings = row.satellite || []
    const evidence = document.createElement('details')
    const heading = document.createElement('summary')
    heading.textContent = 'Satellite observations during the assumed crop cycle'
    evidence.append(heading)
    for (const reading of readings) {
      const observation = document.createElement('p')
      const change = reading.change == null ? 'One observation' :
        `Change since ${reading.previous_date}: ${reading.change > 0 ? '+' : ''}${reading.change.toFixed(3)}`
      observation.textContent = `${reading.index} · ${reading.source} · ${reading.date}: ${reading.value.toFixed(3)}. ${change}.`
      evidence.append(observation)
    }
    for (const message of row.observation_advice || []) {
      const advice = document.createElement('p')
      advice.textContent = message
      card.append(advice)
    }
    if (readings.length) card.append(evidence)
    const scenario = document.createElement('section')
    scenario.className = 'scenario-result'
    scenario.hidden = true
    card.append(scenario)
    const economicsPanel = card.querySelector('.crop-economic-scenario')
    if (row.price_benchmark) {
      const price = row.price_benchmark
      const note = document.createElement('p')
      const link = document.createElement('a')
      link.href = '/prices'
      link.textContent = priceSource(price)
      const range = price.low_uzs_t && price.high_uzs_t
        ? ' · range ' + fmt(Number(price.low_uzs_t)) + '–' + money(Number(price.high_uzs_t)) + '/t' : ''
      note.textContent = 'Price benchmark: ' + money(Number(price.base_uzs_t)) + '/t' + range + ' · '
      note.append(link)
      economicsPanel.prepend(note)
    }

    if (row.yield_trial || (row.economics && !row.economics.fictional)) {
      const yieldReference = row.yield_trial || row.economics
      const trial = document.createElement('small')
      if (yieldReference.url) {
        const link = document.createElement('a')
        link.href = yieldReference.url
        link.textContent = yieldReference.source
        trial.append(link)
      } else {
        trial.textContent = yieldReference.source
      }
      economicsPanel.append(trial)
    }
    for (const quote of row.market_quotes || []) {
      const note = document.createElement('small')
      const link = document.createElement('a')
      link.href = quote.url
      link.textContent = quote.source
      const price = quote.low_uzs_t === quote.high_uzs_t
        ? money(quote.low_uzs_t)
        : fmt(quote.low_uzs_t) + '–' + money(quote.high_uzs_t)
      note.append(price + '/t · ', link)
      economicsPanel.append(note)
    }
    const economicInputs = [...card.querySelectorAll('[data-economic]')]
    if (economicInputs.length) {
      const updateEconomics = () => {
        const [yieldInput, priceInput, costInput] = economicInputs
        const values = economicInputs.map(input => input.valueAsNumber)
        const [tonnes, price, cost] = values
        const margin = economicInputs.every(input => input.validity.valid)
          ? EarthLabComparison.scenarioMargin(tonnes, price, cost) : null
        comparisonMargins.set(row.crop, margin)
        const ha = report.area_ha
        const fieldCost = Math.round(ha * cost)
        const revenue = Math.round(ha * tonnes * price)
        const downside = Math.round(ha * tonnes * 0.75 * price * 0.8)
        const results = {
          cost: costInput.validity.valid ? money(fieldCost) : '—',
          revenue: yieldInput.validity.valid && priceInput.validity.valid ? money(revenue) : '—',
          margin: margin == null ? '—' : money(revenue - fieldCost),
          yieldLoss: yieldInput.validity.valid ? fmt(ha * tonnes * 0.25) + ' t / field' : '—',
          revenueLoss: yieldInput.validity.valid && priceInput.validity.valid ? money(revenue - downside) : '—',
        }
        for (const [key, value] of Object.entries(results)) {
          card.querySelector(`[data-result="${key}"]`).textContent = value
        }
      }
      economicsPanel.addEventListener('input', () => {
        updateEconomics()
        renderCropComparison({reorder:false})
      })
      economicsPanel.addEventListener('change', () => renderCropComparison())
      updateEconomics()
    }
    $('ranking').append(card)
  }
  showAnalysisScenario(report)
  window.scrollTo(0, 0)
  $('revise').focus()
}
$('inputs').onsubmit = async (e) => {
  e.preventDefault()
  if (drawing) return
  const version = collectionVersion
  $('submit').disabled = true
  try {
    await cropOptionsReady
    const {points, season, selected_crops, water, salinity, salinity_method, fertility_mode} = read()
    if (!selected_crops.length) throw new Error('Select at least one ready crop.')
    const input = {points, season, selected_crops, salinity, salinity_method, fertility_mode, irrigation_m3_ha: water, rain_only: $('rainOnlyRank').checked, pilot_example: !!field.pilot_example}
    const report = await request('/suitability', input)
    if (version === collectionVersion && !drawing) renderAnalysis(report, input)
  } catch (e) {
    error(e)
  } finally {
    $('submit').disabled = drawing || !field.points.length
  }
}

$('sampleDemo').onclick = async (e) => {
  e.preventDefault()
  if (drawing) return
  try {
    await cropOptionsReady
    plan = read()
    if (!$('inputs').reportValidity()) return
    if (plan.water == null || plan.budget == null) throw new Error('Enter irrigation and a budget to run the fictional demo.')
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


// Keep server download controls separate from browser-saved planning inputs.
let downloadsOpen = false
let downloadsSignature = ''
async function refreshDownloads() {
  if (!downloadsOpen || !dialog.open) return
  try {
    const jobs = (await request('/downloads')).sort(
      (a, b) => new Date(b.created_at) - new Date(a.created_at)
    )
    if (!downloadsOpen || !dialog.open) return
    const signature = JSON.stringify(jobs)
    if (signature === downloadsSignature) return
    downloadsSignature = signature
    const content = $('content')
    content.replaceChildren()
    const note = document.createElement('p')
    note.textContent = 'Pause lets current requests finish. Delete removes the saved downloads for all seasons of the field.'
    content.append(note)
    if (!jobs.length) {
      const empty = document.createElement('p')
      empty.textContent = 'No downloads yet. Draw and name a field, then select Download field data.'
      content.append(empty)
    }
    const fields = new Map()
    for (const job of jobs) {
      const group = job.field_group ?? job.field_id
      if (!fields.has(group)) fields.set(group, [])
      fields.get(group).push(job)
    }
    for (const [group, seasons] of fields) {
      const fieldSection = document.createElement('section')
      fieldSection.className = 'download-item'
      const title = document.createElement('h3')
      title.textContent = seasons[0].name || `Unnamed field · ${group.slice(0, 8)}`
      fieldSection.append(title)
      const controls = document.createElement('div')
      controls.className = 'download-actions'
      const states = seasons.map(job => job.state)
      const choices = states.every(state => state === 'deleting') ? [] : [
        ...(states.includes('running') ? [['pause', 'Pause']] : []),
        ...(states.some(state => ['pausing', 'paused'].includes(state)) ? [['resume', 'Continue']] :
          !states.includes('running') && states.some(state => ['partial', 'failed', 'interrupted'].includes(state))
            ? [['resume', 'Retry / continue']] : []),
        ['delete', 'Delete'],
      ]
      for (const [action, label] of choices) {
        const button = document.createElement('button')
        button.type = 'button'
        button.textContent = label
        button.onclick = async () => {
          for (const control of controls.children) control.disabled = true
          try {
            await request(`/downloads/field/${group}/${action}`, {})
            if (action === 'delete' && seasons.some(job => job.field_id === mapTask?.key)) {
              closeFieldMap()
              paint()
            }
            refreshCollection()
            downloadsSignature = ''
            await refreshDownloads()
          } catch (e) { error(e) }
          finally {
            for (const control of controls.children) control.disabled = false
          }
        }
        controls.append(button)
      }
      fieldSection.append(controls)
      for (const job of seasons.toSorted((a, b) => a.season.localeCompare(b.season))) {
        fieldSection.append(renderDownloadSeason(job))
      }
      content.append(fieldSection)
    }
  } catch (e) {
    if (downloadsOpen) $('content').textContent = e.message
  }
}

function renderDownloadSeason(job) {
  const section = document.createElement('section')
  section.className = 'download-season'
  const title = document.createElement('h4')
  title.textContent = job.season
  const status = document.createElement('p')
  const bytes = job.files.reduce((sum, file) => sum + file.bytes, 0)
  status.textContent = `${job.state} · ${job.files.length} files · ${(bytes / 1024).toFixed(1)} KB`
  section.append(title, status)
  if (job.archive_ready_on) {
    const archive = document.createElement('p')
    archive.textContent = `The full season can be requested from the weather archive starting ${job.archive_ready_on}.`
    section.append(archive)
  }
  if (Object.keys(job.issues).length) {
    const issues = document.createElement('p')
    issues.textContent = Object.values(job.issues).join(' ')
    section.append(issues)
  }
  const actions = document.createElement('div')
  actions.className = 'download-actions'
  if (job.state !== 'deleting') {
    const openMap = document.createElement('button')
    openMap.type = 'button'
    openMap.textContent = 'View field map'
    openMap.onclick = async () => {
      openMap.disabled = true
      try {
        const task = await request(`/field-map/${job.field_id}`)
        if (!downloadsOpen || !dialog.open) return
        dialog.close()
        load({name: job.name, points: task.points, ha: task.area_ha,
              season: task.season})
        showFieldMap(task)
      } catch (e) {
        if (downloadsOpen && dialog.open) $('content').textContent = e.message
      } finally {
        openMap.disabled = false
      }
    }
    actions.prepend(openMap)
  }
  section.append(actions)
  const files = document.createElement('details')
  const summary = document.createElement('summary')
  summary.textContent = 'View downloaded data'
  files.append(summary)
  for (const file of job.files) {
    const row = document.createElement('div')
    row.className = 'download-file'
    const url = `/downloads/${job.field_id}/file?name=${encodeURIComponent(file.name)}`
    const link = document.createElement('a')
    link.href = url
    link.textContent = `${file.name} (${(file.bytes / 1024).toFixed(1)} KB)`
    row.append(link)
    if (file.name.endsWith('.json')) {
      const view = document.createElement('button')
      view.type = 'button'
      view.textContent = 'View'
      view.onclick = async () => {
        try {
          const data = await request(url)
          let pre = row.querySelector('pre')
          if (!pre) { pre = document.createElement('pre'); row.append(pre) }
          pre.textContent = JSON.stringify(data, null, 2)
        } catch (e) { error(e) }
      }
      row.append(view)
    }
    files.append(row)
  }
  section.append(files)
  return section
}
$('downloads').onclick = () => {
  modal('Downloads', '<p>Loading downloads…</p>', {wide: true})
  downloadsOpen = true
  downloadsSignature = ''
  refreshDownloads()
}
dialog.addEventListener('close', () => { downloadsOpen = false })
setInterval(refreshDownloads, 1500)

const navigationPanel = new URLSearchParams(location.search).get('panel')
if (['saved', 'downloads', 'help'].includes(navigationPanel)) {
  history.replaceState(null, '', location.pathname)
  $(navigationPanel).click()
}
