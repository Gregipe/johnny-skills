---
name: johnny-mcp-onboarding
description: "Use when onboarding MCP servers (Zomato, Razorpay, Kite)."
version: 1.0.0
author: Johnny
license: MIT
metadata:
  hermes:
    tags: [mcp, integrations, zomato, kite, oauth, johnny]
    category: mcp
---

# MCP Service Onboarding (Greg's profiles)

## When to Use

- Adding a transactional MCP server (Zomato, Razorpay, Swiggy, Kite) to Greg's profiles
- Fixing OAuth login failures, disabled-server saves, or post-restart tool discovery for MCP servers
- Re-verifying an MCP integration end-to-end after config changes

Procedure for wiring transactional MCP servers into Hermes (johnny profile) — Zomato was the
first, Oct 2026. Native MCP client docs: native-mcp skill.

## Zomato

- Endpoint: `https://mcp-server.zomato.com/mcp` (remote HTTP, OAuth 2.0 browser flow)
- Config: `hermes mcp add zomato --url https://mcp-server.zomato.com/mcp --auth oauth`
- Auth: Zomato account = Greg's phone number + OTP. On a server host there is no local browser —
the flow prints an authorize URL for Greg to open manually; see "Headless OAuth re-login" below.
Tokens are cached locally after success.
- 10 tools: get_restaurants_for_keyword, get_restaurant_menu_by_categories,
get_menu_items_listing, get_saved_addresses_for_user, create_cart, checkout_cart,
get_order_history, get_order_tracking_info, bind_user_number(_verify_code).
- SAFETY RULE: Zomato orders are real money. Always confirm the full order (restaurant,
items, address, payment method) with Greg BEFORE checkout_cart. Never place an order he
hasn't explicitly approved. create_cart's own tool description demands asking the payment
method — comply.

## Zerodha Kite (official MCP)

- Official server: `zerodha/kite-mcp-server`; hosted endpoint `https://mcp.kite.trade/mcp`
(remote HTTP). Auth is MCP-spec OAuth at the transport: the README's "no API keys required"
means no Kite API keys, NOT no MCP auth. Add with `--auth oauth` (or answer "y" to the
interactive 'Does this server require authentication?' prompt) — a plain add gets HTTP 401
on both Streamable HTTP and SSE. Tools: login, get_profile,
get_margins, get_holdings, get_positions, get_mf_holdings,
get_quotes/get_ltp/get_ohlc/get_historical_data/search_instruments,
get_orders/get_trades/get_order_history, GTT management, place/modify/cancel_order.
- The HOSTED version excludes the destructive trading tools (place/modify/cancel_order) for
security — read-only portfolio + MF holdings out of the box, which fits the standing
no-orders-without-approval rule. Trading ops need self-hosting (Go binary, env
KITE_API_KEY/KITE_API_SECRET; `EXCLUDED_TOOLS=place_order,modify_order,cancel_order`
builds a read-only instance).
- Kite Connect tiers (2026): Personal free — orders, GTT, holdings, positions, funds,
margins, but NO market data. Connect ₹500/mo per API key adds live quotes/WebSocket +
historical candles (waived next month when brokerage ≥ ₹2,000). Order placement requires
the caller's static IP whitelisted in the Kite Connect console; read-only calls don't.
The VPS has a static IP, Greg's home Mac may not. Kite access tokens expire daily — a
fresh login every trading day.
- Mutual funds (Coin): MF holdings and MF orders are readable via the BSE STARMF APIs; MF
buy/redemption endpoints exist, but SIP/SWP instruction setup may still require the Coin UI
(payment mandates) — verify before promising API-driven SIP/SWP.
- SAFETY RULE: orders are real money. Default to read-only; confirm every order with Greg
BEFORE placing (same bar as Zomato).

## Read-only calls when the tools are parked in-session

Symptom: `hermes mcp test kite` connects and discovers 8 tools, but agent sessions (CLI, one-shot
`hermes -z`) show zero kite tools (tool_search finds none) and agent.log says the server is parked
after 401s. Restarting the long-lived process re-registers; until then, call the MCP endpoint
directly over HTTP with the cached token: read `mcp-tokens/kite.json` (access_token, expires_at;
valid ~7 days, NO refresh_token stored — a dead token means re-login), then POST
`https://mcp.kite.trade/mcp` with Bearer + `MCP-Protocol-Version: 2025-06-18`:
`initialize` → read `Mcp-Session-Id` header → `notifications/initialized` (returns EMPTY body,
parse guard it) → `tools/call` with the session id. Responses may be SSE (`data:` lines) or plain
JSON. Worked script (Dec 2026): `~/profiles/johnny/cache/scratch/kite_readonly.py`.
Tool args: `portfolio` takes mode=profile|holdings; `mutual_funds` REQUIRES mode=holdings (empty
args → "Invalid mode. Must be one of: holdings"). Hosted kite MCP exposes no orders tool — read-only.

