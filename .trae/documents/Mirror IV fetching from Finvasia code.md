## References
- IV and Greeks calculation setup: d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:1992–2051 (standard), 2729–2746 (Pro)
- ATM inputs and summary data used to seed calculations: 1874–1916
- Expiry type selection and matching: 2001–2005
- Output reindex order including CE_IV/PE_IV: 2717

## Backend Changes
1. Import `GetIVGreeks` components:
   - `DayCountType, ExpType, TryMatchWith, CalcIvGreeks`
   - If module is not importable, vendor it into the backend path and add to `sys.path` on startup.
2. Build inputs exactly as Finvasia:
   - `SpotPrice = Spot_LTP` (resolved via spot token and correct exchange)
   - `FuturePrice = Future_LTP` (resolved via derivatives exchange token)
   - `AtmStrike` = closest strike to `SpotPrice`
   - `AtmStrikeCallPrice, AtmStrikePutPrice` = CE/PE LTP at `AtmStrike`
   - `ExpiryDateTime` = midnight of selected expiry
   - `ExpiryDateType` = WEEKLY/MONTHLY (match weekly rules and instrument intersection)
   - `FromDateTime` = now; if NFO and `time > 15:30`, set to today 15:30
   - `tryMatchWith` = `NSE` or `SENSIBULL` (configurable), `dayCountType` = `CALENDARDAYS`
3. Compute IV per row using Finvasia mapping:
   - `IvGreeks = CalcIvGreeks(...)`
   - For each row: `Greeks = IvGreeks.GetImpVolAndGreeks(StrikePrice, StrikeCallPrice, StrikePutPrice)`
   - Set `CE_IV` and `PE_IV`:
     - If `GreekMatch == 'NSE'`: `CE_IV = round(Greeks['CallIV'], 2)`, `PE_IV = round(Greeks['PutIV'], 2)`
     - Else: `CE_IV = PE_IV = round(Greeks['ImplVol'], 2)`
   - Also assign CE/PE Greeks (Delta/Gamma/Theta/Vega/Rho) with Finvasia rounding (2 or 4 decimals).
4. Edge handling (to make IV robust):
   - If CE/PE LTP at ATM is zero or missing, use mid of bid/ask when available; otherwise skip IV/Greeks for that row.
   - Clamp tiny T and enforce reasonable σ bounds if solver returns extreme values.
5. Ensure final output reindexes to Pro order:
   - Include `CE_IV` and `PE_IV` keys in exact reindex list.

## Frontend
- Confirm headers and row mapping include `CE_IV` and `PE_IV` keys and show numeric values (not `-`).
- Keep ATM highlight based on nearest strike to Spot.

## Validation
- NFO/NIFTY nearest Tuesday: verify `CE_IV`/`PE_IV` are present and consistent with the Finvasia Excel tool for ATM and neighboring strikes.
- Near-expiry scenario: confirm IV and Greeks behave reasonably and do not blow up; if data is insufficient, rows show `-`.

## Notes
- This mirrors the exact IV selection logic from Finvasia (CallIV/PutIV for `NSE`, ImplVol otherwise), ensuring consistent outputs with the reference implementation.