# US stock market API (SEC EDGAR filings)

REST API for US company data: financial statements, SEC filings and their text, insider trades, 13F and fund holdings, end-of-day prices, valuations and US economic data. Figures from filings come with the filing they were read from, and you can ask for a number as first reported or as later restated.

By [Younesa](https://younesa.com). Free plan, no card. Python client on [PyPI](https://pypi.org/project/younesa/), and a [Postman collection](postman/) with a ready request for all 25 endpoints.

**Using Claude, ChatGPT or Cursor instead of code?** You don't need an API key: use the [Younesa MCP server](https://github.com/BeyondNoww/younesa-us-stock-data).

## Get started

1. [Create a free API key](https://younesa.com/account/keys/).
2. Send it as a Bearer token:

```bash
export YOUNESA_API_KEY="<your key>"

curl -H "Authorization: Bearer $YOUNESA_API_KEY" \
  "https://mcp.younesa.com/v1/companies/AAPL/statements?statement=income&period=annual"
```

Or in Python:

```bash
pip install younesa
```

```python
from younesa import Client

api = Client()  # reads YOUNESA_API_KEY
for p in api.statements("AAPL", statement="income", period="annual", limit=4)["data"]["periods"]:
    lines = {x["line"]: x["value"] for x in p["lines"]}
    print(p["period_end"], lines.get("revenue"), lines.get("net_income"), p["filing_url"])
```

A company can be a ticker in capitals, an SEC CIK, or a name that only one filer has.

A longer example is [`examples/statements_and_insiders.py`](examples/statements_and_insiders.py). Run for Apple on 30 Dec 2026 (filing links left out here):

```text
AAPL: annual income statement, $ billion
  2026-09-26  revenue 478.8  net income 132.2  10-K filed 2026-11-03
  2025-09-27  revenue 416.2  net income 112.0  10-K filed 2026-11-03
  2024-09-28  revenue 391.0  net income 93.7  10-K filed 2026-11-03
  2023-09-30  revenue 383.3  net income 97.0  10-K filed 2025-10-31
Insider purchases (P) and sales (S), newest first
  2026-12-22  S  2,480 shares  Newstead Jennifer
  2026-12-16  S  114 shares  Borders Ben
  2026-12-15  S  2,398 shares  Newstead Jennifer
  2026-12-08  S  2,398 shares  Newstead Jennifer
  2026-12-01  S  2,398 shares  Newstead Jennifer
```

**No key yet?** The [sandbox](https://younesa.com/tools/sandbox/) answers for 25 large companies without one.

## What you can get

| Data | Route |
| --- | --- |
| Income statement, balance sheet, cash flow | `GET /companies/{q}/statements` |
| A statement as the company printed it | `GET /companies/{q}/statements/printed` |
| One figure over time, with every restatement | `GET /companies/{q}/facts` |
| Revenue by segment, product and country | `GET /companies/{q}/segments` |
| Margins, returns, leverage and growth | `GET /companies/{q}/ratios` |
| 10-K, 10-Q, 8-K and other filings | `GET /companies/{q}/filings` |
| Text of a filing's sections, such as risk factors | `GET /companies/{q}/filing-text` |
| Insider trades (Forms 3, 4 and 5) | `GET /companies/{q}/insider-trades` |
| Holders above 5% (13D and 13G) | `GET /companies/{q}/large-shareholders` |
| Fund managers' holdings (13F) | `GET /companies/{q}/institutional-holdings` |
| ETF and fund holdings (N-PORT) | `GET /funds/{q}/holdings` |
| End-of-day prices | `GET /companies/{q}/prices` |
| Market cap and valuation multiples | `GET /companies/{q}/valuation` |
| Companies that match your conditions | `GET /screener` |
| US economic data, with revisions | `GET /economy/observations` |

**Still loading:** filing text, printed statements, segments, insider trades, 13D/13G and 13F holdings. New filings are added as they arrive, but older ones are only partly loaded, so many companies have gaps. When we don't hold something yet, the answer has `reason_code` set to `not_loaded` and costs no credit. See [what is loaded today](https://younesa.com/data/coverage/).

Every route is in the [API reference](https://younesa.com/docs/integrations/rest-api/) and the [OpenAPI spec](https://mcp.younesa.com/v1/openapi.json).

## Postman

1. In Postman, choose **Import** and paste this address:

   ```text
   https://raw.githubusercontent.com/BeyondNoww/us-stock-market-api/main/postman/younesa-us-stock-market-api.postman_collection.json
   ```

2. Open the collection's **Variables** tab and paste your key into `apiKey`.
3. Send **Income statement, balance sheet or cash flow** in the **Financials** folder.

The collection is built from the live spec with `python3 scripts/build_postman.py`.

## Good to know

- Prices are end-of-day, not live.
- How much history you get, and whether you can show the data to other people, depends on your [plan](https://younesa.com/pricing/).
- Some data asks you to show a credit. Answers list it in `sources`: see [data sources](https://younesa.com/docs/data-sources/).
- Younesa returns reported figures and mechanically computed measures. It gives no buy or sell calls and is not investment advice.
- Younesa is independent and not affiliated with the SEC.
- For Indian companies (NSE and BSE), use the [DalalOS API](https://github.com/BeyondNoww/indian-stock-market-api).

## Help

Start with the [quickstart](https://younesa.com/docs/quickstart/), [responses and errors](https://younesa.com/docs/responses/) or [rate limits](https://younesa.com/docs/rate-limits/). For anything wrong or missing, open an issue here.

The code in this repository is MIT licensed. The data is covered by the [Younesa terms](https://younesa.com/terms/).
