## References in Code
- Pro reindex order: finvasia tool/Finvasia_Core_V3_002.py:2717
- Greeks setup and computation:
  - Standard chain: finvasia tool/Finvasia_Core_V3_002.py:1992–2051
  - Pro chain: finvasia tool/Finvasia_Core_V3_002.py:2729–2746
- ATM and summary inputs: finvasia tool/Finvasia_Core_V3_002.py:1874–1916

## What To Mirror
- Use `CalcIvGreeks` from `GetIVGreeks` with parameters:
  - `SpotPrice`, `FuturePrice`, `AtmStrike`, `AtmStrikeCallPrice`, `AtmStrikePutPrice`
  - `ExpiryDateTime` at 00:00
  - `ExpiryDateType`: `ExpType.WEEKLY` or `ExpType.MONTHLY`
  - `FromDateTime`: now, with after-market adjustment for NFO per 2008–2009
  - `tryMatchWith`: `TryMatchWith.NSE` or `SENSIBULL` per 2012–2016
  - `dayCountType`: `DayCountType.CALENDARDAYS` per 2017
- For each row call `IvGreeks.GetImpVolAndGreeks(StrikePrice, StrikeCallPrice, StrikePutPrice)` and assign:
  - CE: `Delta`, `Gamma`, `Theta`, `Vega`, `Rho`, `IV` (NSE or ImplVol per 2045–2051)
  - PE: `Delta`, `Gamma`, `Theta`, `Vega`, `Rho`, `IV` (NSE or ImplVol)

## Backend Integration Steps
1. Import `GetIVGreeks` types and class; handle fallback if module is missing.
2. Compute inputs exactly as in Finvasia code:
   - `SpotPrice` from spot token LTP, `FuturePrice` from future token LTP.
   - `AtmStrike` from nearest `strike_diff` (1874–1883, 1890–1891).
   - `ExpiryDateTime`: build from selected `expiry`. Map to `ExpType.WEEKLY/MONTHLY` by checking if `expiry` belongs to weekly list for the symbol/exchange; otherwise monthly.
   - `FromDateTime` and after-market correction for NFO (2008–2009).
   - `tryMatchWith`: default to `NSE`; optionally support a `GreekMatch` param.
   - `dayCountType`: `CALENDARDAYS`.
3. Loop through the DataFrame rows and assign CE/PE Greeks + IV with the same rounding (`round(…,2 or 4)` split as in 2032–2043, 2045–2051).
4. Ensure final DataFrame reindexes to exact Pro order (2717) and includes all fields, even if Greeks module unavailable (set to `None`).

## Frontend Alignment
- Show all columns in the table in the same order to match the backend JSON.
- Display `-` for missing Greeks/IV when module is not present.

## Verification
- For `NFO/NIFTY` nearest weekly Tuesday: confirm CE/PE Greeks and IV match the computation from the Finvasia tool when live data is available; ATM row highlighted; reindex order preserved.

## Notes
- Lot-size normalization for OI and volume remains unchanged.
- Holiday shifts are handled by intersecting computed dates with instrument expiries as already implemented.
