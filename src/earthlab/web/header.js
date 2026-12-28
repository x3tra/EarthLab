// Shared navigation, inserted before either page initializes its controls.
{
  const script = document.currentScript
  script.insertAdjacentHTML('beforebegin', `    <header>
      <div class="wrap bar">
        <a class="brand" href="/" aria-label="EarthLab home">
          <svg viewBox="0 0 40 40" width="37" height="37" aria-hidden="true">
            <clipPath id="disc"><circle cx="20" cy="20" r="19" /></clipPath>
            <g clip-path="url(#disc)">
              <path fill="#176348" d="M0 0H40V40H0Z" />
              <circle fill="#d6ef88" cx="25" cy="12" r="6" />
              <path fill="#86b877" d="M0 31Q14 17 41 18V40H0" />
              <path fill="#176348" d="M0 14Q24 18 34 40H0" />
              <path
                stroke="white"
                stroke-width="2.1"
                fill="none"
                d="M-1 14Q23 17 35 40M-1 21Q16 23 25 40M0 28Q10 29 16 40M19 22Q30 17 40 18M26 27Q32 24 42 25M31 33Q35 31 42 32"
              />
            </g></svg
          >EarthLab</a
        >
        <nav aria-label="Main navigation">
          <button id="plannerNav">
            <svg class="icon" aria-hidden="true"><use href="/static/icons.svg#map"/></svg>Field planner</button
          ><a id="pricesNav" href="/prices"><svg class="icon" aria-hidden="true"><use href="/static/icons.svg#chart-no-axes-column"/></svg>Crop prices</a><button id="downloads" type="button">Downloads</button><button id="saved"><svg class="icon" aria-hidden="true"><use href="/static/icons.svg#bookmark"/></svg>Saved fields</button>
        </nav>
        <div class="end">
          <div class="header-preferences">
            <div class="header-preference">
              <svg class="icon preference-leading" viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>
              </svg>
              <select id="languagePreference" aria-label="Language">
                <option value="en" lang="en">English</option>
                <option value="ru" lang="ru">Русский</option>
                <option value="uz" lang="uz">Oʻzbekcha</option>
              </select>
              <svg class="icon preference-arrow" aria-hidden="true"><use href="/static/icons.svg#chevron-down"/></svg>
            </div>
            <div class="header-preference header-theme">
              <svg class="icon theme-system" viewBox="0 0 24 24" aria-hidden="true">
                <rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/>
              </svg>
              <svg class="icon theme-light" viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>
              </svg>
              <svg class="icon theme-dark" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M20.9 13.3A9 9 0 0 1 10.7 3.1 9 9 0 1 0 20.9 13.3Z"/>
              </svg>
              <select id="themePreference" aria-label="Theme" title="Theme">
                <option value="">System theme</option>
                <option value="light">Light</option>
                <option value="dark">Dark</option>
              </select>
            </div>
          </div>
          <button id="help" aria-label="How it works" title="How it works">
            <svg class="icon" aria-hidden="true"><use href="/static/icons.svg#circle-question-mark"/></svg>
          </button>
        </div>
      </div>
      <div class="wrap site-version" id="appVersion" hidden></div>
    </header>`)
  const language = document.getElementById('languagePreference')
  language.value = preferences.language
  language.onchange = () => preferences.setLanguage(language.value)
  const theme = document.getElementById('themePreference')
  theme.value = preferences.theme
  theme.onchange = () => preferences.setTheme(theme.value)

  const prices = location.pathname.includes('prices')
  const active = document.getElementById(prices ? 'pricesNav' : 'plannerNav')
  active.classList.add('current')
  active.setAttribute('aria-current', 'page')
  if (prices) {
    document.getElementById('plannerNav').onclick = () => location.assign('/')
    for (const panel of ['downloads', 'saved', 'help']) {
      document.getElementById(panel).onclick = () => location.assign('/?panel=' + panel)
    }
  }
  fetch('/api/version')
    .then(response => response.ok ? response.json() : null)
    .then(info => {
      if (!info?.version) return
      const label = document.getElementById('appVersion')
      label.textContent = info.revision && info.revision !== 'unknown'
        ? `v${info.version} · ${info.revision}`
        : `v${info.version}`
      label.hidden = false
    })
    .catch(() => {})
}
