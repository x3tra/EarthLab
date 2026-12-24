// Apply persisted preferences before the first paint on either page.
const preferences = (() => {
  function read(key) {
    try { return localStorage.getItem('earthlab.' + key) } catch { return null }
  }
  function save(key, value) {
    try { localStorage.setItem('earthlab.' + key, value) } catch { /* Storage is optional. */ }
  }
  const root = document.documentElement
  const locale = read('language')
  const language = ['en', 'ru', 'uz'].includes(locale) ? locale : 'en'
  const systemTheme = matchMedia('(prefers-color-scheme: dark)')
  let theme = read('theme')

  function applyTheme() {
    root.dataset.theme = theme || (systemTheme.matches ? 'dark' : 'light')
  }

  root.lang = language
  applyTheme()
  systemTheme.addEventListener('change', applyTheme)
  return {
    language,
    theme: theme || '',
    setLanguage(value) {
      save('language', value)
      document.dispatchEvent(new CustomEvent('earthlab-language', {detail: value}))
    },
    setTheme(value) {
      theme = value
      save('theme', value)
      applyTheme()
    },
  }
})()
