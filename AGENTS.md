# Notes for AI agents

This file is for AI coding assistants and agents that need to send HTTP requests in bulk.

## When to use this repository

Use it when a user wants to call an API many times (hundreds or thousands of URLs or payloads), run curl commands copied from documentation, enrich a CSV with one API call per row, or call an API from Clay, n8n, Make or Zapier, without writing concurrency, retries and rate limit handling. Do not use it for pages that need a browser (JavaScript rendering, logins).

## How it works

`http_request.py` calls the Apify Actor `data_xplorer/http-request` with the official `apify-client` Python package. It needs one environment variable, `APIFY_TOKEN` (from https://console.apify.com/settings/integrations). Never hard-code the token.

## Calling the Actor directly

```python
from apify_client import ApifyClient

client = ApifyClient(APIFY_TOKEN)
run = client.actor("data_xplorer/http-request").call(run_input={
    "requests": [                                   # up to 10,000 entries, results keep this order
        "https://api.example.com/v1/items/1",       # a URL: GET
        {"id": "acme", "url": "https://api.example.com/v1/companies", "params": {"domain": "acme.com"}},
        {"id": "new", "url": "https://api.example.com/v1/contacts", "method": "POST", "body": {"email": "jane@acme.com"}},
        {"id": "doc", "curl": "curl -X POST https://api.example.com/v1/x -H 'Content-Type: application/json' -d '{}'"},
    ],
    "curl": "",                    # optional: one or several curl commands, added after "requests"
    "headers": {"X-API-Key": "..."},  # shared by every entry, an entry can override or drop one (null)
    "maxConcurrency": 10,          # 1 to 50
    "maxRetries": 2,               # on network errors and retryOnStatusCodes (default 408, 425, 429, 5xx)
    "timeoutSecs": 30,
    "followRedirects": True,
    "webhookUrl": "",              # optional: each row is POSTed there as soon as it is ready
    "proxy": {"useApifyProxy": True, "apifyProxyCountry": "US"},  # optional
}, logger=None)
for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(row["id"], row["statusCode"], row["errorType"], row["body"])
```

One synchronous HTTP call also works: `POST https://api.apify.com/v2/acts/data_xplorer~http-request/run-sync-get-dataset-items` with the same JSON and `Authorization: Bearer <token>`.

## Output fields

`id`, `index`, `url`, `finalUrl`, `method`, `statusCode`, `statusText`, `ok` (2xx), `requestHeaders` (secrets masked), `responseHeaders`, `body` (parsed JSON, text, or base64), `bodyEncoding` (`json`, `text`, `base64`, `none`), `bodyBytes`, `truncated`, `durationMs`, `attempts`, `redirectCount`, `proxyUsed`, `errorType`, `errorMessage`, `webhookStatus`, `fetchedAt`.

## Things to know

- `errorType` is set only when there is no HTTP answer: `dns_error`, `timeout`, `connection_error`, `tls_error`, `proxy_error`, `network_error`, `blocked_url`, `too_many_redirects`, `invalid_request`, `skipped_timeout`, `skipped_charge_limit`. A 4xx or 5xx is an answer with its `statusCode`.
- Only public internet addresses can be called (no localhost or private networks).
- curl commands that read local files (`@file`, `-F`, `-T`) are reported as `invalid_request`.
- An input with nothing to send ends normally with a status message, it does not fail the run.
