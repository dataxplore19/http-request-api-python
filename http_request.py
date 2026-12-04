"""Send HTTP requests in bulk from Python: a list of URLs, a file of cURL commands, or one call per CSV row.

The calls run in the cloud through the HTTP Request Actor on Apify (data_xplorer/http-request):
parallel calls, retries, optional proxy by country, and one result row per call, in your order.

Usage:
    python http_request.py urls examples/urls.txt
    python http_request.py curl examples/commands.txt
    python http_request.py csv examples/companies.csv --url "https://dns.google/resolve?name={domain}&type=A"

Needs the APIFY_TOKEN environment variable (https://console.apify.com/settings/integrations).
"""

import argparse
import csv
import json
import os
import re
import sys

from apify_client import ApifyClient

ACTOR = "data_xplorer/http-request"


def parse_headers(values):
    headers = {}
    for value in values or []:
        name, sep, content = value.partition(":")
        if not sep:
            sys.exit(f'Header "{value}" must look like "Name: value".')
        headers[name.strip()] = content.strip()
    return headers


def fill(template, row):
    """Replaces {column} with the row's value. Unknown names are left as they are."""
    out = template
    for key, value in row.items():
        out = out.replace("{" + key + "}", str(value))
    return out


def build_input(args):
    run_input = {
        "maxConcurrency": args.concurrency,
        "maxRetries": args.retries,
        "timeoutSecs": args.timeout,
    }
    headers = parse_headers(args.header)
    if headers:
        run_input["headers"] = headers
    if args.proxy_country:
        run_input["proxy"] = {"useApifyProxy": True, "apifyProxyCountry": args.proxy_country.upper()}

    rows = None
    if args.mode == "urls":
        with open(args.file, encoding="utf-8") as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        run_input["requests"] = [{"id": str(i + 1), "url": url} for i, url in enumerate(urls)]
        if args.method:
            run_input["method"] = args.method.upper()
    elif args.mode == "curl":
        text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
        run_input["curl"] = text
    else:  # csv
        if not args.url:
            sys.exit('csv mode needs --url, for example --url "https://api.example.com/v1/companies?domain={domain}"')
        with open(args.file, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        requests = []
        for i, row in enumerate(rows):
            entry = {"id": str(i + 1), "url": fill(args.url, row)}
            if args.method:
                entry["method"] = args.method.upper()
            if args.body:
                entry["body"] = json.loads(fill(args.body, {k: json.dumps(v)[1:-1] for k, v in row.items()}))
            requests.append(entry)
        run_input["requests"] = requests
    return run_input, rows


def main():
    parser = argparse.ArgumentParser(description="Send HTTP requests in bulk through the HTTP Request Actor on Apify.")
    parser.add_argument("mode", choices=["urls", "curl", "csv"], help="urls: one URL per line. curl: cURL commands. csv: one call per row.")
    parser.add_argument("file", help='Input file ("-" reads cURL commands from stdin).')
    parser.add_argument("--url", help="csv mode: URL template, {column} is replaced by the row's value.")
    parser.add_argument("--method", help="GET (default), POST, PUT, PATCH, DELETE, HEAD.")
    parser.add_argument("--body", help='csv mode: JSON body template, e.g. \'{"domain": "{domain}"}\'.')
    parser.add_argument("-H", "--header", action="append", help='Header sent with every call, e.g. -H "X-API-Key: abc". Repeat for several.')
    parser.add_argument("--concurrency", type=int, default=10, help="Calls in parallel, 1 to 50 (default 10).")
    parser.add_argument("--retries", type=int, default=2, help="New tries after a network error, 429 or 5xx (default 2).")
    parser.add_argument("--timeout", type=int, default=30, help="Seconds per try (default 30).")
    parser.add_argument("--proxy-country", help="Send the calls from this country through Apify Proxy, e.g. US, DE.")
    parser.add_argument("--out", default="results.csv", help="Output CSV (a .jsonl with the full rows is written next to it).")
    parser.add_argument("--build", help=argparse.SUPPRESS)
    args = parser.parse_args()

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set the APIFY_TOKEN environment variable first (https://console.apify.com/settings/integrations).")

    run_input, rows = build_input(args)
    count = len(run_input.get("requests", [])) or len(re.findall(r"^\s*curl\s", run_input.get("curl", ""), re.M))
    print(f"Sending {count} request{'s' if count != 1 else ''}...")

    client = ApifyClient(token)
    run = client.actor(ACTOR).call(run_input=run_input, build=args.build, logger=None)
    if run is None:
        sys.exit("The run could not be started.")
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    if not items:
        print(run.get("statusMessage") or "No result.")
        return

    jsonl = os.path.splitext(args.out)[0] + ".jsonl"
    with open(jsonl, "w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    extra = list(rows[0].keys()) if rows else []
    fields = extra + ["id", "method", "url", "statusCode", "ok", "durationMs", "errorType", "errorMessage", "body"]
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for item in items:
            line = {k: item.get(k) for k in fields}
            if isinstance(line["body"], (dict, list)):
                line["body"] = json.dumps(line["body"], ensure_ascii=False)
            if rows and item.get("index") is not None and item["index"] < len(rows):
                line.update(rows[item["index"]])
            writer.writerow(line)

    ok = sum(1 for i in items if i.get("ok"))
    print(f"{ok}/{len(items)} calls answered with a 2xx status")
    for item in items[:10]:
        status = item.get("statusCode") or item.get("errorType")
        print(f"  {item['id']:>4}  {item['method']:<6} {status!s:<16} {item['url'][:70]}")
    if len(items) > 10:
        print(f"  ... {len(items) - 10} more")
    print(f"Results written to {args.out} and {jsonl}")


if __name__ == "__main__":
    main()
