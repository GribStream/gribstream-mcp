"""Check the listing and examples using only public metadata. No weather requests."""

import json
from pathlib import Path
import re
import urllib.request

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
CARD = "https://gribstream.com/.well-known/mcp/server-card.json"
SCHEMA = "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"


def fetch(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return json.load(response)


def check(listing, schema, card):
    jsonschema.validate(listing, schema)
    if listing["$schema"] != SCHEMA:
        raise ValueError("Update the pinned registry schema when changing server.json")
    if listing["remotes"] != [{"type": "streamable-http", "url": "https://gribstream.com/mcp"}]:
        raise ValueError("Check the public endpoint and transport in server.json")
    version = card["serverInfo"]["version"]
    if listing["version"] != version:
        raise ValueError(f"server.json lists {listing['version']}, production advertises {version}")

    tools = {tool["name"]: tool for tool in card["tools"]}
    expected = set(tools)
    expected.update(prompt["name"] for prompt in card["prompts"])
    expected.update(resource["uri"] for resource in card["resources"])
    for name, pattern, marker in (
        ("README.md", r"^\| `([^`]+)` \|", f"**{version}**"),
        ("llms.txt", r"^- ((?:gribstream_|gribstream://|build_|create_|compare_|choose_|find_)\S+)", f"Hosted version: {version}"),
    ):
        text = (ROOT / name).read_text(encoding="utf-8")
        if marker not in text:
            raise ValueError(f"Update {name} to {version}")
        listed = set(re.findall(pattern, text, re.MULTILINE))
        if listed != expected:
            raise ValueError(f"{name}: missing {sorted(expected - listed)}, stale {sorted(listed - expected)}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name, tool in tools.items():
        auth = {scheme["type"] for scheme in tool["securitySchemes"]}
        label = "No auth" if auth == {"noauth"} else "OAuth required"
        if auth not in ({"noauth"}, {"oauth2"}) or f"| `{name}` | {label}" not in readme:
            raise ValueError(f"Check {name} authentication against the server card")

    examples = sorted((ROOT / "examples/requests").glob("*.json"))
    if not examples:
        raise ValueError("Missing validation examples")
    examples.extend(sorted((ROOT / "skills/forecast-backtesting/assets").glob("*.json")))
    for path in examples:
        data = json.loads(path.read_text(encoding="utf-8"))
        jsonschema.validate(data, tools["gribstream_validate_request"]["inputSchema"])
        endpoint = data.pop("endpoint")
        jsonschema.validate(data, tools[f"gribstream_build_{endpoint}_request"]["inputSchema"])
    queries = sorted((ROOT / "examples/queries").glob("*/*.json"))
    if not queries:
        raise ValueError("Missing live query examples")
    for path in queries:
        data = json.loads(path.read_text(encoding="utf-8"))
        endpoint = path.parent.name
        jsonschema.validate(data, tools[f"gribstream_query_{endpoint}"]["inputSchema"])
    print(f"Hosted MCP {version}: {len(tools)} tools, {len(examples) + len(queries)} "
          "examples checked")


if __name__ == "__main__":
    check(json.loads((ROOT / "server.json").read_text(encoding="utf-8")), fetch(SCHEMA), fetch(CARD))
