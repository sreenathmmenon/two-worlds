from pathlib import Path as P
import sys,json
grid=P('../publishing/repo/grid')
sys.path.insert(0,str(grid))
import design as D
events=D.season(P('source'))
rows=D.make(events)
for obj,name in [(events,'season'),(D.examples(),'matched')]:
 (grid/(name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
for obj,name in [(rows,'gold'),(D.questions(rows),'questions')]:
 P(name+'.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in obj))
print(len(rows),sum(D.parser(r['evidence'],r['claim'])==r['ref'] for r in rows))
