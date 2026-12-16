"""Pack measured outputs into the offline judge's view."""

import json
from pathlib import Path
from score import cohorts
from verify import read

js = r"""
const host=$('scores');
const names={plain:'Qwen3.5-4B',three:'Qwen + 3 examples',incumbent:'Two Worlds A · Adaption',challenger:'Adaption B',rescue:'Two Worlds · Colab',rival:'Numeric Fact-Checker v3'};
const modes={translate:'Translation + exact checker',audit:'Direct JSON audit',short:'Direct label'};
const noteMode={
translate:'Each translation model uses the same checker. Only the model’s JSON enters it. A translation matches when every field, including the operator and signed change, agrees with the reference.',
audit:'The model produces its own proof and verdict. The scorer checks the supplied numbers in both worlds. It does not repair them.',
short:'For Two Worlds only an exact label is accepted. A label supplies no proof.'};
let dataset='blind',mode='short',filter='all',idx=0,who='incumbent';
const first=()=>['blind','sample'].includes(dataset);
const keys=()=>Object.keys(names).filter(k=>(k!=='rival'||mode!=='translate')&&D.m[dataset+'-'+k+'-'+(k==='rival'?'native':mode)]);
const lab=x=>'<span class="verdict '+(x==='SUPPORTED'?'good':x==='CONTRADICTED'||x==='INVALID'?'bad':'')+'">'+esc(x)+'</span>';
const opt=(k,v,s)=>'<option value="'+k+'"'+(k===s?' selected':'')+'>'+esc(v)+'</option>';
const score=(x,n)=>n?x+'/'+n+' · '+(100*x/n).toFixed(1)+'%':'—';
function draw(){
 const list=keys();if(!list.includes(who))who=list.includes('rescue')?'rescue':list.at(-1);
 const groups=dataset!=='bridge';
 let h='<p class="small">Two Worlds A is the original Adaption checkpoint. The Colab model is a separate 4B adapter trained on the new corpus. Each table shows recorded predictions. The live editor runs arithmetic locally.</p><div class="grid space"><label>Test set<select id="dataset">'+Object.entries({blind:'Adaption · 300 blind verdicts',sample:'Adaption · 90 detailed audits',gold:'Fresh cases · 60 triples and 12 control pairs',sources:'Reported rates · 12 source triples',bridge:'Answerable comparison · 24 pairs',desk:'Editorial stress test · 12 triples',replay:'L4 replay · Same 204 prompts'}).map(([k,v])=>opt(k,v,dataset)).join('')+'</select></label><label>Inference<select id="mode">'+Object.entries(modes).filter(([k])=>first()?k===(dataset==='blind'?'short':'audit'):['desk','replay'].includes(dataset)?k==='translate':true).map(([k,v])=>opt(k,v,mode)).join('')+'</select></label></div>';
 h+='<p class="small space">'+noteMode[mode]+'</p>';
 if(dataset==='gold'&&mode==='translate')h+='<p class="small space">Adaption A was trained for direct verdicts and audits. It did not produce the translation schema. Choose Direct label to see the Adaption result on these cases.</p>';
 if(first())h+='<div class="block"><span class="tag">Adaption · AutoScientist · Qwen3.5-4B</span><p>'+(dataset==='blind'?'30 complete groups, up from 6 with three examples.':'85 correct verdicts in 90 detailed responses. Only 18 of 30 proofs held up.')+'</p><p style="font:15px/1.5 system-ui">'+(dataset==='blind'?'A complete group requires one correct approval, one correct rejection and one correct request for evidence. The paired 95% interval for the gain over the three-example baseline is 15 to 33 percentage points.':'We selected 30 of the 100 groups by hash. The model had to supply two examples that preserve every figure and lead to opposite answers.')+'</p></div><div class="row space"><button id="switch">'+(dataset==='blind'?'Inspect the 90 audits →':'See how we checked the proofs →')+'</button></div><details class="space"><summary>Why we kept the original training answers</summary><p>Adaption Visualize flagged a different decision in 55 of 1,676 comparable enhanced answers. In 35, uncertainty became a contradiction. Another 424 answers lacked an unambiguous pair. We kept the original fields for all 2,100 examples.</p><p>Adaption’s preference chart favored the base 54% to 46%. This table measures correctness on separate, blinded prompts.</p></details>';
 if(['desk','replay'].includes(dataset))h+='<p class="small space">Exploratory follow-up on the same L4 with the adapter enabled and disabled. The stress set uses separately written examples. The replay repeats the primary cases and adds no new evidence groups.</p>';
 if(dataset==='bridge'&&mode==='translate')h+='<p class="small space">Both the prompted base and the Colab adapter solve all 48 with the checker. Select Direct label for the frozen public comparison.</p>';
 if(dataset==='sources')h+='<p class="small space">Nine census series and three Pew Research Center series, each paired with three constructed claims. Rates are treated as displayed. The original counts were withheld. Question type predicts the answer on this subset.</p>';
 if(dataset==='gold'&&mode==='translate')h+='<div class="block"><span class="tag">Check the scope</span><p>204 of 204 interpretations matched the reference. The checker constructed valid proofs for all 60 ambiguous claims.</p><p style="font:14px/1.5 system-ui">The Colab adapter translated the facts. This test covers four predefined claim types in synthetic text. In Direct JSON audit the model writes its own proof without the checker.</p></div>';
 if(dataset==='bridge'&&mode!=='translate')h+='<p class="small space">The public comparator receives its native table, question and proposed answer. It uses a different backbone and has no calculator enabled. The public model writes a calculation before its verdict. Direct label is the original comparison. Direct JSON audit is a separate follow-up on these same 48 claims. The native result is held fixed in both views.</p>';
 h+='<div class="scroll space"><table><thead><tr><th>System</th><th>Correct</th><th>All '+(groups?'three':'two')+'</th><th>False approvals</th><th>Missed approvals</th>'+(groups&&mode!=='short'?'<th>Valid proofs</th>':'')+(mode==='translate'?'<th>Exact facts</th>':'')+'<th>Invalid</th></tr></thead><tbody>';
 for(let k of list){
 const s=D.m[dataset+'-'+k+'-'+(k==='rival'?'native':mode)];
 h+='<tr class="'+(k===(first()?'incumbent':'rescue')?'best':'')+'"><td>'+names[k]+'</td><td>'+score(s.correct,s.n)+'</td><td>'+score(s.perfect,s.groups)+'</td><td>'+s.false_approval+'/'+(s.n-s.positive)+'</td><td>'+s.missed+'/'+s.positive+'</td>'+(groups&&mode!=='short'?'<td>'+s.proof+'/'+s.unknown+'</td>':'')+(mode==='translate'?'<td>'+(k==='rival'?'—':s.exact+'/'+s.n)+'</td>':'')+'<td>'+s.invalid+'</td></tr>';
 }
 h+='</tbody></table></div><p class="small space">False approvals count unsupported claims marked supported. Missed approvals count true claims that did not receive support. Invalid replies count as errors.</p>';
 if(dataset==='gold'&&mode==='translate'&&D.m['gold-rescue-translate']?.deltas){
 h+='<details class="space"><summary>Paired changes in complete groups</summary>';
 for(let [k,delta] of Object.entries(D.m['gold-rescue-translate'].deltas)){let [v,l,u]=delta.perfect;h+='<p>Colab adapter compared with '+names[k]+', '+(v>0?'+':'')+v+' percentage points. Paired 95% interval from '+l+' to '+u+' points.</p>'}
 h+='<p class="small">10,000 resamples of whole groups. The interval describes variation across these generated cases.</p></details>'}
 h+='<h2 class="space">Inspect the answers</h2><div class="grid"><label>System<select id="who">'+list.map(k=>opt(k,names[k],who)).join('')+'</select></label><label>Show<select id="filter">'+Object.entries({all:'All cases',errors:'Wrong or invalid answers',unsafe:'False approvals',unknown:'Insufficient evidence',controls:'Zero-rate controls',changed:(first()?'Adaption':'Colab')+' correct, base wrong',...(D.paired&&['gold','sources'].includes(dataset)?{review:'Models disagree or audit needs review',verified:'Adaption proof independently verified'}:{})}).map(([k,v])=>opt(k,v,filter)).join('')+'</select></label></div><div id="rows"></div>';
 host.innerHTML=h;
 function selectData(next){dataset=next;if(first()){mode=dataset==='blind'?'short':'audit';who='incumbent'}else if(dataset==='bridge'){mode='short';who='rival'}else {mode='translate';who='rescue'};if(dataset==='bridge'&&mode==='audit')mode='short';if(['desk','replay'].includes(dataset))mode='translate';filter='all';idx=0;draw()}
 $('dataset').onchange=e=>selectData(e.target.value);if($('switch'))$('switch').onclick=()=>selectData(dataset==='blind'?'sample':'gold');
 $('mode').onchange=e=>{mode=e.target.value;idx=0;draw()};
 $('who').onchange=e=>{who=e.target.value;idx=0;draw()};
 $('filter').onchange=e=>{filter=e.target.value;idx=0;draw()};showCase();
}
function showCase(){
 const pred=(r,k)=>D.a[(first()?'first-':['desk','replay'].includes(dataset)?'desk-':'')+k+'-'+(k==='rival'?'native':mode)]?.[r.id];
 let rows=D.rows[dataset].filter(r=>{let m=pred(r,who);return ({all:true,errors:m?.pred!==r.truth,unsafe:m?.pred==='SUPPORTED'&&r.truth!=='SUPPORTED',unknown:r.truth==='INSUFFICIENT',controls:r.group.startsWith('control'),review:D.paired?.rows[r.id]?.review,verified:D.paired?.rows[r.id]?.proof_source?.startsWith('Adaption'),changed:pred(r,first()?'incumbent':'rescue')?.pred===r.truth&&pred(r,'plain')?.pred!==r.truth})[filter]});
 if(!rows.length){$('rows').innerHTML='<div class="panel">No cases match this filter.</div>';return}
 let r=rows[idx],o=pred(r,who),n=rows.length;
 let h='<div class="row"><button id="prev">← Previous</button><span class="small">'+(idx+1)+' of '+n+'</span><button id="next">Next →</button><span class="small">'+esc(r.group)+' · '+esc(r.id)+'</span></div><article class="panel space"><p>'+esc(r.ev)+'</p><div class="quote">'+esc(r.claim)+'</div>';
 if(r.source)h+='<a href="'+esc(r.source)+'" target="_blank" rel="noopener">Read source</a>';
 h+='<div class="grid space"><div><span class="tag">Reference</span><p>'+lab(r.truth)+'</p><pre>'+esc(JSON.stringify(r.ref,null,2))+'</pre></div><div><span class="tag">'+esc(names[who])+'</span><p>'+lab(o.pred)+'</p><pre>'+esc(o.raw)+'</pre></div></div>';
 if(o.checked)h+='<details open><summary>Result of running the model’s translation</summary><pre>'+esc(JSON.stringify(o.checked,null,2))+'</pre></details>';
 const review=D.paired?.rows[r.id];
 if(review&&['gold','sources'].includes(dataset))h+='<details><summary>Two-model review · '+(review.review?'Needs review':'Verdicts agree')+'</summary><p>Exploratory replay of the Adaption audit alongside the checked Colab interpretation. Compare both to the source. Agreement can still be wrong.</p><p>Proof source · '+esc(review.proof_source||'Unavailable')+'</p><pre>'+esc(JSON.stringify(review.decision||review.reason,null,2))+'</pre><p>Adaption audit</p><pre>'+esc(D.a['incumbent-audit'][r.id].raw)+'</pre><p>Colab interpretation</p><pre>'+esc(D.a['rescue-translate'][r.id].raw)+'</pre></details>';
 h+='<details open><summary>Every claim in this group</summary>'+D.rows[dataset].filter(x=>x.group===r.group).map(x=>'<p>'+esc(x.ev)+'<br><strong>'+esc(x.claim)+'</strong></p><p>'+lab(pred(x,who).pred)+' <span class="small">Reference · '+esc(x.truth)+'</span></p>').join('')+'</details>';
 h+='<details><summary>Compare raw predictions on the same claim</summary>'+keys().map(k=>'<p><b>'+esc(names[k])+'</b> '+lab(pred(r,k).pred)+'</p><pre>'+esc(pred(r,k).raw)+'</pre>').join('')+'</details></article>';
 $('rows').innerHTML=h;$('prev').onclick=()=>{idx=(idx+n-1)%n;showCase()};$('next').onclick=()=>{idx=(idx+1)%n;showCase()}
}
function story(i){
 const row=D.live[i],a=JSON.parse(row.raw_adaption),b=row.result,c=b.decision,f=b.facts;
 const danger=b.review,parts=['Totals are missing. Either outcome fits.','100 readers returned earlier and 150 later.','200 returned earlier and 150 later.','Both model-generated examples preserve the census rates. The reported counts appear in Published figures.','Subtracting the shares gives a fall of 1.8 percentage points.','The first model computed 2.8% but still approved the 1.8% headline. The second reading caught the unit error.'];
 document.querySelectorAll('[data-story]').forEach(el=>el.setAttribute('aria-pressed',String(+el.dataset.story===i)));
 const world=c.worlds.length?'<div class="grid space">'+c.worlds.map(([x,y,u,v],j)=>'<div class="world '+(j?'negative':'')+'"><span class="tag">'+(j?'B · Claim fails':'A · Claim holds')+'</span><strong>'+u+' → '+v+'</strong><p>'+u+' of '+x+' → '+v+' of '+y+'</p></div>').join('')+'</div><p class="small space">Hypothetical counts · Proposed by Adaption A and independently checked.</p>':'';
 const math=i===5?'(62.5 − 64.3) ÷ 64.3 × 100 ≈ −2.80%':c.check;
 const suggestion=i===5?'The ownership share fell by 1.8 percentage points, a relative decline of about 2.8%.':c.rewrite;
 $('story').innerHTML='<article class="panel space"><span class="tag">Supplied evidence</span><p class="space">'+esc(row.evidence)+'</p><div class="quote">'+esc(row.claim)+'</div><div class="grid"><div><span class="tag">Adaption A · Direct audit</span><p class="space">'+lab(a.verdict)+'</p><p>'+esc(a.check)+'</p></div><div><span class="tag">Colab translation + exact check</span><p class="space">'+lab(c.verdict)+'</p><p>'+esc(math)+'</p></div></div>'+world+'<div class="block"><span class="tag">'+(danger?'Disagreement · Hold for review':'Verdicts agree · Check the source')+'</span><p>'+esc(parts[i])+'</p></div><p><strong>Suggested wording</strong></p><p>'+esc(suggestion)+'</p><details class="space"><summary>Inspect both model outputs</summary><p>Adaption audit</p><pre>'+esc(row.raw_adaption)+'</pre><p>Companion translation, formatted for readability</p><pre>'+esc(JSON.stringify(f,null,2))+'</pre><p>Exact checker</p><pre>'+esc(JSON.stringify(c,null,2))+'</pre></details></article>';
}
if(D.live){
 document.querySelectorAll('[data-story]').forEach(el=>el.onclick=()=>story(+el.dataset.story));
 $('from-source').onclick=()=>{tab('paired');story(3);window.scrollTo(0,0)};story(5)
}
draw()
"""


