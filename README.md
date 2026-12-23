# GribStream Weather MCP

[![MCP Badge](https://lobehub.com/badge/mcp/gribstream-gribstream-mcp)](https://lobehub.com/mcp/gribstream-gribstream-mcp)

Connect an assistant to [GribStream](https://gribstream.com/) to find a weather model, build a validated request or retrieve forecasts. The hosted server runs **1.5.0** over Streamable HTTP at `https://gribstream.com/mcp`. This repository contains its public listing, client setup and worked examples.

**Try it without a token** after connecting your client.

> Find NOAA datasets covering Houston with a 2 m temperature field. Compare the three finest grids, tell me which are forecasts and which are analyses, then build a request for one point. Stop before fetching data.

Ten public tools cover discovery, request building and validation. The two weather query tools require OAuth and use credits on the selected GribStream token. You can inspect the [server card](https://gribstream.com/.well-known/mcp/server-card.json) without signing in.

## Worked examples

| Task | What to check |
| --- | --- |
| [Backtest a day-ahead decision](examples/request-workflows.md#day-ahead-wind-backtest) | Measure how an extra hour of delivery lag changes eight inputs |
| [Estimate solar generation in Denver](examples/request-workflows.md#solar-generation-in-denver) | Recover sunlight in each hour before applying an inverter limit |
| [Estimate North Sea wind power](examples/request-workflows.md#north-sea-wind-power) | Compare averaging power with averaging wind speed |
| [Replay a Houston forecast](examples/request-workflows.md#historical-temperature-cutoff) | Separate model initialization from publication time |
| [Compare four GEFS members](examples/request-workflows.md#one-ensemble-run) | Use equal run bounds and align valid hours |
| [Track a Montevideo wind revision](examples/request-workflows.md#wind-revisions-near-montevideo) | Reproduce the change from 6.78 to 8.91 m/s from a public sample |

For client-specific setup see [ChatGPT, Claude, Codex and n8n](https://gribstream.com/ai). For scripted analysis see the [Python client](https://github.com/GribStream/python-client).

## Install the forecast backtesting skill

In a project where you use Codex, Cursor or Claude Code, run the [skills CLI](https://github.com/vercel-labs/skills) and select your agent.

```sh
npx skills add GribStream/gribstream-mcp --skill forecast-backtesting --project
```

Start a new session and try this with the [skill](skills/forecast-backtesting/SKILL.md).

> Use the forecast-backtesting skill and its offline Montevideo sample. I freeze tomorrow’s wind forecast at 20 UTC on December 10. If the files arrive 120 minutes after initialization, which run can I use? What changes if the files take one minute longer? Show the largest difference in m/s.

The 18 UTC run arrives exactly on time in the first scenario. In the second, the desk has to use 12 UTC. The largest change is **0.81 m/s** at 18 UTC the next day. Run `python3 skills/forecast-backtesting/scripts/replay.py --delays 120 121` from this checkout to check the numbers.

The replay uses the bundled NOAA data and Python’s standard library. Installing the skill does not connect an account. For new locations, [connect the hosted MCP server](#connect) to validate requests before deciding whether to spend credits on data.

## Choose a forecast model

Start with the location, decision time and forecast horizon. Ask the assistant to check coverage and resolve the field on each dataset before comparing values.

| Question to ask your assistant | Model pages |
| --- | --- |
| Which global runs cover the same valid hour and have matching lead times? | [NOAA GFS](https://gribstream.com/models/gfs) and [ECMWF IFS](https://gribstream.com/models/ifsoper) |
| How much do members of one global ensemble disagree about temperature? | [GEFS atmospheric members](https://gribstream.com/models/gefsatmos) |
| For a site in the contiguous US, how does an individual short-range forecast compare with the national blend? | [HRRR](https://gribstream.com/models/hrrr) and [NBM](https://gribstream.com/models/nbm) |
| Which regional models cover my site in France and report the same precipitation interval? | [DWD ICON-EU](https://gribstream.com/models/iconeu) and [Météo-France AROME](https://gribstream.com/models/aromefrance) |

## Connect

Use the hosted endpoint exactly as shown in any MCP client that supports remote Streamable HTTP:

```text
https://gribstream.com/mcp
```

Do not include trailing punctuation in the URL.

Generic configuration shape:

```json
{
  "mcpServers": {
    "gribstream": {
      "url": "https://gribstream.com/mcp"
    }
  }
}
```

LobeHub quick import configuration:

```json
{
  "mcpServers": {
    "gribstream": {
      "type": "http",
      "url": "https://gribstream.com/mcp"
    }
  }
}
```

Some clients require an explicit transport field:

```json
{
  "mcpServers": {
    "gribstream": {
      "type": "streamable-http",
      "url": "https://gribstream.com/mcp"
    }
  }
}
```

## OAuth

OAuth is needed for live query tools. Most MCP clients should discover OAuth from the hosted endpoint automatically, either during connector setup or when the client requests authenticated tools. If a client asks for manual OAuth 2.0 fields, use:

```text
Authorization URL: https://gribstream.com/authorize
Token URL: https://gribstream.com/token
Client ID: gribstream-mcp-public
Client Secret: leave empty; do not enter a value
Scopes: leave empty
Resource or audience, if requested: https://gribstream.com/mcp
```

OAuth discovery endpoints:

```text
https://gribstream.com/.well-known/oauth-protected-resource/mcp
https://gribstream.com/.well-known/oauth-authorization-server
```

The OAuth client is public and uses PKCE with `token_endpoint_auth_method` set to `none`. Native desktop clients may use loopback redirect URIs such as `http://localhost:{port}/...`, `http://127.0.0.1:{port}/...`, or `http://[::1]:{port}/...`. A setup form that requires a non-empty client secret is asking for a confidential-client flow and is not compatible with this public MCP OAuth flow.

If your client reports `invalid_grant` after a token refresh, reconnect GribStream in that client. If you maintain a client, see [how to handle token rotation](examples/client-config.md#token-rotation).

If the tool list still shows only the older dataset filters, refresh your client's tool metadata or reconnect and start a new conversation. Compare `serverInfo.version` with the [server card](https://gribstream.com/.well-known/mcp/server-card.json).

## Server Features

LobeHub and other MCP crawlers may call MCP tools "skills". The live GribStream MCP server exposes the following skills/tools, prompts, and resources.

### Skill List

| Name | Auth | Description |
| --- | --- | --- |
| `gribstream_list_datasets` | No auth, public, read-only | Filter by provider, region, forecast time and shared variable. Rank by nominal resolution. |
| `gribstream_get_dataset` | No auth, public, read-only | Get full public metadata for one dataset code. |
| `gribstream_list_parameters` | No auth, public, read-only | List parameter summaries for one dataset. |
| `gribstream_get_parameter` | No auth, public, read-only | Get detailed metadata and exact selector variations for one dataset parameter. |
| `gribstream_list_shared_parameters` | No auth, public, read-only | List normalized shared parameter presets. |
| `gribstream_resolve_shared_parameter` | No auth, public, read-only | Resolve one shared parameter preset to native variables and expressions. |
| `gribstream_get_expression_reference` | No auth, public, read-only | Get GribStream expression-language rules, examples, and math functions. |
| `gribstream_build_timeseries_request` | No auth, public, read-only | Build and validate a copy-pasteable authenticated `/timeseries` API request without sending it. |
| `gribstream_build_runs_request` | No auth, public, read-only | Build and validate a copy-pasteable authenticated `/runs` API request without sending it. |
| `gribstream_validate_request` | No auth, public, read-only | Validate request shape, selector tuples, and expression syntax without querying weather values. |
| `gribstream_query_timeseries` | OAuth required, data query | Execute an authenticated `/timeseries` request and return actual weather values. |
| `gribstream_query_runs` | OAuth required, data query | Execute an authenticated `/runs` request and return actual weather values across model runs. |

The hosted server lists all 12 tools before sign-in. Only `gribstream_query_timeseries` and `gribstream_query_runs` require authorization to run.

### Prompt List

| Name | Description |
| --- | --- |
| `build_gribstream_api_request` | Turn a weather question into a validated GribStream `/timeseries` or `/runs` request and runnable curl. |
| `build_gfs_forecast_request` | Create a validated GFS request for common forecast variables at points or grids. |
| `build_historical_forecast_request` | Build a request for archived forecasts or forecasts selected by a model-run-time cutoff. |
| `create_grid_request` | Create a GribStream request over a latitude/longitude grid instead of point coordinates. |
| `compare_forecast_runs` | Build a `/runs` request to compare model forecasts across runs or lead times. |
| `choose_weather_dataset` | Choose a GribStream dataset for a region, horizon, weather signal, or forecast task. |
| `find_weather_variable` | Find the exact dataset parameter selectors for a weather signal. |

### Resource List

| URI | MIME Type | Description |
| --- | --- | --- |
| `gribstream://openapi` | `application/yaml` | Machine-readable GribStream OpenAPI specification. |
| `gribstream://skill/gribstream-query` | `text/markdown` | Vendor-neutral behavioral instructions for AI tools using GribStream. |

### Live Query Output

Generated curl commands use `--compressed` to request and decode gzip automatically. Uncompressed responses still work. The inline size limit is unchanged.

Authenticated live query tools support CSV, JSON, NDJSON, and Parquet results. Small CSV, JSON, and NDJSON results can be returned inline. Set `delivery=url` for dense grids or large results to receive a short-lived signed HTTPS `resource_link` to the complete file instead.

- URL delivery works with CSV, JSON, NDJSON, and Parquet. Parquet always uses URL delivery.
- Download the exact signed URL once without an API token. This consumes the MCP result; it is not a separate direct GribStream API request.
- The 10 MB `max_bytes` limit applies only to inline MCP results. URL artifacts use a separate server-configured size limit, so omit `max_bytes` when using `delivery=url`.
- For dense grids, prefer Parquet when a compatible reader is already installed; otherwise use CSV with `delivery=url`. Do not install a dependency or write a Parquet parser solely for one result.
- Use one grid request and only split after an actual request or artifact-size error. If splitting is necessary, split time first, variables second, and space last.
- `structuredContent` includes metadata such as `content_type`, `rows`, `bytes`, `columns`, `schema`, `delivery`, `cache_hit`, `signed_url_expires_at`, and `suggested_filename` when applicable.
- Inline tabular results also include a preview plus `request_hash`, `response_hash`, and `result_hash`. Use `suggested_filename` when saving multiple results so repeated requests or comparisons do not overwrite earlier files.
- Rows are streamed from parallel extraction and are not guaranteed to be sorted. Sort by `forecasted_time` for `/timeseries`, and by `forecasted_at` plus `forecasted_time` for `/runs`, before plotting or comparing time series.

## Links

- Official GribStream weather API homepage: `https://gribstream.com/`
- Endpoint: `https://gribstream.com/mcp`
- MCP page: `https://gribstream.com/mcp`
- Icon: `https://gribstream.com/gribstream_small.png`
- OpenAPI: `https://gribstream.com/docs/openapi.yaml`
- AI setup docs: `https://gribstream.com/ai`
- API dashboard: `https://gribstream.com/app/dashboard`

## Try It

After connecting GribStream MCP to an AI tool, ask:

```text
Use GribStream MCP to build a GFS 2m temperature timeseries request for Houston for tomorrow at 12:00 UTC. Validate the request and return a runnable curl command.
```

If your client has completed OAuth, you can also ask it to run the query:

```text
Use GribStream MCP to run a GFS 2m temperature timeseries query for Houston for tomorrow at 12:00 UTC and return CSV.
```

For a dense-grid visualization:

```text
Using GribStream, plot the latest available ICON-D2 2 metre temperature forecast over Germany at 0.025 degree resolution as a beautiful PNG.
```

Or:

```text
Use GribStream MCP to find the best dataset for short-range precipitation forecasts in the continental United States. Explain the tradeoffs and build a validated example request.
```

More examples:

- [Client configuration examples](examples/client-config.md)
- [Weather request workflows](examples/request-workflows.md)

For the GribStream API itself, see the [OpenAPI specification](https://gribstream.com/docs/openapi.yaml).

[![MCP Badge](https://lobehub.com/badge/mcp/gribstream-gribstream-mcp)](https://lobehub.com/mcp/gribstream-gribstream-mcp)
