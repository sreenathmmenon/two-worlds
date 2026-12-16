'use strict'
const el=id=>document.getElementById(id), put=(k,s)=>{el(k).textContent=s}
const num=n=>Number(n).toLocaleString('en-US')
const keys=['plain','three','specialist'], names=['Base 4B','Base with three examples','Adaption C']
function population(){
 const n=Number(el('population').value), count=n*101/1000
 put('total',num(n));put('later',num(count))
 put('flash',count<1030?'The draft is true here. Membership falls.':'The draft is false here. Membership rises.')
 for(const [id,target] of [['less',10000],['more',11000]])el(id).setAttribute('aria-pressed',String(n===target))
}
el('population').oninput=population
for(const [id,n] of [['less',10000],['more',11000]])el(id).onclick=()=>{el('population').value=n;population()}
population()
const choices=Array.from(el('choices').children)
choices.forEach((button,i)=>button.onclick=()=>{
 choices.forEach(c=>c.setAttribute('aria-pressed',String(c===button)))
 el('response').hidden=el('answer').hidden=false
 put('response',(i===2?'Right. ':'That is possible. ')+'Both outcomes fit. Ask how many wage and salary workers there were in each year.')
})
el('reveal').onclick=()=>{el('observed').hidden=false;el('reveal').hidden=true}
const {counts,rows}=data.bls
put('proofCount',counts.specialist.verified+' / 51');put('flips',counts.reversals+' / 51');put('settled',counts.resolved+' / 51')
function row(table,items,highlight=false){
 const line=el(table).insertRow(); if(highlight)line.className='ours'
 items.forEach(item=>{line.insertCell().textContent=item})
}
keys.forEach((key,i)=>row('proofBoard',[names[i],counts[key].verified,counts[key].invalid],i===2))
const filtered=()=>rows.filter(r=>({all:true,flip:r.source.reversal,round:!r.source.resolved,miss:!r.models.specialist.verified})[el('filter').value])
function reset(){
 const list=filtered()
 el('area').replaceChildren(...list.map(r=>new Option(r.id,r.id)))
 el('area').disabled=!list.length
 el('next').disabled=list.length<2
 if(el('filter').value==='all')el('area').value='Connecticut'
 show()
}
function add(parent,tag,text){let n=document.createElement(tag);n.textContent=text;parent.append(n);return n}
function show(){
 const list=filtered(),i=el('area').selectedIndex,r=list[i]
 el('case').hidden=!r
 if(!r){put('position','No matches');return}
 put('position',(i+1)+' of '+list.length)
 const s=r.source,ok=r.models.specialist.verified
 put('evidence',r.evidence);put('draft','“'+r.claim+'”')
 put('modelStatus',ok?'Adaption C + checker · both outcomes verified':'Adaption C · no verified proof')
 el('modelStatus').className=ok?'tab good':'bad'
 const [a,b]=r.answer.worlds
 const world=([n,m,x,y])=>num(x)+' of '+num(n)+' → '+num(y)+' of '+num(m)
 put('witness',(ok?'Checker':'Reference only')+' • True if '+world(a)+'. False if '+world(b)+'.')
 el('raw').replaceChildren()
 keys.forEach((k,j)=>{const model=r.models[k];add(el('raw'),'b',names[j]+(model.verified?' · verified':' · no credit'));add(el('raw'),'pre',model.raw)})
 const [w,v]=s.workers
 put('totals',num(w*1000)+' → '+num(v*1000)+' workers')
 put('boundName',s.resolved?'Even allowing for rounding, the estimated count '+(s.resolved>0?'rose.':'fell.'):'The rounding ranges overlap. Request the member counts.')
 const bounds=s.ranges, lo=Math.min(...bounds.flat()),hi=Math.max(...bounds.flat()),span=hi-lo||1
 bounds.forEach(([a,b],j)=>{const bar=el('r'+(j+1));bar.style.left=(100*(a-lo)/span)+'%';bar.style.width=(100*(b-a)/span)+'%'})
 put('interval',bounds.map(([a,b],j)=>(2021+j)+' range '+num(a)+'–'+num(b)).join('  ·  '))
 el('actual').hidden=true;el('stateReveal').hidden=false
 el('stateReveal').onclick=()=>{
   const correct=r.program.op==='>'?s.change>0:s.change<0
   el('actual').replaceChildren()
   add(el('actual'),'b',s.members.map(n=>num(n*1000)).join(' → ')+' union members')
   add(el('actual'),'p','The published estimates '+(correct?'support':'contradict')+' this draft.'+(s.reversal?' The rate and count moved in opposite directions.':''))
   el('actual').hidden=false;el('stateReveal').hidden=true
 }
}
el('area').onchange=show;el('filter').onchange=reset
el('next').onclick=()=>{const s=el('area');s.selectedIndex=(s.selectedIndex+1)%s.options.length;show()}
reset()
const {transfer,heldout,switch36,direction,retry}=data.score
for(const [title,stats] of [
 ['Reused synthetic triples',keys.map(k=>heldout[k])],
 ['New denominator stories',keys.map(k=>switch36[k])],
 ['New stories, unseen pairs only',keys.map(k=>data.score.unseen_pairs_only[k])],
 ['Published-rate triples',keys.map(k=>transfer[k].sources)],
 ['Table pairs',keys.map(k=>transfer[k].tables)]]){
 row('board',[title,...stats.map(r=>(r.complete??r.perfect)+' / '+r.groups)],title==='New denominator stories')
}
const tab=transfer.specialist.tables
put('rival',tab.correct+' of 48 table claims')
put('comparison','C plus the checker recovered '+tab.exact+' exact programs. The plain base scored '+transfer.plain.tables.correct+' decisions and the prompted base '+transfer.three.tables.correct+' using that checker. The public model got '+transfer.native.tables.correct+' in its own format.')
put('signed','On 120 signed-change claims C got '+direction.specialist.old+' correct, versus '+direction.three.old+' for three examples and '+direction.plain.old+' for the plain base. The same language rule brought those scores to '+direction.specialist.new+', '+direction.three.new+' and '+direction.plain.new+'.')
const t=retry.direction
put('retry','In a separate replay, retrying the '+t.retries+' rejected answers with the original training instruction yielded '+t.recovered+' new valid, correct verdicts and '+t.new_errors+' wrong decisions before the sign rule. '+t.unusable+' remained unusable. With the direction rule applied after the retry, '+t.direction_rule.new+' of 120 decisions were correct, with '+t.direction_rule.after+' false approvals.')

