from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, json

dest = Path(__file__).with_name("raw")
domains = {
    "Employment": ("SL.UEM.TOTL.ZS", "unemployed members of the labor force"),
    "Population": ("SP.URB.TOTL.IN.ZS", "urban residents"),
    "Connectivity": ("IT.NET.USER.ZS", "internet users"),
    "Energy": ("EG.FEC.RNEW.ZS", "units of final energy from renewable sources"),
    "Education": ("SE.PRM.PRIV.ZS", "primary school pupils in private schools"),
    "Business": ("SL.SRV.EMPL.ZS", "workers employed in services"),
    "Environment": ("AG.LND.FRST.ZS", "hectares of forest"),
    "Health": ("SH.IMM.IDPT", "children aged 12–23 months immunized against DPT"),
    "Banking": ("FX.OWN.TOTL.ZS", "people aged 15 and over with an account"),
    "Trade": ("TX.VAL.MANF.ZS.UN", "dollars of merchandise exports from manufactures"),
}


def url(code):
    return (
        "https://api.worldbank.org/v2/country/all/indicator/"
        + code
        + "?format=json&date=2014:2023&per_page=10000"
    )


def fetch(item):
    code, desc = item
    p = dest / (code + ".json")
    if not p.exists():
        subprocess.run(
            [
                "curl",
                "--max-time",
                "75",
                "-fsSL",
                "--retry",
                "2",
                url(code),
                "-o",
                str(p),
            ],
            check=True,
        )
    d = json.loads(p.read_bytes())
    print(
        code, len(d[1]), d[1][0]["indicator"]["value"], d[0]["lastupdated"], flush=True
    )


if __name__ == "__main__":
    dest.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, domains.values()))
