## Problem
- Spot shows as '-' because spot token resolution fails.
- Future price (e.g., 70071.2) doesn’t match selected symbol, indicating incorrect future token mapping.

## Root Causes
- Backend currently loads only `NFO`/`BFO` instruments; does not load `NSE`/`BSE` caches, so spot lookup degrades to a generic search and can fail or mismatch.
- The Finvasia implementation uses index token maps and instrument caches for precise token resolution:
  - Index token list: `finvasia tool/Finvasia_Core_V3_002.py:111–112` (`IndexList`, `Token_list`)
  - Token resolver: `GetToken` at `finvasia tool/Finvasia_Core_V3_002.py:2115–2169`

## Changes
1. Load `NSE` and `BSE` instrument caches in backend alongside `NFO/BFO` (mirror `LoadInstrument_token` logic at `1330–1441`).
2. Spot token resolution:
   - If symbol ∈ `IndexList`, use `Token_list` to get spot token for the respective spot exchange (NSE for NFO, BSE for BFO), matching `GetToken` behavior at `2123–2135`.
   - Otherwise, get token from `df_ins_NSE/df_ins_BSE` by `Symbol`.
3. Future token resolution:
   - Use `df_ins_NFO/df_ins_BFO` filtered by `Instrument ∈ {FUTIDX, FUTSTK}` and `Symbol == selected` and pick nearest expiry (as in `GetToken` `2142–2152`).
4. Quote exchanges:
   - Spot quotes: `api.get_quotes('NSE'|'BSE', spot_token)` (matching `1691–1699`, `2419–2427`).
   - Future quotes: `api.get_quotes('NFO'|'BFO', fut_token)`.
5. Fallbacks:
   - If caches fail, fallback to `api.searchscrip` with correct exchange.
   - Log minimal error context without credentials.

## Validation
- Default: `NFO/NIFTY` shows Spot != '-' and reasonable value; Future matches NIFTY futures.
- `BFO/SENSEX` shows Spot and Future values consistent with SENSEX.

## References for Implementation
- Index constants: `finvasia tool/Finvasia_Core_V3_002.py:111–112`
- Token resolver logic: `finvasia tool/Finvasia_Core_V3_002.py:2115–2169`
- Quotes pattern in option-chain: `finvasia tool/Finvasia_Core_V3_002.py:1691–1701`, `2419–2427`

## Notes
- This fix aligns spot/future resolution with the Finvasia tool, preventing mismatches and ensuring the UI displays correct Spot and Future prices.