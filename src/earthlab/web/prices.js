const crop = document.querySelector('#crop')
const month = document.querySelector('#month')
const statusText = document.querySelector('#status')
const number = new Intl.NumberFormat('en-GB')
for (let i = 0; i < 12; i++) {
  month.add(new Option(new Date(2000, i, 1).toLocaleString('en-GB', {month:'long'}), i + 1))
}
month.value = new Date().getMonth() + 1

async function loadPrices() {
  const response = await fetch('/prices/data')
  if (!response.ok) throw new Error('price data unavailable')
  const data = await response.json()
  for (const id of new Set(data.map(row => row.crop))) crop.add(new Option(id.replaceAll('_', ' '), id))
  function render() {
    const body = document.querySelector('tbody')
    body.replaceChildren()
    const alternative = {chickpea: 'cabbage', common_bean: 'garlic'}[crop.value]
    for (const row of data.filter(row => row.sale_month === month.value && (!crop.value || crop.value === row.crop))) {
      const tr = body.insertRow()
      const market = {FAOSTAT:'FAOSTAT · Uzbekistan producers', SIAT_3783:'SIAT · Khorezm markets', WHOLESALE_SNAPSHOT:'Wholesale scenario · not monthly history', missing:'No comparable prices'}
      const values = [row.low_uzs_t, row.base_uzs_t, row.high_uzs_t].map(v => v ? number.format(Number(v)) : '—')
      tr.insertCell().textContent = row.crop.replaceAll('_', ' ')
      const source = tr.insertCell()
      const label = (row.crop === alternative ? 'Alternative · ' : '') + (market[row.source] || row.source)
      if (row.url && row.url.startsWith('https://')) {
        const link = document.createElement('a')
        link.href = row.url
        link.textContent = label
        source.append(link)
      } else source.textContent = label
      if (row.item && row.source === 'WHOLESALE_SNAPSHOT') source.append(' · ' + row.item)
      if (row.price_kind === 'sparse_monthly_history') source.append(' · sparse sample')
      if (row.note) source.title = row.note
      const period = row.observed_on || row.years.replaceAll('|', ', ') || '—'
      tr.insertCell().textContent = period + ' · n=' + row.n
      for (const value of values) tr.insertCell().textContent = value
    }
    statusText.textContent = 'Rows shown: ' + body.rows.length
  }
  crop.onchange = month.onchange = render
  render()
}
loadPrices().catch(() => { statusText.textContent = 'Could not load prices. Reload the page.' })
