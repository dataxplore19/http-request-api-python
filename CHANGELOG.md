# Changelog

Changes of the [HTTP Request](https://apify.com/data_xplorer/http-request?fpr=6vi1cs) Actor and of this repository.

## Actor v0.2 (2026-12-05)

- Paste cURL commands: one or many, from API documentation or the browser's "Copy as cURL" (bash or cmd), run as they are.
- An entry of the request list can be a curl command, or `{"id": "...", "curl": "curl ..."}`.
- An input with nothing to send, or an invalid webhook address, ends with a clear message instead of a failed run.
- This repository: Python script (`urls`, `curl`, `csv` modes), Clay guide, n8n template.
