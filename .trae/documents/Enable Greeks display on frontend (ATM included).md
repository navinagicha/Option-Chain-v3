## Diagnosis
- Greeks show as '-' because backend returns `None` when prerequisites are missing: `GetIVGreeks` module not importable, `Spot_LTP` or `Future_LTP` is null, or ATM inputs not derived.
- ATM strike Greeks depend on correct `Spot_LTP`, `Future_LTP`, and CE/PE LTP at ATM. If any is missing or zero, Greeks won't be computed.
- Frontend must map to full Pro schema to display CE/PE Greeks and IV; any mis-mapping results in blanks.

## References
- Greeks calculation setup and assignment:
  - Standard: finvasia tool/Finvasia_Core_V3_002.py:1992–2051
  - Pro: finvasia tool/Finvasia_Core_V3_002.py:2729–2746
- ATM and inputs: 1874–1916
- Column order (reindex): 2717

## Backend Tasks
1. Ensure `GetIVGreeks` is importable:
   - Extract from the provided source (zip or tool) into a backend-accessible path (e.g., `server/vendor/GetIVGreeks.py`) and add it to `sys.path` at startup.
2. Fix prerequisites for Greeks:
   - Confirm `Spot_LTP` and `Future_LTP` resolution is correct (already fixed for NIFTY/SENSEX via index token maps and correct exchanges).
   - Determine `ExpiryDateType` per weekly/monthly rules, matching Finvasia (weekly for NIFTY Tuesdays; monthly for others).
   - Set `FromDateTime` with post-market handling for NFO (15:30 logic).
3. Compute Greeks per row:
   - Build `IvGreeks = CalcIvGreeks(SpotPrice, FuturePrice, AtmStrike, AtmStrikeCallPrice, AtmStrikePutPrice, ExpiryDateTime, ExpiryDateType, FromDateTime, tryMatchWith, dayCountType)`, then call `GetImpVolAndGreeks` for each row.
   - Assign CE/PE `Delta, Gamma, Theta, Vega, Rho` and IV (`CallIV/PutIV` for `NSE`, else `ImplVol`) with rounding identical to Finvasia.
4. Always reindex output to Pro list:
   - `['CE_Delta','CE_Gamma','CE_Theta','CE_Vega','CE_Rho','CE_oi','CE_coi','CE_v','CE_IV','CE_lp','CE_pc','CE_bq1','CE_bp1','CE_sp1','CE_sq1','strike','PE_bq1','PE_bp1','PE_sp1','PE_sq1','PE_pc','PE_lp','PE_IV','PE_v','PE_coi','PE_oi','PE_Rho','PE_Vega','PE_Theta','PE_Gamma','PE_Delta']`
   - Populate keys with `None` only when Greeks cannot be computed.

## Frontend Tasks
- Verify headers and row mapping align to the Pro schema. Fix any duplicate or mis-mapped fields so CE/PE Greeks and IV appear.
- Keep ATM highlight based on nearest `strike_diff` vs `Spot_LTP`.
- Show an info status if Greeks are unavailable (e.g., missing module or missing Spot/Future) to clarify blanks.

## Validation
- After login, select `NFO/NIFTY` nearest Tuesday expiry.
- Confirm `/api/option-chain` includes non-null Greeks and IV for ATM and surrounding strikes; UI shows numeric values.
- Cross-check with the Finvasia Excel tool outputs for consistency.

## Notes
- Lot-size normalization for OI/vol remains unchanged.
- Holiday adjustments for weekly expiries are out-of-scope; weekly detection relies on rules intersected with actual instrument expiries.