const revision=data.score.review_replay.jurisdictions
put('replay','The model sometimes read calendar years as population totals or proposed a threshold for a claim that gave none. After seeing these errors I added a check that can suggest removing those fields. On replay, verified proof counts were '+keys.map((k,i)=>names[i]+' '+revision[k].verified_after_review).join(', ')+'. These are retrospective proposals. The software keeps the original response and flags the change for review.')
keys.forEach((k,i)=>{const f=data.score.forward51[k],a=f.original,b=f.reviewed;row('forward',[names[i],a.exact,a.correct,a.false_approval,b.exact,b.correct],i===2)})

keys.forEach((k,i)=>{const r=data.score.optional_retry[k];row('extra',[names[i],r.retried,r.original.correct,r.reviewed.correct,r.reviewed.false_approval],i===2)})

const totals=data.score.production_replay
put('verifiedRun','The specialist and checker recovered '+totals.exact+' exact readings out of '+totals.n+' in this replay. '+totals.interventions+' cases involved a retry or a correction. Each needs human review. This diagnostic was added after examining first-pass results. It is specific to these exercises.')
function receipt(){
 const active=data.receipts.find(item=>item.id===el('traceRegion').value)
 if(!active)return
 const reading=active.reading
 put('traceQuestion',active.evidence)
 put('traceClaim',active.claim)
 put('traceAnswer',reading.decision?.verdict||'Hold for review')
 put('traceReason',(reading.changes.length?reading.changes.join(' '):'No retry or rule change.')+' '+(reading.decision?.check||reading.hold))
 put('traceRaw',JSON.stringify({first:reading.first_attempt??reading.raw,retry:reading.first_attempt?reading.raw:undefined,changes:reading.changes,finalReading:reading.facts,reference:active.expected,referenceVerdict:active.truth},null,2))
}
function resetTrace(){
 const options=data.receipts.filter(r=>el('traceScope').value==='all'||r.reading.changes.length)
 el('traceRegion').replaceChildren(...options.map(r=>new Option(r.id,r.id)))
 receipt()
}
el('traceScope').onchange=resetTrace;el('traceRegion').onchange=receipt;resetTrace()
