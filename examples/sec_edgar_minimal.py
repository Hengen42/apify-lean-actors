#!/usr/bin/env python3
"""Minimal zero-dependency SEC EDGAR 10-K & XBRL Revenue extractor (Python stdlib)."""

from __future__ import annotations

import json
import sys
import urllib.request
from typing import Any

USER_AGENT = "HengenSecEdgarExample/1.0 (contact@example.com)"

REVENUE_TAGS = (
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
)
NET_INCOME_TAGS = ("NetIncomeLoss", "ProfitLoss")


def fetch_json(url: str) -> dict[str, Any]:
    """Fetch a JSON document from SEC EDGAR with a compliant User-Agent header."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
            "Accept-Encoding": "identity",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def resolve_cik(ticker: str) -> tuple[str, str]:
    """Resolve a US equity ticker symbol to a 10-digit padded CIK and title."""
    target = ticker.strip().upper()
    tickers = fetch_json("https://www.sec.gov/files/company_tickers.json")
    for row in tickers.values():
        if str(row.get("ticker", "")).upper() == target:
            cik10 = str(row["cik_str"]).zfill(10)
            return cik10, str(row.get("title", ""))
    raise SystemExit(f"Ticker not found: {target}")


def pick_latest_annual_value(us_gaap: dict[str, Any], tags: tuple[str, ...]) -> dict[str, Any] | None:
    """Return the latest full-year 10-K USD fact across common XBRL tag aliases."""
    candidates: list[dict[str, Any]] = []
    for tag in tags:
        units = (us_gaap.get(tag) or {}).get("units") or {}
        for row in units.get("USD") or []:
            if row.get("form") == "10-K" and row.get("val") is not None:
                # Prefer full fiscal-year facts (fp=FY) when multiple periods exist inside a 10-K
                score = (1 if row.get("fp") == "FY" else 0, str(row.get("end") or ""), str(row.get("filed") or ""))
                candidates.append({"score": score, "tag": tag, "row": row})
    if not candidates:
        return None
    best = max(candidates, key=lambda c: c["score"])
    row = best["row"]
    return {
        "value": row["val"],
        "end": row.get("end"),
        "fy": row.get("fy"),
        "fp": row.get("fp"),
        "tag": best["tag"],
    }


def main() -> None:
    ticker = sys.argv[1] if len(sys.argv) > 1 else "AAPL"
    cik10, company_name = resolve_cik(ticker)
    cik_int = str(int(cik10))

    subs = fetch_json(f"https://data.sec.gov/submissions/CIK{cik10}.json")
    recent = (subs.get("filings") or {}).get("recent") or {}
    forms = recent.get("form") or []
    filings: list[dict[str, str]] = []
    for idx, form in enumerate(forms):
        if form != "10-K":
            continue
        acc = str(recent["accessionNumber"][idx])
        doc = str(recent["primaryDocument"][idx])
        filings.append(
            {
                "form": form,
                "filingDate": str(recent["filingDate"][idx]),
                "reportDate": str(recent["reportDate"][idx]),
                "accessionNumber": acc,
                "url": f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc.replace('-', '')}/{doc}",
            }
        )
        if len(filings) >= 3:
            break

    facts = fetch_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json")
    us_gaap = (facts.get("facts") or {}).get("us-gaap") or {}

    output = {
        "ticker": ticker.upper(),
        "cik": cik10,
        "companyName": company_name,
        "latest10KFilings": filings,
        "latestAnnualFinancials": {
            "revenueUsd": pick_latest_annual_value(us_gaap, REVENUE_TAGS),
            "netIncomeUsd": pick_latest_annual_value(us_gaap, NET_INCOME_TAGS),
        },
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
