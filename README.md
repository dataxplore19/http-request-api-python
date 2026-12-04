# Bulk HTTP Requests and cURL Runner for Python, Clay and n8n

Send thousands of HTTP requests (GET, POST, PUT, PATCH, DELETE) from Python, Clay or n8n without managing threads, retries or rate limits. Give a list of URLs, a CSV with one call per row, or **paste cURL commands** straight from an API's documentation. You get one result row per call, in your order: status, headers, decoded JSON body, duration, and a named error when a call fails.

The calls run in the cloud through the [HTTP Request](https://apify.com/data_xplorer/http-request?fpr=6vi1cs) Actor on Apify: up to 50 calls in parallel, automatic retries on 429, 5xx and network errors (with `Retry-After`), optional proxy by country, and webhook delivery.

> Click **Watch > Custom > Releases** at the top of this page to be notified when the Actor gets new features. See the [changelog](CHANGELOG.md).

## Video

[![HTTP Request Actor](https://img.youtube.com/vi/fQS74jc_1Gs/maxresdefault.jpg)](https://www.youtube.com/watch?v=fQS74jc_1Gs)

## What you can do

| Task | Command | Output |
| --- | --- | --- |
| Call a list of URLs | `python http_request.py urls examples/urls.txt` | `results.csv` |
| Run cURL commands copied from API docs | `python http_request.py curl examples/commands.txt` | `results.csv` |
| One API call per CSV row (enrichment) | `python http_request.py csv examples/companies.csv --url "https://dns.google/resolve?name={domain}&type=A"` | `results.csv` |
| Call any API from a Clay table | [Clay guide](clay.md) | new Clay columns |
| Replace a slow loop of HTTP nodes in n8n | [n8n template](n8n/bulk-http-requests.json) | one item per call |

## Quick start

You need Python 3.9+ and an [Apify](https://apify.com?fpr=6vi1cs) account (the free plan includes monthly credits).

```bash
git clone https://github.com/dataxplore19/http-request-api-python.git
cd http-request-api-python
pip install -r requirements.txt
export APIFY_TOKEN="your_apify_token"
python http_request.py urls examples/urls.txt
```

```
Sending 3 requests...
2/3 calls answered with a 2xx status
     1  GET    200              https://jsonplaceholder.typicode.com/todos/1
     2  GET    200              https://jsonplaceholder.typicode.com/users/1
     3  GET    404              https://httpbin.org/status/404
Results written to results.csv and results.jsonl
```

`results.csv` has one row per call (`id, method, url, statusCode, ok, durationMs, errorType, errorMessage, body`) and `results.jsonl` keeps the full rows, response headers included.

## Run cURL commands in bulk

Copy curl examples from any API documentation, or use **Copy as cURL** in your browser's developer tools (Network tab), and put them in a text file, one after the other:

```bash
curl https://jsonplaceholder.typicode.com/posts/1

curl -X POST https://jsonplaceholder.typicode.com/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "Hello from curl", "userId": 1}'
```

```bash
python http_request.py curl examples/commands.txt
pbpaste | python http_request.py curl -      # macOS: run what is in the clipboard
```

The address, method, headers and body are read from each command. Bash and Windows (cmd) copies both work. Commands that read local files (`-d @file`, `-F`, `-T`) are not supported: paste the content instead.

## One API call per CSV row

Turn a CSV into API calls with a URL template. `{column}` is replaced by the row's value, and the input columns are kept in the output next to the answer:

```bash
python http_request.py csv examples/companies.csv \
  --url "https://api.example.com/v1/companies?domain={domain}" \
  -H "X-API-Key: your_api_key"
```

For a POST with a JSON body:

```bash
python http_request.py csv contacts.csv --method POST \
  --url "https://api.example.com/v1/contacts" \
  --body '{"email": "{email}", "source": "import"}' \
  -H "Authorization: Bearer your_api_key"
```

## Options

- `-H "Name: value"`: header sent with every call (API key, Accept...). Repeat for several.
- `--method`: `GET` (default), `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`.
- `--concurrency`: calls in parallel, 1 to 50 (default 10). Lower it for APIs with a strict rate limit.
- `--retries`: new tries after a network error, 429 or 5xx (default 2).
- `--timeout`: seconds per try (default 30).
- `--proxy-country`: send the calls from a country through Apify Proxy (`US`, `DE`, `GB`...).
- `--out`: output CSV name.

## Use it from Clay

Clay can run the Actor for each row of a table, which lets you call any API, even one Clay has no integration for. Step by step: [clay.md](clay.md).

## Use it from n8n, Make or Zapier

Import [n8n/bulk-http-requests.json](n8n/bulk-http-requests.json) in n8n: it sends your whole list in one call and returns one item per request, in order. Faster than a loop of HTTP Request nodes, with retries included. Make and Zapier can call the same endpoint:

```
POST https://api.apify.com/v2/acts/data_xplorer~http-request/run-sync-get-dataset-items
Authorization: Bearer your_apify_token
{"requests": [{"id": "a", "url": "https://..."}, {"id": "b", "curl": "curl -X POST https://..."}]}
```

## Use it from an AI agent

See [AGENTS.md](AGENTS.md). The Actor is also a tool for Claude, Cursor or VS Code through the Apify MCP server: `https://mcp.apify.com?tools=data_xplorer/http-request`.

## FAQ

### Why not just use requests or aiohttp?

For a few calls, do. For thousands of calls, you would write the parallelism, the retries with backoff, the `Retry-After` handling, the rate limits and the error reporting yourself. Here it is one function call, it runs in the cloud (your laptop can sleep), and it works the same from Clay or n8n.

### What does a failed call look like?

`statusCode` is empty and `errorType` names the reason: `dns_error`, `timeout`, `connection_error`, `tls_error`, `proxy_error`, `too_many_redirects` or `invalid_request` (bad URL, or a curl command that could not be read). A 404 or a 500 is not an error: it is an answer, with its status.

### Are my API keys safe in the results?

Keys, tokens and cookies are masked in the stored results (`[REDACTED]`). The API you call receives them intact.

### Can it call localhost or a private network?

No. Only addresses on the public internet can be called.

## Disclosure

I am the author of the HTTP Request Actor used by this script. Links to apify.com in this repository are referral links: if you create an Apify account through them, I may earn a commission at no cost to you.

## License

MIT
