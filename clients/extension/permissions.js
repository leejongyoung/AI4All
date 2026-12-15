'use strict'
const originOf = s => new URL(s.url).origin
const hostPattern = s => originOf(s)+'/*'
const alertPermissions = ['notifications','scripting']
const permission = s => ({permissions:alertPermissions,origins:[hostPattern(s)]})
const allowed = s => chrome.permissions.contains(permission(s))
const match = s => originOf(s)+({all:'/modu/*',ieum:'/moai*',talk:'/*'})[s.id]
