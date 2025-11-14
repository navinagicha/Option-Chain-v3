## Code References
- Setup and Greeks calculations:
  - Standard chain Greeks: d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:1992–2051
  - Pro chain Greeks: d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:2729–2746
- ATM and summary inputs used for Greeks:
  - d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:1874–1916
- Final column order (reindex):
  - d:\2 Stock\Backtesting\V2\Option Chain v3\finvasia tool\Finvasia_Core_V3_002.py:2717

## Implementation Plan
1. Import `GetIVGreeks` in backend and mirror parameters exactly:
  - `CalcIvGreeks(SpotPrice, FuturePrice, AtmStrike, AtmStrikeCallPrice, AtmStrikePutPrice, ExpiryDateTime, ExpiryDateType, FromDateTime, tryMatchWith, dayCountType)`
  - `ExpiryDateTime`: midnight of the selected expiry
  - `ExpiryDateType`: WEEKLY or MONTHLY determined by whether the selected expiry belongs to the weekly set for the symbol/exchange (using our `/expiries` computation intersected with instrument expiries)
  - `FromDateTime`: `now`; for NFO after 15:30, set to `today 15:30` (as in 2008–2009)
  - `tryMatchWith`: default `NSE`, configurable via query param `greekMatch` (`NSE|SENSIBULL`)
  - `dayCountType`: `CALENDARDAYS`
2. Compute ATM inputs:
  - `AtmStrike` = nearest strike to `SpotPrice` using `strike_diff` (per 1874–1883)
  - `AtmStrikeCallPrice` and `AtmStrikePutPrice` = CE/PE LTP at `AtmStrike` (per 1889–1891)
3. Per-row Greeks and IV:
  - Call `IvGreeks.GetImpVolAndGreeks(StrikePrice, StrikeCallPrice, StrikePutPrice)` for each row
  - Assign CE: `Delta`, `Gamma`, `Theta`, `Vega`, `Rho`; PE: corresponding values
  - IV: if `GreekMatch == 'NSE'`, use `CallIV/PutIV`; else use `ImplVol` for both (per 2045–2051)
  - Rounding: CE/PE `Delta/Theta` to 2 decimals; `Gamma/Rho` to 4; IV to 2 (mirror Finvasia)
4. Ensure final DataFrame reindexes to Pro order:
  - `['CE_Delta','CE_Gamma','CE_Theta','CE_Vega','CE_Rho','CE_oi','CE_coi','CE_v','CE_IV','CE_lp','CE_pc','CE_bq1','CE_bp1','CE_sp1','CE_sq1','strike','PE_bq1','PE_bp1','PE_sp1','PE_sq1','PE_pc','PE_lp','PE_IV','PE_v','PE_coi','PE_oi','PE_Rho','PE_Vega','PE_Theta','PE_Gamma','PE_Delta']`
  - Include all keys even when Greeks module is missing (set to `None`), so format is consistent
5. Frontend alignment:
  - Table headers and row rendering already list the Pro schema; confirm mapping and show numeric values rather than `-` once Greeks are computed

## Validation
- Use `NFO/NIFTY` nearest weekly Tuesday expiry: verify CE/PE Greeks and IV are non-null and consistent with the Finvasia Excel tool outputs
- Confirm ATM row highlighted and summary unaffected

## Notes
- Lot-size normalization for OI/volume remains unchanged
- Weekly/monthly detection uses day-of-week rules intersected with actual instruments; holiday adjustments are out-of-scope