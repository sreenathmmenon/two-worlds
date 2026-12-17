// Run with node newsroom/test_counterexamples.js
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')
const demo = vm.runInNewContext(fs.readFileSync(path.join(__dirname,'counterexamples.js'),'utf8')+'\ndemonstrate')
assert.match(demo('0','2','','',false)[0],/rose/)
assert.match(demo('0','0','','',false)[0],/Both counts were zero/)
assert.match(demo('0','2','','',true)[0],/Both outcomes/)
assert.match(demo('10.3','10.1','10000','11000',false)[0],/rose/)
assert.match(demo('10.3','10.1','10000','10000',false)[0],/fell/)
assert.match(demo('0.0','0.1','10000','10000',true)[0],/overlap/)
assert.throws(()=>demo('10.3','1','3','5',false))
assert.throws(()=>demo('10.33','1','','',true))
assert.throws(()=>demo('0','1','100','',false))
assert.throws(()=>demo('101','1','','',false))
for (const a of ['0.01','100','0.1','50','99.99']) {
  for (const b of ['0.01','1','100','0.1','43.67']) {
    const lines = demo(a,b,'','',false)
    for (const [i,line] of lines.slice(1).entries()) {
      const [x,n,y,m] = line.replaceAll(',','').match(/\d+/g).map(Number)
      assert.equal(x*10000,Math.round(Number(a)*100)*n)
      assert.equal(y*10000,Math.round(Number(b)*100)*m)
      assert.ok(i===0 ? y>x : y<x)
    }
  }
}
console.log('Exact, rounded, invalid-input and 50 generated opposite outcomes passed.')
