// Render the hero's flower as a standalone mark. Run with @resvg/resvg-js installed.
const fs = require('node:fs')
const path = require('node:path')
const { Resvg } = require('@resvg/resvg-js')
const site = path.resolve(__dirname, '..')
const source = fs.readFileSync(path.join(site,'friends.svg'),'utf8')
const start = source.indexOf('<g transform="rotate(-10 280 218)')
const end = source.indexOf('<g transform="rotate(-13',start)
if(start<0 || end<0) throw Error('Missing mascot group')
const face = source.slice(start,end).replace('<g fill="white">','<g transform="translate(280 218) scale(1.25) translate(-280 -218)"><g fill="white">')
const svg = source.split('</defs>')[0].replace('0 0 650 490','80 18 400 400').replace('stroke-width="5"','stroke-width="8"')+'</defs>\n'+face+'</g></svg>\n'
fs.writeFileSync(path.join(site,'flower.svg'),svg)
for(const [file,value] of [['flower.png',180], ['clients/icons/guide.png',512]]){
 const png=new Resvg(svg,{fitTo:{mode:'width',value}}).render().asPng()
 const target=file.startsWith('clients') && !fs.existsSync(path.join(site,'clients')) ? path.dirname(site) : site
 fs.writeFileSync(path.join(target,file),png)
}
