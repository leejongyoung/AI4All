'use strict'
const $ = id => document.getElementById(id)
const result = $('result')
const disable = $('disable')
const test = $('test')
const dialog = $('consent')
const inputs = new Map()
let pending, busy = false, revision = 0
async function refresh() {
  const current = ++revision
  const flags = await chrome.storage.local.get(services.map(s=>s.id))
  const states = await Promise.all(services.map(async s=>Boolean(flags[s.id] && await allowed(s))))
  if (current !== revision) return
  services.forEach((s,i)=>{
    inputs.get(s).checked = states[i]
    inputs.get(s).disabled = busy
  })
  test.disabled = disable.disabled = busy || !states.some(Boolean)
}
async function change(s,enable) {
  busy = true
  for (const input of inputs.values()) input.disabled = true
  test.disabled = disable.disabled = true
  try {
    if (enable && !await chrome.permissions.request(permission(s))) {
      result.textContent = '권한을 허용하지 않아 알림을 켜지 않았습니다.'
      return
    }
    const ok = await chrome.runtime.sendMessage(s ? {type:'set',id:s.id,enable} : {type:'disableAll'})
    if (!ok) throw Error()
    result.textContent = (s?s.name:'모든')+' 알림을 '+(enable?'켰습니다.':'껐습니다.')
  } catch {
    result.textContent = '설정을 변경하지 못했습니다. 브라우저의 확장 프로그램 권한을 확인해 주세요.'
  } finally {
    busy = false
    await refresh()
  }
}
for (const s of services) {
  const row = document.createElement('label')
  const icon = new Image()
  icon.src = s.id+'.png'
  icon.alt = ''
  const name = document.createElement('span')
  const host = document.createElement('small')
  host.textContent = new URL(s.url).hostname
  name.append(s.name,host)
  const input = document.createElement('input')
  input.disabled = true
  input.type = 'checkbox'
  input.id = s.id
  inputs.set(s,input)
  row.append(icon,name,input)
  $('choices').append(row)
  input.onchange = () => {
    if (!input.checked) return change(s,false)
    input.checked = false
    pending = s
    $('consent-title').textContent = s.name+' 답변 알림을 켤까요?'
    $('domain').textContent = host.textContent
    dialog.showModal()
  }
}
$('cancel').onclick = () => dialog.close()
$('approve').onclick = () => {
  dialog.close()
  change(pending,true)
}
disable.onclick = () => change(null,false)
test.onclick = async () => {
  const ok = await chrome.runtime.sendMessage({type:'test'}).catch(()=>false)
  result.textContent = ok?'테스트 알림을 요청했습니다.':'브라우저의 알림 권한을 확인해 주세요.'
}
chrome.storage.onChanged.addListener(refresh)
chrome.permissions.onRemoved.addListener(refresh)
window.addEventListener('focus',refresh)
refresh()