def export():
    from score import evaluate

    metrics = json.loads(Path("results/metrics.json").read_text())
    sets = cohorts()
    data = {"m": metrics, "rows": {}, "a": {}}
    if Path("results/stress.json").exists():
        metrics.update(json.loads(Path("results/stress.json").read_text()))
        sets["desk"] = read("data/desk.jsonl")
        sets["replay"] = sets["gold"]
        for model, rows in json.loads(
            Path("results/stress-raw.json").read_text()
        ).items():
            records = {}
            for ident, raw in rows.items():
                lab, a, _ = evaluate(raw, "translate")
                records[ident] = {"pred": lab, "raw": raw, "checked": a}
            data["a"]["desk-" + model + "-translate"] = records
    for name, rows in sets.items():
        data["rows"][name] = [
            dict(
                id=r["id"],
                group=r["group"],
                ev=r["evidence"],
                claim=r["claim"],
                truth=r["answer"]["verdict"],
                source=r.get("source"),
                ref=r["program"],
            )
            for r in rows
        ]
    for f in sorted(Path("results").glob("*-*.jsonl")):
        mode = f.stem.split("-")[-1]
        data["a"][f.stem] = {}
        for r in read(f):
            lab, a, p = evaluate(r["output"], mode)
            z = dict(raw=r["output"], pred=lab)
            if mode == "translate":
                z["checked"] = a
            data["a"][f.stem][r["id"]] = z
    from first import append

    append(data)
    if Path("results/paired.json").exists():
        data["paired"] = json.loads(Path("results/paired.json").read_text())
    from supplemental import append as append_supplement

    data["live"] = json.loads(Path("reference/tw2-Live.json").read_text())["outputs"]
    if Path("results/extra.json").exists():
        append_supplement(data)
    payload = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    target = Path("Two Worlds.html")
    target.write_text(
        Path("studio.html")
        .read_text()
        .replace(
            "<!--RESULTS-->", "<script>const D=" + payload + ";\n" + js + "</script>"
        )
    )
    print(target, target.stat().st_size)


if __name__ == "__main__":
    export()
