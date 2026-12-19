"""Retrospective diagnostic. These rules were developed after seeing the formats."""
import json
import re
import sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
from format_rules import rule

def extension(e,c,table=True,chronology=False):
    if table and re.search(r'\(\s*%\s*\)',e):
        cells=re.findall(r'^\|\s*([^|]+?)\s*\|\s*(\d+(?:\.\d+)?)\s*\|\s*$',e,re.M)
        if len(cells)==2:
            e=' '.join(value+'%' for _,value in cells)
    if chronology:
        years=re.search(r'% in ((?:19|20)\d{2}), (?:versus|compared with) [\d.]+% (?:back )?in ((?:19|20)\d{2})',e)
        if years and int(years[1])>int(years[2]):
            e=re.sub(r', (?:versus|compared with) ', ', from ', e)
    normalized=re.sub(r'\bmore\b(?! than| people)','more people',c,flags=re.I)
    fields=rule(e,normalized)
    n=re.search(r'in chronological order: ([\d,]+) and ([\d,]+)',e)
    if fields and n:
        fields=dict(fields,early_n=int(n[1].replace(',','')),late_n=int(n[2].replace(',','')))
    return fields


def predict(evidence,claim):
    return extension(evidence,claim,table=True,chronology=True)


if __name__ == "__main__":
    data = json.loads((root / "newsroom/precision/final-receipts.json").read_bytes())
    for name, expected in [("switch36", (7,36)), ("transfer84", (24,84))]:
        cases = data[name+"-specialist"]
        scores = tuple(sum(f(r['evidence'],r['claim']) == r['reference']
                           for r in cases) for f in [rule,predict])
        assert scores == expected
        print(name, "original, extended", scores)
