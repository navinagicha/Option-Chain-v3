## Diagnosis
- Greeks are not visible because backend returns `None` for Greeks/IV when `GetIVGreeks` is unavailable. UI renders `-` for nulls, so columns appear but values are missing.
- Finvasia code computes Greeks using `CalcIvGreeks` (GetIVGreeks) with specific inputs and rounding: finvasia tool/Finvasia_Core_V3_002.py:1992–2051 and 2729–2746.

## References
- Greeks setup and computation:
  - Standard: finvasia tool/Finvasia_Core_V3_002.py:1992–2051
  - Pro: finvasia tool/Finvasia_Core_V3_002.py:2729–2746
- ATM and summary inputs: 1874–1916
- Reindex order: 2717

## Backend Work
1. Make `GetIVGreeks` importable:
   - Extract module from `Version_v3 with python source code.zip` or `finvasia tool` to a Python path (e.g., `server/vendor/GetIVGreeks.py`) and add to import path.
2. Mirror Finvasia parameterization:
   - `SpotPrice` from spot token LTP; `FuturePrice` from future LTP.
   - `AtmStrike` = nearest strike to spot; `AtmStrikeCallPrice` and `AtmStrikePutPrice` from ATM row.
   - `ExpiryDateTime` at 00:00; `ExpiryDateType` WEEKLY/MONTHLY by checking if selected expiry is in weekly set for the symbol/exchange.
   - `FromDateTime` = now; for NFO after 15:30, set to `(today, 15:30)` per 2008–2009.
   - `tryMatchWith` default `NSE` (configurable later); `dayCountType` `CALENDARDAYS`.
3. Compute Greeks/IV per row:
   - Call `GetImpVolAndGreeks(StrikePrice, StrikeCallPrice, StrikePutPrice)`.
   - Assign CE/PE `Delta`, `Gamma`, `Theta`, `Vega`, `Rho` and `IV` (use `CallIV/PutIV` for `NSE`; `ImplVol` otherwise) with rounding identical to Finvasia (2 or 4 decimals).
4. Keep exact reindex:
   - Ensure final DataFrame has all Pro columns in the order at 2717; fill missing keys with `None` only if calculation truly unavailable.

## Frontend Work
- Update table headers and row mapping to render the full Pro column set (already added). Fix minor header duplication (`PE Sp1` shown twice) and ensure CE/PE bid/ask/sq1 columns map correctly.

## Validation
- Login, choose NFO → NIFTY nearest weekly Tuesday expiry.
- Confirm `/api/option-chain` returns non-null `CE_*` and `PE_*` Greeks/IV values.
- UI shows numeric values (not `-`) and ATM row highlighted.

## Deliverables
- Vendor `GetIVGreeks` module into backend.
- Greeks computation implemented with exact Finvasia parameterization and rounding.
- Frontend column mapping fixed for the full Pro schema.

## Notes
- If live feed doesn’t have reliable ATM LTP initially, temporarily defer Greeks computation until sufficient data arrives.
- We keep lot-size normalization exactly as in Finvasia code for OI and volume.