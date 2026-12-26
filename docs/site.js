const menu = document.querySelector('.langs')
for (const link of menu.querySelectorAll('a')) {
  link.addEventListener('click', () => {
    try { localStorage.setItem('site-lang', link.lang) } catch {}
  })
}
const navigation = document.querySelector('.mobile-menu')
for (const panel of [menu, navigation]) {
  document.addEventListener('click', event => {
    if (!panel.contains(event.target) || event.target.closest('a')) panel.open = false
  })
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && panel.open) {
      panel.open = false
      panel.querySelector('summary').focus()
    }
  })
  panel.addEventListener('focusout', event => {
    if (event.relatedTarget && !panel.contains(event.relatedTarget)) panel.open = false
  })
}
const figure = document.querySelector('figure')
const button = figure.querySelector('button')
const titles = Array.from(document.querySelectorAll('#guide h3'), el => el.textContent)
const replay = button.title
button.hidden = false
button.addEventListener('click', () => {
  const step = Number(figure.dataset.step) % 3 + 1
  figure.dataset.step = step
  figure.querySelector('.current').textContent = titles[step-1]
  button.title = step === 3 ? replay : titles[step]
  button.setAttribute('aria-label', button.title)
})

const copyLink = document.querySelector('.copy')
const manual = document.querySelector('.manual')
const urlField = manual.querySelector('input')
const copyStatus = document.querySelector('.copy-status')
urlField.addEventListener('focus', () => urlField.select())
if (navigator.clipboard?.writeText) {
  manual.hidden = true
  copyLink.hidden = false
  copyLink.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(urlField.value)
      copyStatus.textContent = copyLink.dataset.copied
      manual.hidden = true
    } catch {
      copyStatus.textContent = ''
      manual.hidden = false
      urlField.focus()
      urlField.select()
    }
  })
}
