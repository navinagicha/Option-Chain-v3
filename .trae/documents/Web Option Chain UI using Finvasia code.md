## Overview
- Build a small backend service that reuses the existing Finvasia option-chain logic and a simple frontend page to display the chain.
- Credentials move from `Login.txt` to a JSON file, then used by the service to login to Shoonya and stream option quotes.
- Expiry dropdowns follow the revised NSE/BSE rules you provided (2 weekly + 2 monthly for NIFTY and SENSEX; monthly-only for all other symbols).

## What Exists
- Login and websocket bootstrapping in `finvasia tool/Finvasia_Core_V3_002.py`:
  - Shoonya login: `finvasia tool/Finvasia_Core_V3_002.py:145–274`
  - Websocket start: `finvasia tool/Finvasia_Core_V3_002.py:3142–3147`
  - Quote handler populating `live_data`: `finvasia tool/Finvasia_Core_V3_002.py:304–352`
- Instrument token loading (symbols, expiries, strikes): `LoadInstrument_token` in `finvasia tool/Finvasia_Core_V3_002.py:1330–1441`
- Option chain construction using live websocket data:
  - Standard: `start_optionchain` `finvasia tool/Finvasia_Core_V3_002.py:1444–2099`
  - Pro: `start_optionchain_Pro` `finvasia tool/Finvasia_Core_V3_002.py:2171–2809`

## Backend (Python FastAPI)
- New module `server/option_chain_service.py` that:
  - Reads `login.json` and performs Shoonya login using `NorenRestApiPy.NorenApi` (replacing Excel reads in `Shoonya_login`).
  - Calls `LoadInstrument_token()` to cache instrument dataframes for `NFO/BFO/...` (reuse code at `finvasia tool/Finvasia_Core_V3_002.py:1330–1441`).
  - Starts websocket with the existing callbacks to keep `live_data` updated (reuse code at `finvasia tool/Finvasia_Core_V3_002.py:304–352` and `3142–3147`).
  - Exposes REST endpoints:
    - `GET /symbols?exchange=NFO|BFO`: unique symbols from instrument cache (index and stocks).
    - `GET /expiries?symbol=...&exchange=...`: returns upcoming expiries computed per rules and filtered to actual instrument expiries.
    - `GET /option-chain?symbol=...&exchange=...&expiry=YYYY-MM-DD&limitStrikes=N`: builds the chain JSON by reusing the core logic from `start_optionchain` (token discovery, subscription, building the `pd_oc` table), without Excel writes.
  - Notes:
    - We will initially omit IV/Greeks if `GetIVGreeks` isn’t available; they can be added if the module in the zip is accessible.
    - Keep secrets out of logs; no printing of credential values or tokens.

## Credentials (`login.json`)
- Generated from `Login.txt` at `d:\2 Stock\Backtesting\V2\Option Chain v3\Login.txt` without exposing values.
- Structure:
  - `user_id`, `password`, `totp_secret`, `vendor_code`, `api_secret`, `login_method` (default `New_Session`).
- `totp_secret` used with `pyotp` to compute the current 2FA pin.

## Expiry Rules Implementation
- For NIFTY (NSE/NFO):
  - Weekly: next two Tuesdays.
  - Monthly: next two months’ last Tuesday.
- For SENSEX (BSE/BFO):
  - Weekly: next two Thursdays.
  - Monthly: next two months’ last Thursday.
- Others:
  - NSE BankNIFTY monthly: last Tuesday.
  - NSE single stocks and FINNIFTY/MIDCPNIFTY/NIFTYNXT50: last Thursday (unchanged in your list).
  - BSE BANKEX/SENSEX50 monthly: last Thursday.
- Endpoint `GET /expiries` computes theoretical dates per above, then intersects with instrument expiries for the symbol (from the `df_ins_*` cache). Duplicates are removed; if fewer than two weekly exist, we degrade gracefully to available ones.

## Frontend (HTML)
- One static page `web/index.html` with a minimal script:
  - Controls: `exchange` selector (`NSE/NFO` or `BSE/BFO`), `symbol` selector, `expiry` dropdown.
  - For NIFTY/SENSEX: show two weekly + two monthly expiries. For others: monthly-only.
  - On `symbol`/`expiry` change: call `/option-chain` and render a table with columns similar to the DataFrame produced in `start_optionchain` (strike, CE/PE LTP, OI, COI, bid/ask, volume). ATM row highlighted.
  - Summary panel: Spot/Future LTP, Max Pain, totals; IV/Greeks displayed if available.

## Data Flow
1. Backend logs in to Shoonya using `login.json` and starts websocket.
2. Instrument files load once via `LoadInstrument_token()`.
3. When the user selects a symbol/expiry, backend ensures all relevant option tokens are subscribed (reuse `subscribe_new_token` at `finvasia tool/Finvasia_Core_V3_002.py:516–521`).
4. Build chain from `live_data` and return JSON to the page.

## Dependencies
- Python: `fastapi`, `uvicorn`, `pandas`, `numpy`, `requests`, `pyotp`, `NorenRestApiPy`.
- Optional: `GetIVGreeks` module from the zip if available.

## Security
- Do not log credentials or TOTP; keep `login.json` out of version control.
- Handle token/session refresh with `api.set_session` if needed.

## Deliverables
- `login.json` created from `Login.txt`.
- `server/option_chain_service.py` and `server/main.py` (FastAPI app with endpoints).
- `web/index.html` (simple interactive page).

## Verification
- Start the backend, confirm websocket connects and `live_data` populates.
- Validate `/symbols`, `/expiries` for NIFTY and SENSEX reflect correct Tuesday/Thursday rules and only actual instrument expiries.
- Load an option chain for NIFTY and SENSEX and confirm table updates in real-time.

## Assumptions
- We will prefer a plain HTML page first (React can be added later if you want).
- Greeks are optional; we will add them if the `GetIVGreeks` module is retrievable from your zip.
- Holiday adjustments to expiries are out of scope; we use the day-of-week rules and instrument availability.
