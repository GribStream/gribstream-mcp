# Using GribStream MCP

Connect your MCP client to:

```text
https://gribstream.com/mcp
```

The server uses remote MCP over Streamable HTTP.

The main GribStream weather API homepage is:

```text
https://gribstream.com/
```

## Authentication

The hosted MCP endpoint allows read-only discovery, selector lookup, request building, and validation before OAuth. Live `/timeseries` and `/runs` query tools require OAuth. Tool descriptions start with either `NO AUTH / PUBLIC / READ-ONLY` or `AUTH REQUIRED / DATA QUERY`.

Most clients should discover the OAuth flow automatically from the `WWW-Authenticate` challenge and the public metadata endpoints. If your client asks for manual OAuth 2.0 configuration, use:

```text
Authorization URL: https://gribstream.com/authorize
Token URL: https://gribstream.com/token
Client ID: gribstream-mcp-public
Client Secret: leave empty; do not enter a value
Scopes: leave empty
Resource or audience, if requested: https://gribstream.com/mcp
```

Sign in and approve the token shown on the consent page. When only one token is active the picker may be skipped. The client receives MCP OAuth tokens. Keep your GribStream API key out of chat.

If a setup form requires a non-empty client secret, it is asking for a confidential-client OAuth flow. GribStream MCP uses a public OAuth client with PKCE and `token_endpoint_auth_method` set to `none`.

If you run a generated API request outside MCP, set a GribStream API token:

```bash
export GRIBSTREAM_API_TOKEN='YOUR_TOKEN_HERE'
```

Create tokens from:

```text
https://gribstream.com/app/dashboard
```

The generated shell commands use `GRIBSTREAM_API_TOKEN`. The [Python client](https://github.com/GribStream/python-client) reads `GRIBSTREAM_API_KEY`.

## Find models near a point

Try these arguments with `gribstream_list_datasets`. The region covers central Houston.

```json
{
  "provider": "NOAA",
  "region": {"minLat": 29.7, "maxLat": 29.8, "minLon": -95.4, "maxLon": -95.3},
  "shared_parameter": "temperature_2m",
  "sort_by": "resolution",
  "limit": 5
}
```

This ranks candidate grids by approximate resolution. It can return both NBM forecasts and RTMA analyses. For a future target set `forecast_time` with an explicit UTC offset. Check the dataset type, geography and time coverage before choosing. Catalog matches alone cannot confirm that a run is available.

In a strict client such as n8n, read `structuredContent.datasets`. The parameter and shared-parameter lists use `structuredContent.parameters` and `structuredContent.shared_parameters`. Each corresponding text result is a JSON array. For a shared variable, check `discovery.parameter.match` for approximations and copy `discovery.parameter.request`, including any expressions. Preserve exact selector strings, including empty `info` values.

## Common Workflow

A typical AI workflow is:

1. Choose a dataset with `gribstream_list_datasets` or `gribstream_get_dataset`.
2. Find exact variables with `gribstream_list_parameters`, `gribstream_get_parameter`, or `gribstream_resolve_shared_parameter`.
3. Use aliases for variables that feed expressions.
4. Build a `/timeseries` or `/runs` request.
5. Validate the request.
6. Run the query through authenticated MCP, or run the generated `curl` command with your API token.

## Result Delivery

Choose file options beside `dataset` and `request` on either authenticated query tool. Keep them out of the weather request body. The response format depends on the options you select. Refresh the tool list if a connected client still shows an older schema.

| Selection | Result | Original byte limit |
| --- | --- | ---: |
| Omit `compression` or use `"identity"` | CSV by default, CSV and NDJSON as text resources, JSON in `structuredContent` | 10,000,000 |
| `"compression": "gzip"` | One base64 text file containing compressed CSV, JSON or NDJSON | 100,000,000 |
| `"delivery": "url"` | A short-lived signed HTTPS link for CSV, JSON, NDJSON or Parquet | Separate artifact limit |

For inline delivery, `max_bytes` limits the original bytes and defaults to the maximum shown. A compressed attachment also has a 10,000,000-byte limit **after** base64 encoding. Its metadata reports `bytes` for the attachment and `uncompressed_bytes` for the original. Oversized responses fail without switching formats. Generated curl commands use `--compressed` for HTTP transfer independently of these options.

Use one grid within the account limit for a map. If the client can read files locally, follow the [gzip example](../examples/request-workflows.md#dense-grid-visualization). Keep encoded data out of chat. Check for the original file before requesting data again. Some hosts replay the call during file approval, which can consume credits twice. If a request exceeds a limit, split by time first, variables second and space last.

For an explicit download, omit `compression` and `max_bytes`. Parquet always requires URL delivery. Use the saved attachment if available or fetch the exact signed link once with an HTTPS client. Keep it private and omit the API token. The link expires at `signed_url_expires_at`. A chat sandbox may have no access to external links.

## Saving Query Results

When saving a live query result, use `structuredContent.suggested_filename` instead of a generic name such as `timeseries.csv` or `runs.csv`. Suggested filenames include the dataset, endpoint, request hints, and a short result hash, so repeated queries or comparisons across models do not overwrite earlier files.

For comparison or plotting workflows:

1. Save each inline resource or download each signed resource link with its own `suggested_filename`.
2. Sort `/timeseries` rows by `forecasted_time`.
3. Sort `/runs` rows by `forecasted_at` and `forecasted_time`.
4. Compare only aligned timestamps or model-run timestamps.

## Endpoint Choice

| Tool endpoint | Range | Meaning of `timesList` |
| --- | --- | --- |
| `/timeseries` | `fromTime` inclusive, `untilTime` exclusive | Specific valid times |
| `/runs` | `forecastedFrom` and `forecastedUntil` both inclusive | Specific model initializations |

Use a list or a range. All timestamps need explicit offsets. Setting both run bounds to the same instant selects a single run. For historical simulations use `asOf` on `/timeseries` to restrict model initialization. Publication and indexing can occur later.

On `/runs`, keep the run selection and optionally add `validTime` for targets, `leadTimes` for exact offsets, or both for their intersection. A target alone searches the dataset horizon unless you set lead bounds. Omit lead bounds when using exact offsets. Empty lists and empty target objects add no restriction. Omitting both filters keeps the usual defaults. See [four runs for one target](../examples/request-workflows.md#compare-forecast-runs).

For grid alignment, add `"includeMetadata": ["native_coordinate"]` to the request on supported datasets. Compare `native_lat` and `native_lon` with your requested coordinates. The optional `index_updated_at` field describes an index update and cannot prove when the data first became available.

If validation returns `valid: false`, inspect `errors` before querying. For a valid request with no matching rows, verify the dataset's archive and time axis before expanding the time window. An empty result is different from a weather value of zero.

## Example Prompts

```text
Use GribStream MCP to build a GFS 2m temperature timeseries request for Houston for tomorrow at 12:00 UTC. Validate the request and return a runnable curl command.
```

```text
Use GribStream MCP to find exact ECMWF IFS 10m wind selectors for Montevideo and build an expression for wind speed.
```

```text
Use GribStream MCP to compare recent GFS forecast runs for 2m temperature at Chicago for one valid time.
```

```text
Using GribStream, plot the latest available ICON-D2 2 metre temperature forecast over Germany at 0.025 degree resolution as a beautiful PNG.
```

## References

- GribStream weather API homepage: https://gribstream.com/
- GribStream MCP page: https://gribstream.com/mcp
- GribStream AI docs: https://gribstream.com/ai
- OpenAPI spec: https://gribstream.com/docs/openapi.yaml
- GribStream dashboard: https://gribstream.com/app/dashboard
