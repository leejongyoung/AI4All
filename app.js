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
    const description = document.createElement('p')
    description.textContent = card.querySelector('p').lastChild.textContent
    box.replaceChildren(description, card.querySelector('a').cloneNode(true))
    button('다시 고르기', choose,box)
    box.querySelector('a').focus()
  }, box))
  box.firstChild.focus()
}
get('find').onclick = () => { dialog.showModal(); choose() }
get('close').onclick = () => dialog.close()
const tabs = cards.map((card,i) => button(card.querySelector('h3').textContent, () => {
  tabs.forEach((tab,j) => tab.setAttribute('aria-pressed',i===j))
  get('question').textContent = examples[i]
  get('copy').textContent = '질문 복사'
},get('choices')))
tabs[0].click()
get('copy').onclick = async () => {
  const question = get('question')
  try {
    await navigator.clipboard.writeText(question.textContent)
    get('copy').textContent = '복사 완료!'
  } catch {
    window.getSelection().selectAllChildren(question)
    get('copy').textContent = '선택한 글을 복사하세요'
  }
}
