# Reference

Base URL: `https://api.namingfox.com/v1`. Send your key on every call as `Authorization: Bearer nf_live_...`.

- [Endpoints](#endpoints)
- [Start a search](#start-a-search)
- [Read a search](#read-a-search)
- [Credits](#credits)
- [Retries](#retries)
- [Limits](#limits)
- [Errors](#errors)
- [Versions](#versions)

## Endpoints

| Call | What it does | Cost |
|---|---|---|
| `POST /searches` | Starts a search and answers `202` with its `id` | the names it delivers |
| `GET /searches/{id}` | Status, progress and result of one search | free |
| `GET /searches?limit=20` | Your searches, newest first. Page with `next_cursor` | free |
| `GET /account` | Credits left, their worth in dollars, limits. Also a key check | free |
| `GET /packs` | The yearly plans and their prices. Needs no key | free |
| `POST /invoices` | Buys a yearly plan. Answers a crypto payment page | the plan, once paid |
| `GET /invoices/{id}` | Status of a payment | free |

## Start a search

`POST /searches` with `Content-Type: application/json`.

| Field | Type | Default | Notes |
|---|---|---|---|
| `description` | string, 10 to 600 characters | required | What the website or product does, in plain words |
| `rules.target` | integer | `10` | Names wanted. The most is 20 at `min_score` 7.0, 15 at 7.5, 10 at 8.0, 5 at 8.5 and 3 at 9.0 |
| `rules.tlds` | 1 to 4 endings | `["com"]` | Always checked in the order `com`, `io`, `ai`, `co`, `app`, `dev`, `net`, `org`, `de`, `fr`, `es`, `it`, `jp`. A name is kept on the first one with no registration record |
| `rules.max_words` | 1 to 3 | `2` | Most words in a name, counted the way a reader sees them |
| `rules.words` | `very_easy`, `easy`, `common`, `any` | `easy` | How common every word must be |
| `rules.min_score` | 7.0 to 9.0 | `7.0` | The level to look for: 7.0, 7.5, 8.0, 8.5 or 9.0. Another value goes down to the level under it |

A higher level is rarer, so the search looks longer. When fewer names reach it than you asked for, the list is filled with the next best names, never under 7.0.

## Read a search

`status` is `running`, `done` or `failed`. While it runs, `progress.good` counts the names found so far. A failed search gives its reason in `error` and uses no credits.

A finished search has three lists, each with the highest estimated value first (a search with `.de`, `.fr`, `.es`, `.it` or `.jp`: highest score first):

- `domains`: the delivered names as plain text.
- `names`: the same names with every detail.
- `runners_up`: names that were not picked, each with the rule it missed in `missed_rule`.

| Field of a name | What it is |
|---|---|
| `score` | The final score, 1.0 to 10.0. The average of the next two |
| `first_score` | From a fixed rubric: fit, recall, spelling, clash and length. The parts are in `breakdown` |
| `second_opinion` | A review of the name as a brand. The parts are in `second_breakdown`. `null` if the name was not reviewed |
| `best_fit` | The part of your description that the name fits best |
| `reasoning` | The review in 2 or 3 sentences: a strength, then the main weakness |
| `registry` | `no record`: the registry showed no registration |
| `other_endings` | The same name on other endings, for information |
| `estimated_value_usd` | An estimate, set a little low. `null` if there is none, and always on `.de`, `.fr`, `.es`, `.it` and `.jp` |
| `credits` | What this name cost |

## Credits

One credit is one name at the standard level, 7.0. A name costs 2 credits at 7.5, 3 at 8.0, 5 at 8.5 and 10 at 9.0. It pays the price of the level its own score reaches, never more than the level you asked for.

A search first holds the level's price for each name you ask for (`credits.held`). When it ends, it keeps the price of the names it delivered (`credits.used`) and gives the rest back.

**Example.** You ask for 5 names at 8.5, and 25 credits are held. The search finds 3 names at 8.5 and fills the list with 2 at 8.0. It keeps 3 × 5 + 2 × 3 = 21 credits and returns 4.

| Plan | Monthly | Yearly |
|---|---|---|
| Starter | $19 for 10 credits | $190 for 120 credits |
| Builder | $45 for 50 credits | $450 for 600 credits |
| Studio | $99 for 150 credits | $990 for 1,800 credits |

Pay by card on [namingfox.com/credits](https://namingfox.com/credits), monthly or yearly. From code you can buy a yearly plan with crypto:

```bash
curl -X POST https://api.namingfox.com/v1/invoices \
  -H "Authorization: Bearer $NAMINGFOX_KEY" \
  -H "Content-Type: application/json" \
  -d '{"pack": "starter"}'
```

`pack` is `starter`, `standard` (Builder) or `pro` (Studio). Open `invoice_url` from the answer and pay. The credits arrive when the payment confirms. Anyone with `receipt_url` can see the receipt, so keep that link to yourself.

## Retries

Send an `Idempotency-Key` with every `POST /searches`: 1 to 100 letters, digits and `_ . : -`. If the request times out, send it again with the same key and body. You get the first search back, never a second one. Keys are kept for 24 hours. Without a key, every POST starts a new search.

## Limits

| Limit | Value |
|---|---|
| Running searches | 3 at a time for an account |
| Searches started | 30 an hour for an account |
| Searches that find no names | 5 a day for an account |
| Other requests | 120 a minute for a key |
| Invoices | 10 an hour for an account |
| Requests from one IP address | 120 a minute, 20 of them POST |

Over a limit you get `429` and a `Retry-After` header in seconds. A fourth running search gets `409 busy`.

> [!NOTE]
> Send your own `User-Agent`. The default name of Python's `urllib` is refused with `403`.

## Errors

Every error has the same shape, and every answer has an `X-Request-Id` header.

```json
{"error": {"code": "bad_key", "message": "Send a live API key as Authorization: Bearer nf_live_...", "docs": "https://namingfox.com/docs#bad_key"}}
```

| Code | Status | What to do |
|---|---|---|
| `invalid_request` | 400 | A field is missing or out of range. The message names it |
| `idempotency_key_required` | 400 | The `Idempotency-Key` has a wrong character or length |
| `bad_cursor` | 400 | Send `next_cursor` exactly as it came back |
| `unknown_pack` | 400 | Use `starter`, `standard` or `pro` |
| `bad_key` | 401 | The key is missing, wrong or revoked |
| `no_credits` | 402 | Your credits do not cover the names you asked for |
| `not_found` | 404 | No search or invoice with this id on this account |
| `method_not_allowed` | 405 | This path does not take this method |
| `busy` | 409 | 3 searches already run. Wait for one to finish |
| `idempotency_conflict` | 409 | This `Idempotency-Key` was used with another body |
| `body_too_large` | 413 | The body is over 8 KB |
| `json_only` | 415 | Send JSON with `Content-Type: application/json` |
| `rate_limited` | 429 | Wait the seconds in `Retry-After` |
| `cap` | 429 | The service is full, or 5 searches found no names today |
| `payments_unavailable` | 502 | The payment page did not answer. Try again in a minute |
| `origin_unavailable` | 502 | The API did not answer. Try again in a minute |

## Versions

This is version 1. It may get new fields and endpoints, so ignore fields you do not know. A change that renames or removes something comes as `/v2`.
