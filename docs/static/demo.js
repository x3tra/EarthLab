// Present frozen results for the two published field boundaries.
let activeDemo

function openDemo(entry) {
  activeDemo = entry
  load({...entry.plan, water: null, budget: null, salinity: null})
  $('collectionStatus').textContent = 'Precomputed results through ' + entry.end + '.'
}

for (const id of ['draw', 'openFieldMap', 'save', 'downloadReport', 'collect',
                  'downloads', 'pricesNav', 'analysisWhatIf', 'help']) {
  $(id).hidden = true
}
for (const id of ['season', 'water', 'rainOnlyRank']) {
  $(id).closest('label').hidden = true
}
document.querySelectorAll('#inputs details').forEach(panel => { panel.hidden = true })
$('submit').textContent = 'View historical results'
$('submit').disabled = true

$('inputs').onsubmit = event => {
  event.preventDefault()
  if (activeDemo) renderAnalysis(activeDemo.report, null)
}
$('reset').onclick = async () => openDemo((await demoFields).fields[0])
$('saved').onclick = async () => {
  const [, saved] = (await demoFields).fields
  modal('Saved fields', '<button class="outline" type="button"></button>')
  const button = $('content').firstElementChild
  button.textContent = saved.plan.name + ' · ' + saved.plan.ha.toFixed(2) + ' ha'
  button.onclick = () => {
    dialog.close()
    openDemo(saved)
  }
}
demoFields.then(({fields}) => {
  openDemo(fields[0])
  $('submit').disabled = false
  if (new URLSearchParams(location.search).get('panel') === 'saved') $('saved').click()
}).catch(error)
