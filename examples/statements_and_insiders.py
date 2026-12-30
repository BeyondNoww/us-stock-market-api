"""Last four annual income statements and recent insider trades for one US company.

    pip install younesa
    export YOUNESA_API_KEY=your_key      # free: https://younesa.com/account/keys/
    python3 examples/statements_and_insiders.py AAPL
"""
import sys

from younesa import Client


def billions(value):
    return "not reported" if value is None else f"{value / 1e9:,.1f}"


def main(ticker):
    api = Client()

    print(f"{ticker}: annual income statement, $ billion")
    for p in api.statements(ticker, statement="income", period="annual", limit=4)["data"]["periods"]:
        lines = {x["line"]: x["value"] for x in p["lines"]}
        print(f"  {p['period_end']}  revenue {billions(lines.get('revenue'))}  "
              f"net income {billions(lines.get('net_income'))}  {p['form']} filed {p['filed']}")
        print(f"    filing: {p['filing_url']}")

    print("Insider purchases (P) and sales (S), newest first")
    for t in api.insider_trades(ticker, codes="P,S", limit=5)["data"]["rows"]:
        names = ", ".join(i["name"] for i in t["insiders"])
        print(f"  {t['transaction_date']}  {t['transaction_code']}  {t['shares']:,.0f} shares  {names}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "AAPL")
