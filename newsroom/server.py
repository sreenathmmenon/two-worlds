"""Serve only the review UI and a size-limited, same-origin local inference route."""

from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from decimal import Decimal as D
from time import monotonic
import json, re, sys, webbrowser

here = Path(__file__).resolve().parent
host = "127.0.0.1:8746"
url = "http://" + host
rate = re.compile(r"(?<![\d.−-])(\d{1,3}(?:\.\d{1,4})?)\s*(?:%|percent\b)", re.I)


def validate(body):
    if not isinstance(body, dict) or set(body) != {"evidence", "claim", "exact"}:
        raise ValueError("Expected evidence, claim and exactness.")
    ev, cl = body["evidence"], body["claim"]
    if (
        not isinstance(ev, str)
        or not isinstance(cl, str)
        or type(body["exact"]) != bool
    ):
        raise ValueError("Invalid field type.")
    if (
        not (1 <= len(ev.strip()) <= 1400 and 1 <= len(cl.strip()) <= 300)
        or "<|" in ev + cl
    ):
        raise ValueError("Use a short excerpt and one headline.")
    rs = rate.findall(ev)
    if len(rs) != 2 or any(D(n) > 100 for n in rs):
        raise ValueError(
            "Paste exactly two percentages between 0 and 100, earlier first. For example, 20% to 30%."
        )
    return ev.strip(), cl.strip()


def qualify(result, body):
    from direction import recheck
    from review_rules import conflict

    from count_review import candidate

    raw = result.get("rejected_specialist", result.get("translation", ""))
    proposal = candidate(raw, body["evidence"], body["claim"])
    if proposal:
        result["count_review"] = proposal
    result = recheck(result, body["claim"])
    d = result.get("facts")
    concerns = []
    if "first_attempt" in result:
        concerns.append(
            "Review required. The first translation failed validation. Adaption C retried once with its original training instructions."
        )
    if proposal:
        concerns.append(
            "Review the proposed count fields. " + " ".join(proposal["changes"])
        )
        if result.get("facts") is not None and result["facts"] != proposal["facts"]:
            concerns.append(
                "The second model differs from the type check. Reconcile both readings."
            )
            result["untrusted_calculation"] = result.pop("decision", None)
    if "rejected_specialist" in result:
        concerns.append(
            "The first translation failed validation. This calculation uses the independent Colab adapter. Check its fields."
        )
    if result.get("direction"):
        concerns.append(
            "Check the corrected comparison. " + result["direction"]["explanation"]
        )
    ev = body["evidence"]
    cl = body["claim"].lower()
    if not d or d.get("kind") == "overlap":
        concerns.append("A valid rate comparison could not be recovered.")
    else:
        if [D(str(d[k])) for k in ["before", "after"]] != [
            D(x) for x in rate.findall(ev)
        ]:
            concerns.append("The interpreted rates differ from the displayed order.")
            result["untrusted_calculation"] = result.pop("decision", None)
        values = re.findall(r"\d+(?:\.\d+)?", rate.sub("", ev.replace(",", "")))
        for k in ["early_n", "late_n"]:
            if d[k] is not None and str(d[k]) not in values:
                concerns.append("A population total is missing from the source.")
        if d["kind"] != "count":
            if abs(D(str(d["value"]))) not in [
                D(v) for v in re.findall(r"\d+(?:\.\d+)?", cl)
            ]:
                concerns.append("The claimed change could not be matched.")
            if (d["kind"] == "points") != bool(re.search(r"\b(?:points?|pp)\b", cl)):
                concerns.append("Check the change unit.")
        elif "%" in cl or "percentage" in cl or "share" in cl or "rate" in cl:
            concerns.append("A possible rate claim was read as a count.")
        if re.search(
            r"\b(cause[sd]?|because|due to|will|prove[sd]?|forecast|significant|odds|risk)\b",
            cl,
        ):
            concerns.append(
                "Causality, predictions and statistical significance are outside this tool."
            )
    years = re.findall(r"\b(?:19|20)\d{2}\b", ev)
    if len(years) == 2 and years[0] > years[1]:
        concerns.append("The later year appears first. Check the order of the rates.")
    mismatch = conflict(d, cl)
    if mismatch:
        concerns.append(mismatch)
        result["untrusted_calculation"] = result.pop("decision", None)
    if not body["exact"]:
        concerns.append(
            "Rates may be rounded. Ask for the original figures before relying on exact arithmetic."
        )
    if result.get("review"):
        concerns.append(
            result.get(
                "reason", "The two readings disagree or the audit is incomplete."
            )
        )
    result.update(
        review=bool(concerns),
        concerns=concerns,
        request=body,
        precision="Local MLX 4-bit Qwen3.5-4B, greedy, thinking off",
        scope="Conditional arithmetic only. Check dates, population, units and wording before use.",
    )
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, kind="application/json", code=200):
        if kind == "application/json":
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        for k, v in [
            ("Content-Type", kind + "; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
            ("X-Frame-Options", "DENY"),
            ("X-Content-Type-Options", "nosniff"),
            ("Referrer-Policy", "no-referrer"),
            (
                "Content-Security-Policy",
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'",
            ),
        ]:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != host:
            return self.send({}, code=403)
        if self.path == "/":
            return self.send((here / "index.html").read_bytes(), "text/html")
        if self.path == "/ready":
            return self.send({"ready": True})
        return self.send({}, code=404)

    def do_POST(self):
        if (
            self.path != "/audit"
            or self.headers.get("Host") != host
            or self.headers.get("Origin") != url
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send({}, code=403)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n < 12000:
                raise ValueError("Check input length.")
            data = json.loads(self.rfile.read(n))
            ev, claim = validate(data)
        except (ValueError, RecursionError) as e:
            return self.send({"error": str(e)}, code=400)
        try:
            start = monotonic()
            from reading import review_desk

            res = qualify(review_desk(reader, ev, claim), data)
            self.send(dict(res, seconds=round(monotonic() - start, 1)))
        except Exception as e:
            print("Inference error", type(e).__name__, flush=True)
            self.send(
                {"error": "Inference could not finish. No decision was issued."},
                code=500,
            )


if __name__ == "__main__":
    from engine import Reader

    server = HTTPServer(("127.0.0.1", 8746), Handler)
    reader = Reader(mode="desk")
    print("Ready", url, flush=True)
    if "--open" in sys.argv:
        webbrowser.open(url)
    server.serve_forever()
