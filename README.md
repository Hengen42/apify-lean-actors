# Lean HTTP-First Apify Actors (256 MB RAM • Pay-Per-Event • MCP-Ready)

Production-grade web data extraction Actors on the [Apify Store](https://apify.com/hengen), engineered in **Python (`httpx` / official REST & RPC APIs / TLS impersonation)** with strict JSON schemas, zero headless browser overhead (`256 MB` RAM), automated unit tests, and native **Model Context Protocol (MCP)** compatibility for Claude, OpenAI Agents, and n8n.

---

## Live Public Actor Catalog (12 Store Actors)

| Actor | Target Source | Architecture | Key Extracted Data | Store URL |
| :--- | :--- | :--- | :--- | :--- |
| **SEC EDGAR Filings & XBRL Scraper** | Official `sec.gov` Submissions, EFTS & XBRL | Zero-Browser JSON API | 10-K/10-Q/8-K/S-1/Form 4 filings, full-text EFTS search & audited revenue/net income/assets/cash/EPS | [View Actor](https://apify.com/hengen/sec-edgar-filings-scraper) |
| **Apple Podcasts & RSS Episodes Scraper** | Official iTunes API + Marketing Tools + RSS XML | Async JSON + 4 MB Streaming XML | Podcast search, country Top Charts, audio MP3/M4A URLs, durations, release dates & show notes (zero-PII) | [View Actor](https://apify.com/hengen/apple-podcasts-scraper) |
| **Google Play Store & Reviews Scraper** | Google Play SSR + `batchexecute` `oCPfdb` RPC | Zero-Browser SSR + RPC | Apps, real installs (`realInstalls`), 5-star histograms, IAP tiers & paginated zero-PII reviews | [View Actor](https://apify.com/hengen/google-play-store-scraper) |
| **Apple App Store & Reviews Scraper** | Official iTunes API + App Store SSR | Async JSON + SSR | Apps, Top Charts, 5-star histograms, IAP tiers, privacy labels, zero-PII reviews | [View Actor](https://apify.com/hengen/apple-app-store-scraper) |
| **Y Combinator (YC) Companies Scraper** | YC-OSS + Official API v0.1 + SSR | Zero-Browser JSON + SSR | 6,400+ YC companies by batch/industry/tag, team size, hiring flag, socials, jobs & public founders | [View Actor](https://apify.com/hengen/yc-companies-scraper) |
| **Shopify App Store Scraper** | `apps.shopify.com` | Turbo Frame SSR HTTP | Apps, pricing plans, Built for Shopify, ratings, merchant reviews & replies | [View Actor](https://apify.com/hengen/shopify-app-store-scraper) |
| **Greenhouse, Lever & Ashby ATS Jobs** | Official Public ATS JSON APIs | Multi-ATS Async JSON | Jobs, salaries/equity bands, remote flags, departments, `top_ai_and_tech` 22-company preset | [View Actor](https://apify.com/hengen/ats-jobs-scraper) |
| **Firefox Add-ons (AMO) Scraper** | `addons.mozilla.org` Official API v5 | REST JSON API | Daily active users, weekly downloads, ratings, Manifest permissions, licenses, Firefox compat | [View Actor](https://apify.com/hengen/firefox-addons-scraper) |
| **Chrome Web Store Scraper** | Google `batchexecute` RPC | Zero-Browser RPC | Users, ratings, Manifest V2/V3 audit, host permissions, developer metadata | [View Actor](https://apify.com/hengen/chrome-web-store-scraper) |
| **WordPress.org Plugins Scraper** | Official WP.org `plugins/info/1.2` | REST JSON API | Active installs, stars, WP/PHP version matrix, support resolution rates, changelogs | [View Actor](https://apify.com/hengen/wordpress-plugins-scraper) |
| **MakerWorld 3D Models Scraper** | Bambu MakerWorld Public API | Async JSON API | Downloads, prints, likes, creators, categories, licenses & print profiles | [View Actor](https://apify.com/hengen/makerworld-3d-scraper) |
| **Sikayetvar Brand Intelligence** | Sikayetvar Public Brand Pages | Chrome TLS `impit` + SSR | Zero-PII brand reputation scores, 1y/all-time resolution rates, public reviews | [View Actor](https://apify.com/hengen/sikayetvar-intelligence) |

---

## Why HTTP-First Beats Legacy Headless Wrappers

- **Up to 40× Lower Compute Cost:** Running lean Python + async `httpx` at `256 MB` RAM eliminates Chromium cold starts (~`$0.00007–$0.00029` cloud compute per verified smoke execution).
- **Proxy-Optional Reliability:** Official JSON APIs and direct SSR endpoints run proxy-free in default cloud configurations.
- **Deterministic Schemas for AI Agents:** Bounded defaults (`maxItems`) and normalized flat JSON prevent LLM context overflow when invoked over MCP.

---

## Quickstart 1 — Python (`apify-client`)

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

# Example: Query Greenhouse, Lever & Ashby ATS Jobs with 1 call
run = client.actor("hengen/ats-jobs-scraper").call(
    run_input={
        "preset": "top_ai_and_tech",
        "titleKeywords": ["python", "ml", "scraper"],
        "remoteOnly": True,
        "maxJobsPerBoard": 10,
    }
)

for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item["company"], "|", item["title"], "|", item["url"])
```

---

## Quickstart 2 — cURL (Apify API v2 Sync Run)

```bash
curl -X POST "https://api.apify.com/v2/acts/hengen~firefox-addons-scraper/run-sync-get-dataset-items?token=<YOUR_APIFY_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "searchQueries": ["privacy"],
    "minUsers": 10000,
    "sort": "users",
    "maxItems": 15
  }'
```

---

## Quickstart 3 — Claude Desktop / MCP Server Config

Point Apify's official MCP server (`@apify/actors-mcp-server`) at any subset of these lightweight tools:

```json
{
  "mcpServers": {
    "apify-lean-data": {
      "command": "npx",
      "args": [
        "-y",
        "@apify/actors-mcp-server",
        "--actors",
        "hengen/sec-edgar-filings-scraper,hengen/apple-podcasts-scraper,hengen/google-play-store-scraper,hengen/apple-app-store-scraper,hengen/yc-companies-scraper,hengen/shopify-app-store-scraper,hengen/ats-jobs-scraper,hengen/firefox-addons-scraper,hengen/chrome-web-store-scraper,hengen/wordpress-plugins-scraper"
      ],
      "env": {
        "APIFY_TOKEN": "<YOUR_APIFY_TOKEN>"
      }
    }
  }
}
```

---

## Quickstart 4 — n8n Integration (`HTTP Request` Node)

1. Add an **HTTP Request** node (`Method: POST`).
2. Set URL to `https://api.apify.com/v2/acts/hengen~shopify-app-store-scraper/run-sync-get-dataset-items`.
3. Add Header `Authorization: Bearer <YOUR_APIFY_TOKEN>` and JSON Body:
   ```json
   { "searchQueries": ["email marketing"], "maxApps": 25, "includeDetails": true }
   ```
4. Pipe returned JSON items straight into Google Sheets, Notion, Postgres, or an AI Agent node.

---

## Custom Scrapers, Private Actors & Automation

All Actors pull strictly from public endpoints or official catalog APIs (zero private PII). For custom zero-browser Apify Actors, Python/FastAPI webhooks, or n8n data pipelines, see **[hengen.com.tr/custom-apify-actors](https://hengen.com.tr/custom-apify-actors/)** and live engineering demos at **[hengen.com.tr](https://hengen.com.tr/)**, browse all 12 Store Actors at **[apify.com/hengen](https://apify.com/hengen)**, or send a fixed-scope brief via **[fiverr.com/hengen](https://www.fiverr.com/hengen)**.
