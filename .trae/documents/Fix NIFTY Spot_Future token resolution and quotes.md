## Observed Issue
- API response for `/api/option-chain?exchange=NFO&symbol=NIFTY&expiry=2025-11-18&limitStrikes=50` shows `Spot_LTP: null` and `Future_LTP: 70071.2`, which looks like SENSEX levels, not NIFTY.

## Likely Causes
- Spot token resolution uses a generic search and fails for index symbols.
- Future token selection does not filter correctly by instrument/exchange or chosen expiry month; may be picking the wrong token.

## References in Finvasia Code
- Index constants: `IndexList` and `Token_list` in finvasia tool/Finvasia_Core_V3_002.py:111–112
- Token resolver: `GetToken` in finvasia tool/Finvasia_Core_V3_002.py:2115–2169
- Quotes for spot vs future in the chain: 1691–1701 (NFO/NSE), 2419–2427 (BFO/BSE)

## Backend Fix Plan
1. Index-aware spot token:
   - Add `IndexList = ["NIFTY", "BANKNIFTY", "FINNIFTY", "INDIAVIX", "MIDCPNIFTY", "SENSEX", "SENSEX50", "BANKEX"]` and `Token_list` as in Finvasia.
   - For `exchange == 'NFO'`: spot exchange is `NSE` and spot token gets from `Token_list['NIFTY']`.
   - For `exchange == 'BFO'`: spot exchange is `BSE` and spot token gets from `Token_list['SENSEX']`.
   - Fallback: if not index, use instrument caches (`df_ins_NSE/df_ins_BSE`) by symbol.
2. Future token selection:
   - Filter `df_ins_NFO` (for `NFO`) or `df_ins_BFO` (for `BFO`) to `Instrument ∈ {FUTIDX, FUTSTK}` and `Symbol == selected`.
   - Prefer the future whose `Expiry` month matches the selected expiry’s month; otherwise choose nearest upcoming expiry by date.
   - Ensure the `exchange` passed to `get_quotes` is the derivatives exchange (`NFO` or `BFO`).
3. Quotes fetching:
   - Spot: `api.get_quotes('NSE'|'BSE', spot_token)`.
   - Future: `api.get_quotes('NFO'|'BFO', fut_token)`.
   - Keep robust error handling; set values only when quotes are valid.
4. Instrument caches:
   - Keep NFO/BFO caches; optionally extend to load NSE/BSE instruments for non-index symbols later.

## Validation
- Call `/api/option-chain?exchange=NFO&symbol=NIFTY&expiry=<nearest Tuesday>` and verify `Spot_LTP` shows non-null NIFTY spot, `Future_LTP` ~ NIFTY futures levels (not SENSEX).
- Call the same for `BFO/SENSEX`, verify spot/future values match SENSEX.

## Notes
- This aligns token resolution with Finvasia’s `GetToken` logic and index token maps, eliminating mismatches. 