## Pitfalls (cost us two OAuth rounds)

- Default oauth timeout is 30s — phone-OTP logins take 60-120s and the callback races it.
BEFORE running the flow, set: `hermes config set mcp_servers.<name>.oauth.timeout 900` and
`hermes config set mcp_servers.<name>.connect_timeout 180`. On a chat platform the paste-back
round trip (Greg opens the URL, logs in, copies the redirect, sends it back) routinely exceeds
300s — at 300 the waiting login dies with 'OAuth callback timed out' and everything must restart.
- Pre-setting `mcp_servers.<name>.oauth.timeout` / `.connect_timeout` (the step above) creates
the config entry, so the subsequent `hermes mcp add` opens with "Server '<name>' already
exists. Overwrite?" — answer y; the add overwrites with the full URL/auth config.
- If the add-time connect fails, the server saves DISABLED. Re-enable with
`hermes config set mcp_servers.<name>.enabled true`, then `hermes mcp login <name> --flow browser`.
- `hermes mcp add` is interactive (two prompts: 'continue without auth' + 'save anyway').
Run it with pty=true + background=true and answer via process_manage submit; the first
prompt consumes input before the save prompt, so submit "n" then "y" in order.
- No hot-reload: MCP tools appear in long-lived processes only after restart
(`hermes gateway restart` for the messaging gateway; /new for TUI sessions).
Fresh one-shot processes (`hermes -z`, dashboard bridge chat runs) get them immediately.
- Verify E2E before declaring done: `hermes mcp test <name>` for the connection + tool list,
then a read-only `hermes -z` prompt calling one of the tools (e.g. list saved addresses).
- Tokens expire or vanish while config stays enabled — symptom: the server's tools are silently
absent (tool_search finds none) and `hermes mcp test <name>` reports 'no cached tokens found'.
Check state with `hermes mcp list` (there is no `hermes mcp status` command).

## Headless OAuth re-login (server host, Greg remote)

0. Prefer device flow: `hermes mcp login <name> --flow device` — Greg types a short code on a
verification page, no paste-back round trip. BUT the provider must advertise RFC 8628 device
authorization; kite's does not (`Authentication failed: Server does not advertise device
authorization; use --flow browser`). Probe device flow first, fall back to browser paste-back.
1. Do the paste-back via the dedicated `hermes mcp login <name>` (browser flow), NOT via
`mcp add`: the add command's OAuth wait races its connect_timeout and a human round trip loses
(connect times out, the CLI falls through to 'Save config anyway?'), while login waits at the
paste prompt for the full oauth.timeout.
2. Start it with background=true + pty=true; poll output (process_manage poll) for the authorize
URL. On Greg's Mac, launch his browser directly with terminal `open "<url>"` instead of sending
him the URL to copy — long URLs wrapped in chat pick up spaces when copied and break the flow.
He just authorizes and sends back the redirect URL.
3. The redirect_uri is a localhost callback — on Greg's device the redirect lands on an error page;
the `?code=...&state=...` is in the browser address bar. Have him paste the FULL redirect URL back
(spaces/line breaks in the paste are fine — strip them before submit).
4. Submit it to the waiting login prompt (process_manage submit), then verify with `hermes mcp test <name>`.
5. If the submit returns 'already exited', the flow timed out — the pasted code is dead (state
and PKCE are bound to that flow instance). Restart the login and send Greg the FRESH URL;
his browser session persists, so re-approval is usually one tap and no new OTP.
6. A late paste can land on the WRONG prompt: an `mcp add` whose connect timed out first falls
through to 'Save config anyway? [y/N]' — a URL submitted then is read as the y/N answer
(No), the config is NOT saved, and the single-use code is burned. Never resubmit that URL:
restart `mcp login` for a fresh authorize URL. The line 'Got authorization code from paste —
completing flow' is not proof the config saved — verify with `hermes mcp list` and
`hermes mcp test <name>`.
7. `mcp login` fails with "Server '<name>' has no URL — not an OAuth-capable server" when a
previous failed add left a STUB config entry (timeout keys but no url/auth). Fix by patching
the `mcp_servers.<name>` block in the profile's config.yaml to a full working shape —
url, auth: oauth, enabled: true, connect_timeout, oauth:{flow,timeout} — mirroring another
working server's entry, then re-run login.

## Indian MCP landscape (researched Oct 2026, all verified with source URLs)

Official: Razorpay, Cashfree, Pine Labs, Juspay, Paytm, PhonePe (docs), Setu, Zerodha Kite
(hosted MCP at mcp.kite.trade/mcp — see Kite section),
Groww, Upstox, Dhan, 5paisa, HDFC SKY, NSE (nseindia.com/nse-mcp, free data), Fi Money,
Perfios Kscan, PolicyBazaar, Zoho (CRM/Books/Creator/Cliq/Analytics/Payments), Freshworks,
Chargebee, MoEngage, CleverTap, Darwinbox, BrowserStack (mcp.browserstack.com), LambdaTest/TestMu,
Exotel (voice/SMS/VoiceBots — most relevant to Hunar domain), Postman, Hasura PromptQL,
Sarvam AI (STT/TTS/translation), Ola Krutrim Cloud (docs.cloud.olakrutrim.com/mcp/overview),
Yellow.ai (docs only), Swiggy, Zomato, Shiprocket (shipping), GoKwik KwikCheckout.
Community only: Blinkit, Zepto, BigBasket, Flipkart, Myntra, Dukaan, Gupshup, Kissflow,
Kaleyra, Angel One, ICICI Direct, India Stack (github.com/rehan1020/mcp-india-stack).
None found: CRED, BharatPe, Jupiter, Niyo, Nium, Lendingkart, IRCTC, DigiLocker, ISRO.

## Zerodha Kite (added Dec 2026)

- Endpoint: `https://mcp.kite.trade/mcp` (OFFICIAL — github.com/zerodha/kite-mcp-server, hosted).
  Auth is MCP-spec OAuth at the TRANSPORT level (unauthenticated POST → 401), so add with
  `--auth oauth`; the server's own `login` tool is for self-hosted Kite Connect keys, not this.
