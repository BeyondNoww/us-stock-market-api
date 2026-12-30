"""Build the Postman collection from the public Younesa OpenAPI spec.

    python3 scripts/build_postman.py [openapi.json] [inputs.json]

With no arguments it downloads the live spec. Sample inputs come from scripts/inputs.json.
"""
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC_URL = "https://mcp.younesa.com/v1/openapi.json"
DOCS = "https://younesa.com/docs/integrations/rest-api/"
TOKEN = re.compile(r"\{today(?:([+-])(\d+)d)?\}")
offsets = set()


def tokens(value):
    """{today-7d} becomes the Postman variable {{today_minus_7}}, set before each request."""
    if isinstance(value, str):
        def sub(m):
            sign, days = m.group(1), int(m.group(2) or 0)
            offset = -days if sign == "-" else days
            offsets.add(offset)
            return "{{%s}}" % var(offset)
        return TOKEN.sub(sub, value)
    if isinstance(value, list):
        return [tokens(v) for v in value]
    if isinstance(value, dict):
        return {k: tokens(v) for k, v in value.items()}
    return value


def var(offset):
    return "today" if offset == 0 else f"today_{'minus' if offset < 0 else 'plus'}_{abs(offset)}"


def first_sentences(text, limit=320):
    text = re.sub(r"\s+", " ", text or "").strip()
    text = re.sub(r"\s*\([^()]*(?:issue #\d+|src/)[^()]*\)", "", text)
    text = re.sub(r"\s*,?\s*(?:see )?issue #\d+", "", text)
    out = ""
    for part in re.split(r"(?<=[.!?]) (?=[A-Z`])", text):
        if out and len(out) + len(part) > limit:
            break
        out = f"{out} {part}".strip()
    return out if len(out) <= limit * 2 else out[:limit].rsplit(" ", 1)[0] + "..."


def build(spec, inputs):
    folders = {t["name"]: {"name": t["name"], "description": t.get("description", ""), "item": []}
               for t in spec.get("tags", [])}
    for path, methods in spec["paths"].items():
        for method, op in methods.items():
            if method not in ("get", "post") or op.get("deprecated"):
                continue
            given = inputs["routes"].get(path, {})
            path_values = tokens({**inputs["pathDefaults"], **given.get("path", {})})
            query_values = tokens(given.get("query", {})) if method == "get" else {}
            params = op.get("parameters", [])
            query = []
            for p in params:
                if p["in"] != "query":
                    continue
                on = p["name"] in query_values
                query.append({
                    "key": p["name"],
                    "value": str(query_values.get(p["name"], "")),
                    "description": first_sentences(p.get("description"), 160),
                    **({} if on else {"disabled": True}),
                })
            segments = [re.sub(r"^\{(\w+)\}$", r":\1", s) for s in path.strip("/").split("/")]
            variables = [{"key": p["name"], "value": str(path_values.get(p["name"], "")),
                          "description": first_sentences(p.get("description"), 160)}
                         for p in params if p["in"] == "path"]
            live = [q for q in query if not q.get("disabled")]
            raw = "{{baseUrl}}/" + "/".join(segments)
            if live:
                raw += "?" + "&".join(f"{q['key']}={q['value']}" for q in live)
            url = {"raw": raw, "host": ["{{baseUrl}}"], "path": segments, "query": query}
            if variables:
                url["variable"] = variables
            request = {
                "method": method.upper(),
                "header": [{"key": "Accept", "value": "application/json"}],
                "url": url,
                "description": f"{first_sentences(op.get('description'))}\n\nReference: {DOCS}",
            }
            if op.get("security") == []:
                request["auth"] = {"type": "noauth"}
            if method == "post":
                request["header"].append({"key": "Content-Type", "value": "application/json"})
                request["body"] = {"mode": "raw", "raw": json.dumps(tokens(given.get("body", {})), indent=2),
                                   "options": {"raw": {"language": "json"}}}
            tag = (op.get("tags") or ["Other"])[0]
            folders.setdefault(tag, {"name": tag, "item": []})["item"].append(
                {"name": op.get("summary") or path, "request": request, "response": []})

    script = ["// Dates in the sample requests are worked out from today, in UTC.",
              "const day = (n) => new Date(Date.now() + n * 864e5).toISOString().slice(0, 10);"]
    script += [f'pm.collectionVariables.set("{var(o)}", day({o}));' for o in sorted(offsets)]
    return {
        "info": {
            "name": "Younesa: US stock market API (SEC EDGAR filings)",
            "description": (
                "Financial statements, filings and their text, insider trades, 13F and fund holdings, end-of-day "
                "prices, valuations and US economic data.\n\n"
                "1. Create a free API key at https://younesa.com/account/keys/ (no card).\n"
                "2. Open this collection's Variables tab and paste it into `apiKey`.\n"
                "3. Send \"Income statement, balance sheet or cash flow\" under Financials.\n\n"
                "Each request that returns data uses 1 credit from your plan: https://younesa.com/pricing/.\n\n"
                "Prices are end-of-day, not live. Figures are as filed or mechanically computed. "
                "Not investment advice."),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{apiKey}}", "type": "string"}]},
        "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": script}}],
        "variable": [{"key": "baseUrl", "value": spec["servers"][0]["url"]}, {"key": "apiKey", "value": ""}],
        "item": [f for f in folders.values() if f["item"]],
    }


def main():
    if len(sys.argv) > 1:
        spec = json.loads(pathlib.Path(sys.argv[1]).read_text())
    else:
        with urllib.request.urlopen(SPEC_URL, timeout=30) as r:
            spec = json.load(r)
    inputs = json.loads(pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "scripts/inputs.json").read_text())
    out = ROOT / "postman/younesa-us-stock-market-api.postman_collection.json"
    collection = build(spec, inputs)
    out.write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n")
    print(f"{sum(len(f['item']) for f in collection['item'])} requests in {len(collection['item'])} folders -> {out.name}")


if __name__ == "__main__":
    main()
