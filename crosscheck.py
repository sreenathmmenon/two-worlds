"""Verify browser proof generation against Python, including adversarial hidden totals."""

from itertools import product
from pathlib import Path
import json, subprocess
from proof import solve, witness, YES, NO, MAYBE

html = Path("studio.html").read_text()
js = html[html.index("const ops=") : html.index("function chart")]
cases = list(
    product(
        [0, 1, 10, 12.5, 99.9, 100],
        [0, 5, 17.2, 50, 100],
        [None, 1000],
        [None, 2000],
        ["gt", "lt", "eq", "ge", "le"],
    )
)
js += (
    "\nconst inputs="
    + json.dumps(cases)
    + "; console.log(JSON.stringify(inputs.map(([p,q,a,b,o])=>worlds(Math.round(p*10),Math.round(q*10),a,b,o))))"
)
result = json.loads(subprocess.check_output(["node"], input=js.encode()))
for (p, q, a, b, op), (t, f) in zip(cases, result, strict=True):
    d = dict(
        kind="count",
        before=p,
        after=q,
        early_n=a,
        late_n=b,
        op=dict(gt=">", lt="<", eq="=", ge=">=", le="<=")[op],
        value=None,
    )
    assert solve(d)["verdict"] == (MAYBE if t and f else YES if t else NO)
    if t:
        assert witness(d, t)
    if f:
        assert not witness(d, f)
print("Cross-checked", len(cases), "interactive verdicts and all returned worlds")