- Add: `hermes mcp add kite --url https://mcp.kite.trade/mcp --auth oauth --connect-timeout 180`.
  FIRST set `mcp_servers.kite.oauth.timeout 900` (Kite login = credentials + TOTP, slow) — and
  do it on EVERY profile that will run kite, including the server profile
  (`ssh … hermes --profile johnny config set` before the add): on a headless host the
  paste-back round trip is bounded by connect_timeout, and a human round trip exceeds the
  default, so without the pre-set window the flow times out and the paste lands on the wrong
  prompt (see Headless OAuth re-login).
  Interactive prompts in order: overwrite? (appears if you pre-set config keys) → y; auth already
  configured; enable tools → y. The browser opens automatically on the Mac and the flow completes
  via the localhost callback — no paste-back needed locally.
- 8 tools: alerts, gtt, help, market, mutual_funds (Coin MF holdings/orders — BSE STARMF),
  orders (place/modify/cancel), portfolio (profile/holdings/positions/margins), session.
- SAFETY RULE: orders and MF redemptions are real money. Read-only by default; every order or
  redemption needs Greg's explicit confirmation (same as Zomato).
- Tokens are server-issued OAuth 2.0, auto-refreshed by the MCP client — unlike raw Kite Connect
  access tokens there is no daily re-login.
- Pitfalls: (1) after the enable-tools answer the pty can stall silent for minutes while the save
  completes — press Enter (empty submit) to unblock, then verify `hermes mcp test kite`; (2) a
  read-only `hermes -z` E2E probe can exceed 300s (agent loop, not auth) — run it background with
  notify_on_complete=true; (3) open TUI sessions need /reload-mcp (or a new session) to see tools;
  (4) the orders tool exposes ONLY today's book — history mode needs an order_id, so multi-year
  trade history must come from Zerodha Console → Reports → Tax P&L CSV exports, not the API;
  (5) holdings `realised_quantity`==quantity and `authorised_date`=today on every row is a mapper
  artifact of the hosted server, NOT sell activity — verify against the orders tool before
  concluding sales happened (Dec 2026: flagged as full liquidation, was a false alarm).

## Pitfall: GLM-5.3 delegation balance

delegate_task children inherit delegation.provider/model from config.yaml (pinned glm-5.3).
When GLM credits run out children die mid-task with HTTP 429 (Zai balance exhausted) while the
main session (deepseek) keeps working. Re-pin with hermes config set delegation.provider deepseek
+ delegation.model deepseek-v4-pro, or top up GLM.
