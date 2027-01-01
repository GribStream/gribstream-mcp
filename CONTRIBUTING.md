# Contributing

Thanks for improving GribStream MCP documentation and examples.

## Scope

Good contributions include:

- Clearer setup instructions for MCP clients.
- Better examples for weather forecast workflows.
- Corrections to public metadata in `server.json`.
- Fixes for broken links, typos, or unclear wording.

Please keep examples focused on the hosted endpoint:

```text
https://gribstream.com/mcp
```

## Checks

```bash
python -m pip install "jsonschema>=4.18,<5"
python scripts/check_listing.py
```

The check reads the public registry schema and GribStream server card. It compares the hosted version, tools, authentication, prompts and resources against this listing, then checks the JSON examples against the advertised input schemas. It needs network access and no credentials. It runs on pull requests and can be started manually after a server release.

Before release, also pass each file in `examples/requests` to the public `gribstream_validate_request` tool. For files in `examples/queries/<endpoint>`, validate just `dataset`, `request` and the endpoint from the directory name. Keep file options on the live tool. No weather calls are needed for these checks. A schema check alone cannot check dataset selectors. Review warnings and update `CHANGELOG.md`. Publishing to the registry is a separate step after merge.
