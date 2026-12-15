;(async () => {
  'use strict'
  const rules = {
    'all.adot.ai': ['all','.modu-chat-input__stop','.modu-chat__sr-status,.modu-chat-input__sr-status'],
    'ai4all.kakao.com': ['talk','.chat-composer-stop','button[aria-label="답변 복사"],button[title="답변 복사"]'],
    'ai.daum.net': ['ieum','.moai-composer__send--stop,.aio-chat-msg--ai[aria-busy="true"]','.moai-answer-actions__btn[aria-label="복사하기"]']
  }
  const rule = rules[location.hostname]
  if (!rule || globalThis.ai4allWatching) return
  const [id,stop,done] = rule
  globalThis.ai4allWatching = true
  let running = false, before, settle, expiry, cancelled = false
  const visible = sel => Array.from(document.querySelectorAll(sel)).filter(e=>e.getClientRects().length)
  let readyTimer
  function reset() {
    clearTimeout(settle)
    clearTimeout(readyTimer)
    clearTimeout(expiry)
    running = cancelled = false
    before = settle = readyTimer = null
  }
  function completed() {
    if (id==='all') return Array.from(document.querySelectorAll(done)).some(e=>e.textContent.trim()==='응답이 도착했어요')
    return visible(done).some(el=>!before.has(el))
  }
  function finish() {
    if (cancelled || !running) return reset()
    if (!completed()) return
    reset()
    chrome.runtime.sendMessage({type:'ready'}).catch(()=>{})
  }
  function check() {
    if (visible(stop).length) {
      clearTimeout(settle)
      clearTimeout(readyTimer)
      readyTimer = settle = null
      if (running) return
      running = true
      before = new Set(visible(done))
      expiry = setTimeout(reset, 600000)
    } else if (running && !settle) {
      // Some services render the copy button after the stop control disappears.
      settle = setTimeout(()=>{
        readyTimer = setTimeout(reset,4000)
        finish()
      },650)
    } else if (running && readyTimer) {
      finish()
    }
  }
  function cancel(e) {
    if (running && e.target.closest('button')?.matches(stop)) cancelled = true
  }
  const observer = new MutationObserver(check)
  function present(msg,sender,reply) {
    if (sender.id===chrome.runtime.id && msg.type==='present') reply(true)
  }
  function disable(changes,area) {
    if (area!=='local'||!changes[id]||changes[id].newValue) return
    observer.disconnect()
    reset()
    document.removeEventListener('click',cancel,true)
    chrome.runtime.onMessage.removeListener(present)
    chrome.storage.onChanged.removeListener(disable)
    globalThis.ai4allWatching = false
  }
  chrome.storage.onChanged.addListener(disable)
  if (!(await chrome.storage.local.get(id))[id] || !globalThis.ai4allWatching) return disable({[id]:{}}, "local")
  chrome.runtime.onMessage.addListener(present)
  document.addEventListener('click',cancel,true)
  observer.observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['class','aria-label','aria-busy','hidden']})
  check()
})()
