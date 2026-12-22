const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const body=fs.readFileSync('artifacts/powerbi/Operations.html','utf8').split('<script>')[1].split('</script>')[0]
const elements={},document={getElementById:id=>elements[id]??={value:'',style:{},add(){}},querySelectorAll:()=>[]}
document.getElementById('capacity').value='25'
document.getElementById('sort').value='late'
const context=vm.createContext({document,Option:function(){}})
vm.runInContext(body,context)
function check(expr,pattern){
  vm.runInContext(expr+';render()',context)
  assert.match(elements.view.innerHTML,pattern)
}
check('page=0',/13,221,498.11/)
check("el('state').value='RJ'",/1,759,651.13/)
check('page=1',/1,495/)
check("el('month').value='1900-01'",/No orders/)
check('page=2',/596 ranked/)
check('page=3',/21.44%/)
check("el('capacity').value='10';el('sort').value='priority'",/5.73%/)
console.log('Seven preview checks passed')
