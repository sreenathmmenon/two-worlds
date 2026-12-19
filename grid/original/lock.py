import json,hashlib,datetime
from pathlib import Path as P
assert not P('seal.txt').exists() and not list(P('.').glob('*-first.jsonl'))
paths=list(P('source').glob('*.json'))+[P(x) for x in '../publishing/repo/grid/design.py ../publishing/repo/grid/season.json ../publishing/repo/grid/matched.json ../publishing/repo/grid/Protocol.md ../publishing/repo/grid/score_grid.py run.sh build.py gold.jsonl questions.jsonl run.py ../newsroom/engine.py ../newsroom/base-lock.json ../newsroom/specialist77/checkpoint.json ../newsroom/Two-Worlds-Translator.csv ../proof.py ../verify.py ../score.py ../data/examples.json ../newsroom/models/base/chat_template.jinja ../newsroom/models/base/tokenizer.json ../newsroom/models/base/config.json lock.py'.split()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=P('frozen.json');p.write_text(json.dumps({str(f):sha(f) for f in sorted(paths)},indent=1))
P('seal.txt').write_text(sha(p)+' '+datetime.datetime.now().astimezone().isoformat()+'\n')
print(len(paths),P('seal.txt').read_text())
