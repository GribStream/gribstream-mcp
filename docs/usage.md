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
6. Run the query through authenticated MCP, or run the generated `curl` command with your API token. For dense grids or large results, use `delivery=url`.

## Result Delivery

Authenticated live query tools support CSV, JSON, NDJSON, and Parquet. Small text results may be returned inline. For dense grids or large tabular results, set `delivery=url` to receive a short-lived signed HTTPS `resource_link` to the complete file.

Download the exact returned URL once with the client's normal HTTPS or file-download capability. The signed URL needs no API token: downloading it is consumption of the selected MCP result, not a separate direct GribStream API request. Do not look for an MCP `resources/read` operation or repeat the weather query merely to obtain the file bytes.

The MCP `max_bytes` field controls inline results and has a 10,000,000-byte maximum. It does not limit URL-delivered artifacts. Omit `max_bytes` when using `delivery=url`; the API applies a separate server-configured artifact limit.

For dense grids, use one grid request. Prefer `application/vnd.apache.parquet` when a compatible reader is already available; otherwise use `text/csv` with `delivery=url`. Do not install a Parquet dependency or write a parser solely for one response. Only split after a real request or artifact-size error, and split by time before variables and by variables before space.

URL-delivered results include metadata such as `content_type`, `rows`, `bytes`, `delivery`, `cache_hit`, `generated_at`, `signed_url_expires_at`, and `suggested_filename` in `structuredContent`. Inline results include format-specific data or resources plus a short preview and identity hashes.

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
