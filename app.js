const get = id => document.getElementById(id)
const {questions:examples,methods,extras,ui} = JSON.parse(get('strings').textContent)
const menu = document.querySelector('.language')
const closeMenu = () => { menu.open = false }
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) closeMenu()
})
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.open) {
    closeMenu()
    menu.querySelector('summary').focus()
  }
})
menu.addEventListener('toggle', () => {
  if (menu.open) menu.querySelectorAll('a').forEach(a => { a.hash = location.hash })
})
const filters = [...document.querySelectorAll('[data-filter]')]
function filter(category) {
  filters.forEach(b => b.setAttribute('aria-pressed',b.dataset.filter === category))
  document.querySelectorAll('[data-topic]').forEach(item => {
    item.hidden = category !== '0' && item.dataset.topic !== category
  })
}
filters.forEach(b => b.onclick = () => {
  if (location.hash) history.replaceState(null, '', location.href.split('#')[0])
  filter(b.dataset.filter)
})
window.addEventListener('hashchange', () => {
  const target = get(location.hash.slice(1))
  if (target?.hidden) {
    filter('0')
    target.scrollIntoView()
  }
})
if (get('find')) setupHome()
function setupHome() {
  const cards = [...document.querySelectorAll('article')]
  const dialog = document.querySelector('dialog')
  function button(label, action, parent) {
    const el = document.createElement('button')
    el.textContent = label
    el.onclick = action
    parent.append(el)
    return el
  }
  function choose() {
    get('title').textContent = ui[0]
    const box = get('options')
    box.replaceChildren()
    methods.forEach((method,i) => button(method, () => {
      const card = cards[i]
      get('title').textContent = ui[1].replace('%s', card.querySelector('h3').textContent)
      box.replaceChildren(card.querySelector('p').cloneNode(true),card.querySelector('a').cloneNode(true))
      button(ui[2], choose,box)
      box.querySelector('a').focus()
    }, box))
    box.firstChild.focus()
  }
  get('find').onclick = () => { dialog.showModal(); choose() }
  get('close').onclick = () => dialog.close()
  let selected = 0
  function renderQuestion() {
    const [hint, sentence] = extras[selected]
    get('hint').textContent = hint
    get('question').textContent = examples[selected] + (get('extend').checked ? ' ' + sentence : '')
    get('copy').textContent = ui[4]
  }
  get('extend').onchange = renderQuestion
  const tabs = cards.map((card,i) => button(card.querySelector('h3').textContent, () => {
    tabs.forEach((tab,j) => tab.setAttribute('aria-pressed',i===j))
    if (selected !== i) get('extend').checked = false
    selected = i
    renderQuestion()
  },get('choices')))
  tabs[0].click()
  enableCopy(get('copy'), get('question'))
}

function enableCopy(control, source) {
  const label = control.textContent
  let timer
  control.onclick = async () => {
    clearTimeout(timer)
    const value = source.textContent
    try {
      await navigator.clipboard.writeText(value)
      if (source.textContent !== value) return
      control.textContent = ui[5]
    } catch {
      window.getSelection().selectAllChildren(source)
      control.textContent = ui[6]
    }
    timer = setTimeout(() => { control.textContent = label }, 2400)
  }
}
document.querySelectorAll('blockquote').forEach(quote => {
  const source = document.createElement('span')
  source.textContent = quote.textContent
  quote.replaceChildren(source)
  const control = document.createElement('button')
  control.textContent = quote.lang === 'ko' && document.documentElement.lang !== 'ko' ? ui[10] : ui[7]
  control.setAttribute('aria-live', 'polite')
  control.lang = document.documentElement.lang
  quote.append(control)
  enableCopy(control, source)
})

// Reuse the inline player so captions, volume and playback position carry over.
const cinema = get('cinema')
if (cinema?.showModal) {
  const player = document.querySelector('#film video')
  const home = player.parentNode
  const watch = get('watch')
  watch.setAttribute('aria-haspopup','dialog')
  watch.onclick = event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    cinema.append(player)
    cinema.showModal()
    player.play().catch(() => player.focus())
  }
  cinema.querySelector('button').onclick = () => cinema.close()
  cinema.onclick = event => { if (event.target === cinema) cinema.close() }
  cinema.onclose = () => {
    player.pause()
    home.append(player)
  }
}

const picks = [...document.querySelectorAll('.picks button')]
for (const pick of picks) {
  pick.onclick = () => {
    history.replaceState(null, "", "#video-" + pick.id.slice(5))
    for (const item of picks) {
      const panel = get(item.getAttribute('aria-controls'))
      item.setAttribute('aria-pressed', item === pick)
      if (item !== pick) panel.querySelector('video').pause()
      panel.hidden = item !== pick
    }
  }
}
document.addEventListener('play', event => {
  if (event.target.tagName !== 'VIDEO') return
  for (const video of document.querySelectorAll('video')) {
    if (video !== event.target) video.pause()
  }
}, true)

function selectLinkedClip() {
  const target = picks.find(item => '#video-' + item.id.slice(5) === location.hash)
  if (target) {
    target.click()
    get('videos').scrollIntoView()
  }
}
window.addEventListener('hashchange', selectLinkedClip)
selectLinkedClip()
