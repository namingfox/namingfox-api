<p align="center">
  <a href="https://namingfox.com"><img src="assets/banner.png" alt="NamingFox API: describe a product, get domain names. Name ideas, each one checked against the domain registry and scored from 1 to 10." width="100%"></a>
</p>

<p align="center">
  <a href="https://namingfox.com/docs"><b>Docs</b></a> &nbsp;·&nbsp;
  <a href="docs/reference.md"><b>Reference</b></a> &nbsp;·&nbsp;
  <a href="#mcp-server"><b>MCP</b></a> &nbsp;·&nbsp;
  <a href="examples"><b>Examples</b></a> &nbsp;·&nbsp;
  <a href="openapi.json"><b>OpenAPI</b></a> &nbsp;·&nbsp;
  <a href="postman/NamingFox_API.postman_collection.json"><b>Postman</b></a> &nbsp;·&nbsp;
  <a href="https://namingfox.com/pricing"><b>Pricing</b></a>
</p>

# NamingFox API

A language model can write names, but it cannot know which domains are already registered. This API does both. Send a description of a product. It writes name ideas, checks each one against the domain registry, drops every name with a registration record, and scores the rest from 1 to 10.

It is the same search as [namingfox.com](https://namingfox.com), for your code and your agents.

## Quick start

**1. Get a key.** Sign in at [namingfox.com](https://namingfox.com), [choose a plan](https://namingfox.com/credits) and make a key on [your account](https://namingfox.com/account).

```bash
export NAMINGFOX_KEY=nf_live_...
```

**2. Start a search.** The answer comes at once, with the search `id`.

```bash
curl -X POST https://api.namingfox.com/v1/searches \
  -H "Authorization: Bearer $NAMINGFOX_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"description": "A booking app for dog walkers in small towns.", "rules": {"target": 2, "min_score": 8}}'
```

```json
{"id": "1mXkKoJJG4Ak", "status": "running", "credits_held": 6, "poll_after_s": 10, "url": "/v1/searches/1mXkKoJJG4Ak"}
```

**3. Get the names.** Ask every 10 seconds until `status` is `done`. A search takes 1 to 9 minutes.

```bash
curl https://api.namingfox.com/v1/searches/1mXkKoJJG4Ak -H "Authorization: Bearer $NAMINGFOX_KEY"
```

```json
{
  "domains": ["daisywalk.com", "merryfetch.com"],
  "status": "done",
  "names": [
    {
      "domain": "daisywalk.com",
      "score": 9.1,
      "reasoning": "Daisy sounds like a dog a neighbor might know, and Walk tells an owner exactly which service is on offer. ...",
      "registry": "no record",
      "other_endings": {"io": "no record", "ai": "no record"},
      "estimated_value_usd": 3258,
      "credits": 3
    }
  ],
  "credits": {"per_name": 3, "held": 6, "used": 6}
}
```

This is a real search from 24 December 2026, shortened. The [reference](docs/reference.md) lists every field.

> [!IMPORTANT]
> `no record` means the registry showed no registration at that moment. It can still hold a name back or sell it as premium, so confirm each name at a registrar before you buy. A score is not a trademark check.

## Ready to run

Each example starts a search, waits and prints the names. They need no packages.

| Language | Run |
|---|---|
| [Python](examples/find_names.py) | `python3 examples/find_names.py "A booking app for dog walkers"` |
| [Node.js 18+](examples/find_names.mjs) | `node examples/find_names.mjs "A booking app for dog walkers"` |
| [Shell](examples/find_names.sh) (curl and jq) | `sh examples/find_names.sh "A booking app for dog walkers"` |

They ask for 3 names at the standard level, so a run costs 3 credits at most.

## MCP server

Use the search from Claude, ChatGPT, Codex, Gemini, Grok Build (Cursor), VS Code or another AI app that speaks MCP. It takes the same key, credits and limits.

```
https://api.namingfox.com/v1/mcp
```

It is Streamable HTTP, with your key in the `Authorization` header. In Claude Code:

```bash
claude mcp add --transport http namingfox https://api.namingfox.com/v1/mcp \
  --header "Authorization: Bearer $NAMINGFOX_KEY"
```

Then ask: "Find 5 domain names for a booking app for dog walkers." The steps for each app are on [namingfox.com/mcp](https://namingfox.com/mcp).

| Tool | What it does |
|---|---|
| `start_name_search` | Starts a search. The only tool that uses credits. The same description and rules within 24 hours give the first search back |
| `get_name_search` | Gives the status, then the names with their scores and reviews |
| `list_name_searches` | Lists your searches, newest first |
| `get_credits` | Shows the credits left |

## Set the rules

All of them are optional and go in `rules`.

| Rule | Default | What it does |
|---|---|---|
| `target` | `10` | How many names you want, 20 at most |
| `tlds` | `["com"]` | Up to 4 of `com`, `io`, `ai`, `co`, `app`, `dev`, `net`, `org`, `de`, `fr`, `es`, `it`, `jp` |
| `max_words` | `2` | Most words in a name, 1 to 3 |
| `words` | `easy` | How common each word must be: `very_easy`, `easy`, `common` or `any` |
| `min_score` | `7.0` | The score to look for: `7.0`, `7.5`, `8.0`, `8.5` or `9.0` |

## What it costs

You pay for names delivered. A search that finds none costs nothing.

| Score of the name | 7.0 | 7.5 | 8.0 | 8.5 | 9.0 |
|---|---|---|---|---|---|
| Credits | 1 | 2 | 3 | 5 | 10 |

A name never costs more than the level you asked for. Plans start at $19 a month for 10 credits, and the website and the API share them. See [pricing](https://namingfox.com/pricing).

## For AI agents

- The [MCP server](#mcp-server) gives an agent the search as 4 tools.
- [`openapi.json`](openapi.json) describes every call. The live copy is at https://api.namingfox.com/v1/openapi.json.
- [`llms.txt`](https://namingfox.com/llms.txt) is the site in plain text.
- Send an `Idempotency-Key` with each new search. A retry with the same key gets the first search back and is never charged twice.
