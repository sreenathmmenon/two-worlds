import re,csv,json,subprocess,time,html
from pathlib import Path as P
import tempfile
here=P(__file__).resolve().parent
work=tempfile.TemporaryDirectory()
folder=P(work.name)
index=folder / "official.html"
subprocess.run(["curl","-qfsSL","--max-time","30","https://www.formula1.com/en/results/2025/races","-o",str(index)],check=True)
urls=list(dict.fromkeys(re.findall(r'/en/results/2025/races/[0-9]+/[\w-]+/race-result',index.read_text())))
assert len(urls)==24
def table(i,url):
 p=P(folder,str(i)+'-'+url.split('/')[-1]+'.html')
 if not p.exists():
  time.sleep(.55)
  subprocess.run(['curl','-qfsSL','--max-time','20','--retry','1',url,'-o',str(p)],check=True)
 text=p.read_text()
 rows=[[' '.join(html.unescape(re.sub('<[^>]+>',' ',v)).split())for v in re.findall('<t[hd][^>]*>(.*?)</t[hd]>',t,re.S)]for t in re.findall('<tr.*?</tr>',text,re.S)]
 assert len(rows)>12 and rows[0][1]=='No.',(i,url,rows[:1])
 return rows[1:]
out=[]
for z,u in zip(json.load(open(here/'season.json')),urls,strict=True):
 i=z['round']
 race='https://www.formula1.com'+u;grid=race.replace('race-result','starting-grid')
 rr=table(i,race);gg=table(i,grid)
 assert len(set(r[1] for r in rr))==len(rr)
 a={r[1]for r in gg if r[0].isdigit() and 1<=int(r[0])<=10}
 b={r[1] for r in rr if r[4]==rr[0][4]}
 d=(len(rr),len(a),len(b),len(a&b))
 expected=tuple(z[k]for k in ('n','a','b','actual'))
 print(i,d,expected,d==expected,flush=True)
 if i==22:
  assert sorted(r[1] for r in rr if r[0]=='DQ' and not r[4])==['4','81']
 out.append(dict(round=i,race=race,grid=grid,listed=d[0],front=d[1],full=d[2],both=d[3],agree=d==expected))
with (here/'cross.csv').open() as f:
 assert list(csv.DictReader(f)) == [{k:str(v) for k,v in r.items()} for r in out]
print('Reproduced the 24 paired source checks, including the two blanks in round 22.')
