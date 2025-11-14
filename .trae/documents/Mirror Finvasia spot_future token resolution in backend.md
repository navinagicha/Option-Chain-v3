## Code References
- Spot/future LTP fetching (standard chain):
  - d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:1690–1701
    - Uses `GetToken('NSE', input_symbol)` for spot when `Exchange == 'NFO'` and `GetToken('BSE', input_symbol)` for spot when `Exchange == 'BFO'`
    - Fetches spot via `api.get_quotes('NSE'|'BSE', Spot_Token)` and future via `api.get_quotes(Exchange, Fut_Token)`
- Spot/future LTP fetching (Pro chain):
  - d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:2418–2427
- Index constants used by `GetToken` for spot resolution:
  - d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:111–112 (`IndexList`, `Token_list`)
- Token resolver:
  - d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:2115–2169 (`GetToken`)

## Problem Recap
- `/api/option-chain?exchange=NFO&symbol=NIFTY&expiry=2025-11-18&limitStrikes=50` returns `Spot_LTP: null` and `Future_LTP` resembling SENSEX levels, indicating incorrect token selection and/or exchange mismatch.

## Backend Alignment Plan
1. Implement index-aware spot token resolution:
   - If `symbol ∈ IndexList` and `exchange == 'NFO'`, set `spot_exchange = 'NSE'` and `spot_token = Token_list[symbol]`
   - If `symbol ∈ IndexList` and `exchange == 'BFO'`, set `spot_exchange = 'BSE'` and `spot_token = Token_list[symbol]`
   - Otherwise, resolve spot token via instrument caches (`df_ins_NSE/df_ins_BSE`) by `Symbol`.
2. Implement future token selection:
   - Filter `df_ins_NFO` (for `NFO`) or `df_ins_BFO` (for `BFO`) with `Symbol == symbol` and `Instrument ∈ {'FUTIDX','FUTSTK'}`
   - Prefer token whose `Expiry` month equals selected `expiry.month`; otherwise pick nearest upcoming expiry (sort by `Expiry` ascending and choose first ≥ today)
   - Fetch future LTP via `api.get_quotes(Exchange, Fut_Token)` where `Exchange ∈ {'NFO','BFO'}`
3. Quotes fetching:
   - Spot: `api.get_quotes(spot_exchange, spot_token)` and convert safely to float
   - Future: `api.get_quotes(exchange, fut_token)` and convert safely to float
4. Fallbacks and validation:
   - If instrument caches not loaded, fallback to `api.searchscrip(exchange, searchtext=symbol)`
   - Ensure we don’t mix exchanges (e.g., don’t fetch NFO quotes for spot); add minimal debug logs (symbol, chosen exchange, token id) without sensitive data

## Testing Steps
- NFO/NIFTY with nearest weekly Tuesday:
  - Validate `Spot_LTP` is non-null and matches NIFTY spot; `Future_LTP` aligns with NIFTY futures
- BFO/SENSEX:
  - Validate spot/future reflect SENSEX values
- Non-index symbol (e.g., `RELIANCE`):
  - Validate spot via NSE cache and future via NFO cache

## Notes
- This mirrors Finvasia’s use of `GetToken` and index token maps to avoid search mismatches
- Greeks computation and Pro reindex remain as implemented; fixing spot/future inputs improves Greeks accuracy