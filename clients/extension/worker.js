'use strict'
importScripts('services.js','permissions.js')
const enabled = async s => (await chrome.storage.local.get(s.id))[s.id] && await allowed(s)
const scriptId = s => 'observe-'+s.id
// Serialize changes across settings tabs, browser revocations and startup.
let queue = Promise.resolve()
function enqueue(work) {
  const next = queue.then(work)
  queue = next.catch(()=>{})
  return next
}
async function unregister(s) {
  if (!chrome.scripting) return
  const ids = [scriptId(s)]
  if ((await chrome.scripting.getRegisteredContentScripts({ids})).length)
    await chrome.scripting.unregisterContentScripts({ids})
}
async function turnOff(s) {
  await chrome.storage.local.remove(s.id)
  try {
    await unregister(s)
    if (chrome.notifications) {
      const pending = Object.keys(await chrome.notifications.getAll())
      await Promise.all(pending.filter(k=>k.startsWith(s.id+':')).map(k=>chrome.notifications.clear(k)))
    }
  } finally {
    await chrome.permissions.remove({origins:[hostPattern(s)]})
    const flags = await chrome.storage.local.get(services.map(x=>x.id))
    if (!Object.values(flags).some(Boolean)) {
      if (chrome.notifications) await chrome.notifications.clear('test').catch(()=>{})
      await chrome.permissions.remove({permissions:alertPermissions})
    }
  }
  return true
}
async function turnOn(s) {
  if (!await allowed(s)) return false
  try {
    const id = scriptId(s)
    const matches = [match(s)]
    await unregister(s)
    await chrome.storage.local.set({[s.id]:true})
    await chrome.scripting.registerContentScripts([{id,matches,js:['observe.js'],allFrames:false}])
    for (const tab of await chrome.tabs.query({url:matches})) {
      if (!tab.incognito && !tab.discarded)
        await chrome.scripting.executeScript({target:{tabId:tab.id},files:['observe.js']}).catch(()=>{})
    }
    return true
  } catch {
    await turnOff(s)
    return false
  }
}
async function reconcile() {
  for (const s of services) {
    if ((await chrome.storage.local.get(s.id))[s.id]) {
      if (!await allowed(s)) await turnOff(s)
      else if (!(await chrome.scripting.getRegisteredContentScripts({ids:[scriptId(s)]})).length)
        await turnOn(s)
    } else await unregister(s)
  }
}
const sync = () => enqueue(reconcile)
chrome.permissions.onRemoved.addListener(sync)
chrome.runtime.onStartup.addListener(sync)
chrome.runtime.onInstalled.addListener(sync)
async function notify(id,title,message) {
  bindClicks()
  await chrome.notifications.create(id,{type:'basic',iconUrl:'icon128.png',title,message})
  return true
}
async function handle(msg,sender) {
  if (sender.id!==chrome.runtime.id || sender.frameId!==0 || !msg) return false
  if (sender.url===chrome.runtime.getURL('settings.html')) {
    if (msg.type==='test') {
      for (const s of services) if (await enabled(s))
        return notify('test','모두의 AI 도우미','테스트 알림입니다.')
      return false
    }
    if (msg.type==='disableAll') {
      for (const s of services) if ((await chrome.storage.local.get(s.id))[s.id]) await turnOff(s)
      return true
    }
    const s = services.find(x=>x.id===msg.id)
    if (msg.type==='set' && s && typeof msg.enable==='boolean') return msg.enable ? turnOn(s) : turnOff(s)
  }
  if (msg.type!=='ready'||!sender.tab||sender.tab.incognito||!sender.documentId) return false
  const s = services.find(x=>originOf(x)===sender.origin)
  if (!s || !sender.url?.startsWith(match(s).slice(0,-1)) || !await enabled(s)) return false
  return notify([s.id,sender.tab.id,sender.documentId].join(':'),s.name+' 답변이 도착했어요','눌러서 대화로 돌아가세요.')
}
chrome.runtime.onMessage.addListener((msg,sender,respond)=>{
  enqueue(()=>handle(msg,sender)).then(respond,()=>respond(false))
  return true
})
async function focusAnswer(id) {
  await chrome.notifications.clear(id)
  if (id==='test') return
  const [key,number,documentId] = id.split(':')
  const s = services.find(x=>x.id===key)
  if (!s || !await enabled(s)) return
  const tabId = Number(number)
  if (!await chrome.tabs.sendMessage(tabId,{type:'present'},{documentId})) return
  const tab = await chrome.tabs.update(tabId,{active:true})
  await chrome.windows.update(tab.windowId,{focused:true})
}
function bindClicks() {
  if (chrome.notifications && !chrome.notifications.onClicked.hasListener(onClick))
    chrome.notifications.onClicked.addListener(onClick)
}
function onClick(id) { focusAnswer(id).catch(()=>{}) }
chrome.permissions.onAdded.addListener(bindClicks)
bindClicks()
