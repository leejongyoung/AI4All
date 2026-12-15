const get = id => document.getElementById(id)
const examples = [
  '토요일 저녁 6시에 네 명이 앉을 자리가 있는지 식당에 전화해서 확인해 줘.',
  '첫 직장을 구하고 있어. 청년 취업 지원 사업과 신청할 때 필요한 서류를 알려 줘.',
  '서울에서 강릉까지 기차와 버스로 가는 방법을 시간과 비용으로 비교해 줘.'
]
const methods = ['전화나 문자로 부탁하기','카카오톡으로 대화하기','웹에서 검색하고 비교하기']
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
  get('title').textContent = '어떤 방식이 편하세요?'
  const box = get('options')
  box.replaceChildren()
  methods.forEach((method,i) => button(method, () => {
    const card = cards[i]
    get('title').textContent = card.querySelector('h3').textContent + ' 추천'
    box.replaceChildren(card.querySelector('p').cloneNode(true),card.querySelector('a').cloneNode(true))
    button('다시 고르기', choose,box)
    box.querySelector('a').focus()
  }, box))
  box.firstChild.focus()
}
get('find').onclick = () => { dialog.showModal(); choose() }
get('close').onclick = () => dialog.close()
const extras = [
  ['예약 전에 빈자리만 확인하기', '아직 예약은 하지 말고, 자리가 없다면 앞뒤로 30분 안에 가능한 시간도 물어봐 줘.'],
  ['신청 기한과 공식 공고까지 확인하기', '지금 신청할 수 있는 사업만 골라 마감일과 공식 공고 링크를 붙여 줘. 확인되지 않은 내용은 따로 표시해 줘.'],
  ['출발지부터 도착지까지 걸리는 시간 비교하기', '서울역에서 강릉 경포해변까지 갈 거야. 역이나 터미널까지 이동하는 시간과 환승 대기 시간을 포함해서 표로 보여 줘.']
]
let selected = 0
function renderQuestion() {
  const [hint, sentence] = extras[selected]
  get('hint').textContent = hint
  get('question').textContent = examples[selected] + (get('extend').checked ? ' ' + sentence : '')
  get('copy').textContent = '질문 복사'
}
get('extend').onchange = renderQuestion
const tabs = cards.map((card,i) => button(card.querySelector('h3').textContent, () => {
  tabs.forEach((tab,j) => tab.setAttribute('aria-pressed',i===j))
  if (selected !== i) get('extend').checked = false
  selected = i
  renderQuestion()
},get('choices')))
tabs[0].click()

function enableCopy(control, source) {
  const label = control.textContent
  let timer
  control.onclick = async () => {
    clearTimeout(timer)
    const value = source.textContent
    try {
      await navigator.clipboard.writeText(value)
      if (source.textContent !== value) return
      control.textContent = '복사 완료!'
    } catch {
      window.getSelection().selectAllChildren(source)
      control.textContent = '선택한 글 복사'
    }
    timer = setTimeout(() => { control.textContent = label }, 2400)
  }
}
enableCopy(get('copy'), get('question'))
document.querySelectorAll('#tips blockquote').forEach(quote => {
  const source = document.createElement('span')
  source.textContent = quote.textContent
  quote.replaceChildren(source)
  const control = document.createElement('button')
  control.textContent = '문장 복사'
  control.setAttribute('aria-live', 'polite')
  quote.append(control)
  enableCopy(control, source)
})
