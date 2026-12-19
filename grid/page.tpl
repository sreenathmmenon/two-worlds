<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='21' cy='16' r='11' fill='%239ac784'/%3E%3Ccircle cx='11' cy='16' r='11' fill='%2318634e'/%3E%3C/svg%3E"><title>Two Worlds · Same numbers, different races</title>
<meta name="description" content="Test a headline against two real races, then inspect the evidence, raw model readings and baselines for all 24 races in 2025.">
<style>
:root{--ink:#102f2a;--paper:#faf9f3;--green:#18634e;--lime:#ceef98;--clay:#a44222;--muted:#52675f;--line:#c9d5cb;--serif:Georgia,'Times New Roman',serif}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.52 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-variant-numeric:tabular-nums}
main,header,footer{width:min(1100px,91%);margin:auto}
header,nav,.row,footer,.key{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px 24px}
header,footer{padding:19px 0;border-bottom:1px solid var(--line)}
header,footer,nav{font-size:14px}
a{color:var(--green);text-underline-offset:4px}
a:hover{color:var(--clay)}
.logo{display:inline-flex;align-items:center;gap:11px;color:var(--ink);font:26px var(--serif);letter-spacing:-1px;text-decoration:none}
.logo i{display:inline-block;width:20px;height:20px;border-radius:50%;background:var(--green);box-shadow:10px 0 #a6c989;margin-right:9px}
h1,h2,h3,p,blockquote{margin:0}
h1,h2,blockquote{font:normal clamp(40px,5.3vw,70px)/1.02 var(--serif);letter-spacing:-.045em;text-wrap:balance}
em{color:var(--green)}
h2{font-size:clamp(32px,3.5vw,49px);margin:9px 0 17px}
h3{font-size:19px}
article{border-bottom:1px solid var(--line);padding:45px 0}
p{max-width:72ch;margin:13px 0 0}
.cap{font-size:11px;line-height:1.45;letter-spacing:.15em;text-transform:uppercase;font-weight:750;color:var(--green)}
small,.note{font-size:14px;color:var(--muted);line-height:1.55}
button,select{font:inherit;font-size:15px;color:var(--ink);padding:11px 15px;cursor:pointer;border:1px solid #9caea4;border-radius:9px;background:#fffefa;max-width:100%}
button{font-weight:650;min-height:45px}
button:hover,select:hover{border-color:var(--green);background:#eaf4de}
button:focus-visible,select:focus-visible,a:focus-visible,summary:focus-visible,input:focus-visible{outline:3px solid #da7128;outline-offset:4px}
.intro{display:grid;grid-template-columns:1fr 1.02fr;align-items:center;gap:4.4%;padding:38px 0 32px;border:0}
h1{margin:13px 0 22px}
.intro p{max-width:44ch}
blockquote{font-size:clamp(21px,2.16vw,30px);line-height:1.17;letter-spacing:-.02em;padding-left:15px;border-left:3px solid #bc5d32;margin:20px 0}
.question{display:flex;gap:8px;flex-wrap:wrap;margin:15px 0 0}
.question button:first-child,button[aria-pressed=true]{background:var(--ink);color:white;border-color:var(--ink)}
.question button[aria-pressed=true]{background:var(--lime);color:var(--ink)}
.question button:hover{background:#256349;color:white}
.board{position:relative;background:var(--ink);color:var(--paper);padding:clamp(20px,2.8vw,34px);border-radius:21px;overflow:hidden}
.board:before{content:"";display:block;height:12px;position:absolute;inset:0 0 auto;background:repeating-conic-gradient(#ffffff21 0 25%,transparent 0 50%) 0 / 24px 24px}
.board .cap{color:var(--lime)}
.board h3{font:normal 25px var(--serif);letter-spacing:-.6px;margin:2px 0 12px}
.board small{color:#d3e2d7;font-size:13px}
.race{margin-top:16px}
.race+.race{padding-top:16px;border-top:1px solid #416057}
.race .row{gap:7px}
.tally{font:normal 27px var(--serif);color:var(--lime);letter-spacing:-1px;line-height:1.15}
.tiles{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;margin:6px 0}
.tile{display:grid;place-items:center;line-height:1;aspect-ratio:1.16;border-radius:4px;background:#38564f;font:bold 14px system-ui}
.top{outline:1px solid #c5d6ce;outline-offset:-1px}
.full{background:#d9ebdc;color:var(--ink)}
.full.top{background:var(--lime);color:var(--ink)}
.key{gap:8px 15px;justify-content:flex-start;font-size:12px;margin-top:14px;color:#edf2e8}
.key b{color:var(--lime)}
.tip{border:1px solid #b9d2b4;border-radius:12px;padding:16px 20px;background:#eef5e6}
.tip p{margin:4px 0}
.band{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;border-block:1px solid var(--line);margin:14px 0;padding:23px 0}
.band strong{font:normal clamp(32px,4vw,48px) var(--serif);letter-spacing:-.05em;display:block}
.band div+div{border-left:1px solid var(--line);padding-left:26px}
.band span{font-size:15px}
.panel{padding:24px;background:#fffefa;border:1px solid var(--line);border-radius:15px;margin-top:20px}
.split{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.panel p{margin:8px 0 12px}
input[type=range]{width:100%;accent-color:var(--green);cursor:ew-resize;margin:14px 0 0}
#possible{display:block;font:normal 26px/1.3 var(--serif);margin:8px 0 0}
#answer{margin-bottom:20px}
#answer h3,.yes{color:var(--green)}
.no{color:var(--clay)}
.scroll{overflow:auto;margin-top:23px}
table{font-size:15px;width:100%;text-align:right;border-collapse:collapse}
th,td{padding:12px 9px;border-bottom:1px solid var(--line);min-width:76px}
th:first-child,td:first-child{text-align:left;min-width:150px}
thead th{font-size:12px;vertical-align:bottom}
tbody th{font-weight:550}
tr.best{background:#e1efd3;font-weight:700}
tr.best th{font-weight:750}
summary{cursor:pointer;font-weight:650;color:var(--green);padding:13px 0}
.bar{height:8px;border-radius:10px;background:#e3e9e2;margin:4px 0 12px}.bar i{display:block;background:#788f82;height:100%;border-radius:10px}details{margin:12px 0 0}
label{display:flex;flex-direction:column;gap:6px;font-size:14px;font-weight:620}
select{font-weight:400;width:100%}
.tools{display:grid;grid-template-columns:1fr 1fr;gap:12px}
code,pre{font:14px/1.5 ui-monospace,monospace;overflow-wrap:anywhere;white-space:pre-wrap}
pre{background:#eff2ec;padding:14px;border-radius:10px;margin:12px 0}
#claim{font:normal 25px/1.23 var(--serif);letter-spacing:-.02em}
#detail{margin:19px 0 0}
.result{font-size:14px;font-weight:650;display:block;margin-top:12px}
.metric{font-weight:720}
[hidden]{display:none!important}
footer{margin-bottom:35px;border:0}
@media(max-width:790px){.intro,.split{grid-template-columns:1fr;gap:22px}.intro{padding-top:26px}.intro p{max-width:100%}.board{max-width:550px;width:100%;margin:auto}article{padding:30px 0}.band{gap:12px}.band div+div{padding-left:13px}.band span{font-size:13px;display:block;line-height:1.4}.panel{padding:17px}.key{font-size:11px}.tile{font-size:12px}.tools{grid-template-columns:1fr}.scroll th:first-child{position:sticky;left:0;background:var(--paper);min-width:118px}.scroll tr.best th:first-child{background:#e1efd3}.scroll th,.scroll td{padding:10px 7px}nav{gap:15px}.race h3,.tally{font-size:22px}body{font-size:16px}}
@media(prefers-reduced-motion:no-preference){.revealed .full{animation:show .32s both}@keyframes show{from{opacity:.3;transform:translateY(5px)}}}
</style></head>
<body><header><a class="logo" href="index.html"><i></i>Two Worlds</a><nav><a href="#score">Results</a><a href="#inspect">Raw answers</a><a href="#method">Method</a></nav></header>
<main>
<article class="intro">
<div>
<div class="cap">The race desk &nbsp; / &nbsp; 2025 season</div>
<h1>Same numbers.<br><em>Different races.</em></h1>
<p>Two Grands Prix each listed <b>20 drivers</b>. In each race, <b>10</b> had a top-ten grid spot and <b>14</b> completed as many laps as the winner.</p>
<blockquote>“At least nine drivers did both.”</blockquote>
<p>Can you publish that from the totals alone?</p>
<div class="question" role="group" aria-label="Your verdict"><button id="show">Show me the records</button><button id="publish">Yes</button><button id="hold">Need more evidence</button></div>
</div>
<div class="board"><div class="cap">Two real results &nbsp; / &nbsp; 20 drivers each</div>
<div class="race"><div class="row"><h3>Australia</h3><span id="t1" class="tally">? of 10</span></div>
<div class="tiles" id="race1" aria-hidden="true"></div><small id="f1">14 full-distance drivers · 57 laps</small></div>
<div class="race"><div class="row"><h3>Saudi Arabia</h3><span id="t5" class="tally">? of 10</span></div>
<div class="tiles" id="race5" aria-hidden="true"></div><small id="f5">14 full-distance drivers · 50 laps</small></div>
<div class="key"><span>Top row · first ten grid slots</span><span id="legend">? · lap counts hidden</span></div>
</div></article>
<div class="tip" aria-live="polite" id="answer" hidden><h3 id="response"></h3>
<p>Australia had <b>nine</b> drivers in both groups. Saudi Arabia had <b>eight</b>. The headline was true in one race and false in the other. Two Worlds correctly asked for the overlap in both.</p>
<p class="note">Each tile represents a driver, grouped by grid half and then by lap completion. <a href="#inspect">Check the original records and model readings ↓</a></p></div>
<section class="band" aria-label="Released adapter on first attempts">
<div><strong>24/24</strong><span>Races with all three verdicts correct</span></div>
<div><strong>72/72</strong><span>Exact readings on the first attempt</span></div>
<div><strong>0/48</strong><span>Unsupported claims approved</span></div>
</section>
<article id="proof">
<div class="split"><div><div class="cap">01 &nbsp; / &nbsp; The missing fact</div><h2>What do the totals prove?</h2>
<p>Only ten listed drivers were outside the first ten grid slots. Even if all ten ran the full distance, at least four of the fourteen had to come from the front ten. At most ten could have done so.</p><p>Try every possible overlap. The two totals stay fixed as the headline changes.</p></div>
<div class="panel"><div class="row"><label for="overlap">Drivers in both groups</label><b id="count"></b></div><input id="overlap" type="range" min="4" max="10" value="8">
<div class="row note"><span>4 minimum</span><span>10 maximum</span></div><output id="possible" for="overlap"></output><p class="note" id="math"></p></div></div>
</article>
<article id="score"><div class="cap">02 &nbsp; / &nbsp; First attempts</div><h2>Three decisions per race</h2>
<p>One headline follows from the totals, one is impossible and one needs the actual driver records. A race counts only if the reader gets <b>all three</b> right. Every reader uses the same arithmetic checker.</p>
<div class="scroll" tabindex="0" aria-label="Reader comparison"><table><thead><tr><th scope="col">Reader</th><th scope="col">Complete<br>races /24</th><th scope="col">Exact<br>readings /72</th><th scope="col">Correct<br>verdicts /72</th><th scope="col">Valid approvals /24</th><th scope="col">False approvals /48</th><th scope="col">Invalid /72</th></tr></thead><tbody id="scores">PRIMARY_TABLE</tbody></table></div>
<p class="note">Qwen3.5-4B on the same four-bit base, greedy decoding, no retries. Mixed examples cover three tasks. Matched examples are all about overlap. Invalid readings count as misses.</p>
<p>PRIMARY_NOTE</p>
<div class="split">
<div class="panel"><div class="cap">Prompt length &nbsp; / &nbsp; 72 questions</div>
<h3 style="margin:8px 0">77% fewer input tokens</h3>
<div class="row note"><span>Two Worlds</span><strong>17,266</strong></div>
<div class="bar"><i style="width:22.52%;background:#19624f"></i></div>
<div class="row note"><span>Three overlap examples</span><strong>75,730</strong></div>
<div class="bar"><i style="width:98.78%"></i></div>
<div class="row note"><span>Three mixed examples</span><strong>76,666</strong></div>
<div class="bar"><i style="width:100%"></i></div>
<p class="note">The same question with no examples saves 812 input tokens versus matched prompting. These <a href="grid/tokens.csv">token counts</a> exclude outputs, training, adapter storage and any prefix caching. They measure prompt length only.</p></div>
<div class="panel"><div class="cap">Miami &nbsp; / &nbsp; A reversed verdict</div><h3 style="margin:8px 0">“Fewer than three” became “at least three.”</h3>
<p>Of 20 drivers, 10 held a top-ten slot and 13 completed the full distance. At least three had to do both. Mixed prompting reversed the comparison and approved an impossible headline.</p>
<p>Two Worlds preserved the words “fewer than” as <code>&lt; 3</code>. The same checker rejected it.</p><button id="miami">Inspect both readings ↓</button></div></div>
<details><summary>All five checkpoints got 72/72 · compare the reruns</summary><div class="scroll"><table><thead><tr><th>Training run</th><th>Complete races /24</th><th>Exact /72</th><th>Correct /72</th><th>Valid approvals /24</th><th>False approvals /48</th><th>Invalid /72</th></tr></thead><tbody>REPEAT_TABLE</tbody></table></div><p class="note">Exploratory extension using all four existing reruns. Training settings differ. No model was selected or changed here. <a href="field-check.html#repeats">Earlier training comparison</a></p></details>
</article>
<article id="inspect"><div class="cap">03 &nbsp; / &nbsp; Replay all 72 decisions</div><h2>Read the evidence for yourself</h2>
<p>Choose a race and headline. See exactly what each reader returned before any review. These are saved first responses. <a href="https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Two-Worlds-Live.ipynb">Try a new claim on a GPU ↗</a></p>
<div class="panel">
<div class="tools"><label>Race<select id="event"></select></label><label>Claim<select id="type"><option value="2">Needs the records</option><option value="0">Proved by totals</option><option value="1">Ruled out by totals</option></select></label></div>
<div id="detail"><div class="cap">Evidence supplied</div><p id="evi"></p><p id="claim"></p>
<div class="tip"><strong id="gold"></strong><p id="prooftext"></p></div>
<div class="split" style="margin-top:20px"><div><label>Reader<select id="reader"></select></label><div aria-live="polite" id="reading"></div><pre id="raw"></pre><div id="compare" hidden><span class="note">Two Worlds on this claim</span><div id="vs" class="result"></div><pre id="own"></pre></div></div>
<div><div class="cap">What actually happened</div><p id="observed"></p><p id="source" class="note"></p><p class="note" id="exception"></p></div></div>
<details><summary>Reference fields and verification</summary><pre id="ref"></pre><p class="note">The independent verifier enumerates all possible intersections, including the endpoints. A correct verdict alone does not require a perfect reading.</p></details></div>
</div>
</article>
<article id="method"><div class="cap">04 &nbsp; / &nbsp; How to audit the result</div><h2>Two different questions</h2>
<div class="split"><div><h3>What follows from the summary?</h3><p>We wrote three headlines for each race using four recurring formats. The reader saw the race name and group totals. It never saw driver identities or the answer key. Our checker tests every feasible overlap. The 72 questions share 24 races and repeated wording.</p></div>
<div><h3>What do the records say?</h3><p>We matched the grid positions and completed laps in 479 driver results from <a href="https://github.com/jolpica/jolpica-f1">Jolpica F1</a>. A separate check joined car numbers across 24 official starting grids and results. The four counts agreed for 23 races. Of the 24 headlines the totals could not resolve, <b>13 turned out true and 11 false</b> in the frozen records. Two Worlds held all 24.</p></div></div>
<details><summary>Why Las Vegas differs between sources</summary>
<p>The <a href="https://www.formula1.com/en/results/2025/races/1274/las-vegas/race-result">official result</a> omits laps for two disqualified drivers. Jolpica records 50 laps each. We kept Jolpica as planned. Counting only displayed full-distance entries gives 13 instead of 15 and seven in both groups instead of nine. These are different definitions. Blank lap counts are unknown. The two races in the opening example agree across sources.</p>
<p>For the original Las Vegas headlines, the lower bound shifts from five to three if the two blank lap counts are treated as outside the full-distance group. “Fewer than five” then changes from contradicted to insufficient. “Fewer than nine” still needs the records, but its observed truth flips. “At most ten” remains supported. No altered inputs are included in the scores. <a href="grid/cross.csv">Inspect all 24 comparisons</a>.</p></details>
<details><summary>What this test can and cannot show</summary><p>This measures structured reading on constructed questions derived from public records. It does not measure factual recall, open-ended reporting or performance on arbitrary sports coverage. The model previously learned overlap tasks on surveys and clubs. All 204 overlap training examples have larger populations. Public pretraining exposure is unknown. Where the layout is fixed, the dedicated parser is sufficient.</p></details>
<p class="note"><a href="https://github.com/sreenathmmenon/two-worlds/blob/2b0064b3dc95691ed0fbcf13a909640a28334677/grid/Protocol.md">Protocol published before inference</a> · <a href="https://github.com/sreenathmmenon/two-worlds/tree/main/grid">All predictions and code</a> · <a href="grid/results.csv">Results CSV</a> · <a href="https://www.formula1.com/en/results/2025/races">Official season</a></p>
</article>
</main>
<footer><a href="index.html">← Two Worlds</a><nav><a href="external.html">136 external cases</a><a href="field-check.html#repeats">Five training runs</a><a href="https://github.com/sreenathmmenon/two-worlds">GitHub ↗</a></nav></footer>
<script>
const data=REPLAY_DATA;
const by=id=>document.getElementById(id), put=(id,text)=>{by(id).textContent=text};
const decisions={SUPPORTED:'Supported',CONTRADICTED:'Contradicted',INSUFFICIENT:'Insufficient evidence',INVALID:'Invalid reading'};
function draw(reveal){
 for(const i of [1,5]){
  const host=by('race'+i),race=data.events[i-1],both=race.actual;
  host.replaceChildren();
  host.classList.toggle('revealed',reveal);
  for(let j=0;j<20;j++){
   const tile=document.createElement('span');
   const done=reveal&&(j<both||(j>=10&&j<10+race.b-both));
   tile.className='tile'+(j<10?' top':'')+(done?' full':'');
   tile.textContent=reveal?(done?'✓':'–'):'?';
   host.append(tile)
  }
  put('t'+i,(reveal?both:'?')+' of 10');
  put('f'+i,reveal?(both>=9?'Headline true':'Headline false')+' · '+both+' of the front ten ran all '+race.laps+' laps':'14 full-distance drivers · '+race.laps+' laps')
 }
 put('legend',reveal?'✓ full distance    – fewer laps':'? · lap counts hidden');
}
draw(false);
for(const id of ['show','publish','hold']){
 by(id).addEventListener('click',()=>{
  const reveal=id!=='show'||by('answer').hidden;
  draw(reveal);by('answer').hidden=!reveal;
  put('show',reveal?'Hide records':'Show me the records');
  for(const opt of ['publish','hold'])by(opt).setAttribute('aria-pressed',String(reveal&&id===opt));
  put('response',id==='hold'?'Correct. You need the driver records.':id==='publish'?'Check the second race before publishing.':'The totals allow both outcomes.');
 })
}
function update(){
 const k=Number(by('overlap').value);
 put('count',k+' drivers');
 put('possible',k>=9?'True in this scenario':'False in this scenario');
 put('math',k+' from the front ten + '+(14-k)+' from the other ten = 14 at full distance. '+(k===9?'Australia had this split.':k===8?'Saudi Arabia had this split.':'This split also fits the summary.'));
}
by('overlap').addEventListener('input',update);update();
for(const r of data.events)by('event').add(new Option(String(r.round).padStart(2,'0')+' · '+r.name,r.round));
for(const [k,label] of Object.entries(data.names))by('reader').add(new Option(label,k));
function read(){
 const race=data.events[Number(by('event').value)-1],item=data.cases['gp-'+String(race.round).padStart(2,'0')+'-'+by('type').value],v=item.ref;
 const ans=item.answers[by('reader').value],x=race.actual,ok={'<':x<v.value,'>':x>v.value,'<=':x<=v.value,'>=':x>=v.value,'=':x===v.value}[v.op];
 put('evi',item.evidence);put('claim','“'+item.claim+'”');
 put('gold',decisions[item.label]+' from the totals');
 const lo=Math.max(0,v.a+v.b-v.n),hi=Math.min(v.a,v.b);
 put('prooftext','Between '+lo+' and '+hi+' drivers could be in both groups. '+({SUPPORTED:'Every possible count satisfies this headline.',CONTRADICTED:'No possible count satisfies this headline.',INSUFFICIENT:'Some counts support it and others contradict it.'}[item.label]));
 put('reading',decisions[ans.verdict]+' · '+(ans.exact?'All fields exact':ans.correct?'Right verdict, incorrect fields':'Miss'));
 by('reading').className='result '+(ans.exact?'yes':'no');put('raw',ans.raw);
 by('compare').hidden=by('reader').value==='specialist';
 const tw=item.answers.specialist;
 put('vs',decisions[tw.verdict]+' · '+(tw.exact?'All fields exact':'Check fields'));put('own',tw.raw);
 put('ref',JSON.stringify(v,null,2));
 put('observed',x+' drivers in the first ten grid slots completed '+race.laps+' laps. The headline was '+(ok?'true':'false')+' in the frozen records.');
 const src=by('source');src.replaceChildren();
 for(const [k,t] of [['grid','Starting grid'],['race','Race result'],['api','Jolpica data']]){
  const a=document.createElement('a');a.href=race[k];a.textContent=t;if(src.firstChild)src.append(' · ');src.append(a);
 }
 put('exception',race.round===22?'Las Vegas includes two disqualified drivers with full lap counts in Jolpica. The official result omits their laps. See the source check below.':'All four counts match the official tables.');
}
by('miami').addEventListener('click',()=>{
 by('event').value='6';by('type').value='1';by('reader').value='three';read();
 by('event').focus({preventScroll:true});by('inspect').scrollIntoView()
});
for(const id of ['reader','type','event'])by(id).addEventListener('change',read);
read();
</script></body></html>
