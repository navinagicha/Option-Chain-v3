## Goal
Ensure the option chain dataset we return (and render) contains exactly the same columns and ordering as used in `start_optionchain_Pro()` reindex:
`['CE_Delta','CE_Gamma','CE_Theta','CE_Vega','CE_Rho','CE_oi','CE_coi','CE_v','CE_IV','CE_lp','CE_pc','CE_bq1','CE_bp1','CE_sp1','CE_sq1','strike','PE_bq1','PE_bp1','PE_sp1','PE_sq1','PE_pc','PE_lp','PE_IV','PE_v','PE_coi','PE_oi','PE_Rho','PE_Vega','PE_Theta','PE_Gamma','PE_Delta']` (Finvasia_Core_V3_002.py:2717).

## References
- Pro reindex ordering: `finvasia tool/Finvasia_Core_V3_002.py:2717` and standard: `finvasia tool/Finvasia_Core_V3_002.py:1990`.
- Greeks computation flow: `finvasia tool/Finvasia_Core_V3_002.py:1992–2051` and `2729–2746` (uses `CalcIvGreeks`, `ExpType`, `TryMatchWith`, `DayCountType`).

## Backend Updates
1. Extend `/api/option-chain` to include all required columns for both CE and PE, preserving exact order.
2. Values:
   - Existing fields already available from websocket: `CE/PE_lp`, `CE/PE_pc`, `CE/PE_bq1`, `CE/PE_bp1`, `CE/PE_sp1`, `CE/PE_sq1`, `CE/PE_oi`, `CE/PE_poi`, `CE/PE_coi`, `CE/PE_v`, and `strike`.
   - New fields to add:
     - `CE_IV`, `PE_IV`: compute if `GetIVGreeks` is available; otherwise set `None`.
     - `CE_Delta`, `CE_Gamma`, `CE_Theta`, `CE_Vega`, `CE_Rho` and `PE_*`: compute via `CalcIvGreeks` if module is accessible; otherwise set `None`.
3. Greeks calculation integration:
   - Attempt to import `GetIVGreeks` (as shown at `Finvasia_Core_V3_002.py:86`).
   - If import works, replicate setup used in `start_optionchain` (`SpotPrice`, `FuturePrice`, `AtmStrike`, `ExpiryDateTime`, `ExpiryType`, `FromDateTime`, `TryMatchWith`, `DayCountType`) and iterate rows to fill Greeks/IV (matching `1992–2051`).
   - If not available, keep placeholders but still include keys to match schema.
4. Final response formatting:
   - Build a DataFrame and `reindex` with the exact list and order.
   - Return JSON objects with the same key names (matching the reindex list) to guarantee format compatibility.

## Frontend Updates
- Update table headers and row rendering to include the full column set.
- Keep ATM highlight and summary panel as-is; showing IV/Greeks when available.

## Verification
- Call `/api/option-chain` for `NFO`/`NIFTY` nearest Tuesday expiry and verify the JSON contains all required columns in order.
- Confirm UI renders the added columns with values or placeholders.

## Notes
- We will not change how OI/volume normalization by lot size works; we will continue to divide by lot size as in existing logic.
- If holidays affect weekly day-of-week expiries, the endpoint intersects with actual instrument expiries, so only valid expiries are returned.

## Next
After approval, I will implement:
- Backend changes to compute and populate missing fields, reindex, and return aligned JSON.
- UI changes to render the full set of columns (and keep defaults when Greeks/IV are unavailable).