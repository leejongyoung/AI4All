'use strict'
const get = id => document.getElementById(id)
const editor = get('editor')
const task = get('task')
const drafts = new Map()
const selected = new Map()
const note = '대괄호를 내 상황에 맞게 바꾸고 개인정보는 빼 주세요.'
let active
const key = () => active.id + ':' + task.value
function render() {
  selected.set(active.id, task.value)
  get('guide').href = active.guides[Number(task.value)]
  editor.value = drafts.get(key()) ?? active.prompts[Number(task.value)][1]
  get('note').textContent = note
}
function selectService(service) {
  active = service
  Array.from(get('tabs').children).forEach((b,i) => b.setAttribute('aria-pressed',services[i]===active))
  task.replaceChildren(...active.prompts.map(([name],i) => new Option(name, i)))
  task.value = selected.get(active.id) ?? '0'
  get('open').href = active.url
  get('open').textContent = active.name + ' 열기 ↗'
  render()
}
for (const service of services) {
  const b = document.createElement('button')
  const img = new Image()
  img.src = service.id + '.png'
  img.alt = ''
  b.append(img,service.name)
  b.onclick = () => selectService(service)
  get('tabs').append(b)
}
task.onchange = render
editor.oninput = () => {
  drafts.set(key(),editor.value)
  get('note').textContent = note
}
get('reset').onclick = () => { drafts.delete(key()); render() }
get('copy').onclick = async () => {
  if (!editor.value.trim()) { get('note').textContent = '복사할 질문을 입력하세요.'; return }
  try {
    await navigator.clipboard.writeText(editor.value)
    get('note').textContent = '복사했어요. 서비스 창에 붙여 넣고 확인하세요.'
  } catch {
    editor.select()
    get('note').textContent = '선택된 문장을 Ctrl+C 또는 ⌘C로 복사하세요.'
  }
}
selectService(services[0])
get('alerts').onclick = () => chrome.runtime.openOptionsPage()
