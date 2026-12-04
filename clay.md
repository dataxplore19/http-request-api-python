# Call any API from Clay

Clay has many built-in providers, but sometimes the data you need sits behind an API Clay does not know. The [HTTP Request](https://apify.com/data_xplorer/http-request?fpr=6vi1cs) Actor lets a Clay column call that API for each row, with retries on rate limits (429) and server errors, and an optional proxy by country.

## 1. Get your Apify API token

Create a free [Apify](https://apify.com?fpr=6vi1cs) account, then copy your token from [Settings > API & Integrations](https://console.apify.com/settings/integrations).

## 2. Add the enrichment in Clay

1. In your table, click **Add enrichment**, search for **Apify** and choose **Run Apify Actor**.
2. Connect your Apify account with the token.
3. Choose the Actor `data_xplorer/http-request`.

## 3. Write the input

In **Input Data**, describe the call as JSON. Type `/` where a value should come from a column, and pick the column. Example with a company API that takes a domain:

```json
{
  "url": "https://api.example.com/v1/companies",
  "params": { "domain": "/Domain" },
  "headers": { "X-API-Key": "YOUR_API_KEY" }
}
```

`/Domain` stands for the Domain column inserted with `/`.

You can also paste the curl command from the API's documentation and insert the column inside it:

```json
{
  "curl": "curl 'https://api.example.com/v1/companies?domain=/Domain' -H 'X-API-Key: YOUR_API_KEY'"
}
```

A POST with a JSON body:

```json
{
  "url": "https://api.example.com/v1/contacts",
  "method": "POST",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" },
  "body": { "email": "/Email", "company": "/Company Name" }
}
```

## 4. Test on a few rows, then map the answer

Run the column on 2 or 3 rows. Each run returns one row: the API's answer is in `body`, the HTTP status in `statusCode`, and `errorType` explains a call that got no answer. Map the fields of `body` to new columns.

## Tips

- Start from the JSON of the Actor's Input tab on Apify (switch the input to JSON view), make it work in Clay, then replace values with columns.
- "invalid-input" or a JSON parsing error in Clay usually means a quote problem around an inserted value.
- Only run the column when the input column is filled (Clay's run condition), so empty rows do not start a run.
- A call that gets no HTTP answer (unknown domain, timeout) is not billed as a response.

## Many rows at once

For thousands of rows, it is faster to export the table and run one batch with the Python script of this repository (`python http_request.py csv ...`), or to send a list in one call from n8n or Make. See the [README](README.md).
