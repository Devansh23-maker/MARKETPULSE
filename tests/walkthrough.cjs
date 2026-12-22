const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const root='artifacts/powerbi/gallery/'
const script=fs.readFileSync(root+'walkthrough.html','utf8').split('<script>')[1].split('</script>')[0]
const nodes={},document={querySelector:k=>nodes[k]??={}}
let tick
const c=vm.createContext({document,setInterval:f=>{tick=f;return 1},clearInterval:()=>{tick=null}})
vm.runInContext(script,c)
c.toggle()
for(let i=1;i<=9;i++){
 assert.ok(fs.statSync(root+nodes['#frame'].src).size>20000)
 assert.ok(nodes['#caption'].textContent.startsWith(i+' /'))
 if(i<9)tick()
}
assert.equal(tick,null)
c.go(-1)
assert.match(nodes['#frame'].src,/08-Drill/)
console.log('9 captured steps, playback, end stop and reverse verified')
