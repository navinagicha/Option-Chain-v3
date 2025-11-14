## Objectives
- Use available market inputs (Spot/Future LTP, CE/PE LTP, bid/ask) correctly to compute IV and Greeks.
- Implement robust IV solver (Black–Scholes), analytic Greeks (Delta/Gamma/Theta/Vega, Rho), validation and error-handling.
- Preserve the finvasia tool’s Excel workflow and sheet outputs.

## Current Pipeline (Where to hook)
- Data build and ATM inputs: 1874–1916
- Greeks setup/calc: 1992–2051 (standard), 2729–2746 (Pro)
- Final output reindex: 1990, 2717
- LTP sources in live_data for CE/PE: 1717–1796, 2444–2531

## Implementation Plan
1. Inputs capture and mid-price
- For each strike row, compute `CallMid = mid(bp1, sp1)` and `PutMid = mid(bp1, sp1)` if both bid/ask exist; fallback to `CE_lp`/`PE_lp` if missing.
- For ATM seed, use CallMid/PutMid at `AtmStrike` if available; fallback to `CE_lp`/`PE_lp`.
- Confirm `SpotPrice` (NFO→NSE spot; BFO→BSE spot) and `FuturePrice` (derivative exchange) are non-null.

2. Black–Scholes helpers (module-level functions)
- `norm_cdf(x)`, `norm_pdf(x)`.
- `bs_price_call(S, K, r, q, σ, T)` and `bs_price_put(...)` using forward with dividends (`F=S·e^{(r−q)T}` or direct S,r,q).
- `bs_greeks(S, K, r, q, σ, T)` returning Delta/Gamma/Theta/Vega/Rho for call/put.

3. IV solver (robust)
- `implied_vol(price, S, K, r, q, T, is_call)` using Brent’s method on σ∈[σ_min, σ_max] (e.g. [1e-4, 5.0]).
- Use price=CallMid/PutMid; if mid missing, use LTP; reject negative/zero prices.
- If solver fails, return None; log minimal context.

4. Parameterization (exactly as tool)
- `ExpiryDateTime = dt(expiry.year, expiry.month, expiry.day, 0,0,0)`.
- `ExpiryType WEEKLY/MONTHLY` per existing flags (2001–2005).
- `FromDateTime = now`; for NFO after 15:30 set to today 15:30 (2008–2009).
- Rates: infer forward from `FuturePrice`:
  - `F = FuturePrice`; set `r−q = ln(F/S)/T`. Choose `r` from a short-rate estimate (e.g., 6% pa), derive `q = r − ln(F/S)/T`. If `S,F,T` invalid, set `r=0.06`, `q=0`.

5. Row-wise compute
- For each strike:
  - Compute `T` (year fraction; use calendar days as in DayCountType.CALENDARDAYS).
  - Solve `CE_IV` from call price; `PE_IV` from put price.
  - Compute Greeks using `bs_greeks` at the corresponding IV.
- For ATM row, ensure CE/PE seed prices and show non-null IV and Greeks.

6. Edge handling
- If `S<=0`, `F<=0`, `T<=1e-6`, or price <= 0 → skip IV/Greeks (set None) and continue.
- Clamp σ output to [0.01, 3.0].
- Use mid-prices preferentially; if bid>ask anomaly, fallback to LTP.

7. Validation and ranges
- Assert `IV ∈ [0, 300%]`; `Delta ∈ [-1,1]`; `Gamma ≥ 0`; `Vega ≥ 0`; Theta typically ≤ 0 for calls near ATM (flag if opposite).
- Log anomalies to Excel status cells (e.g., oci.range("F5")/Option_Chain_Output) minimally.

8. Output mapping (unchanged)
- Keep Pro reindex order (1990, 2717) and sheet writes as-is.
- Roundings: CE/PE `Delta/Theta` 2 dp; `Gamma/Rho` 4 dp; IV 2 dp (matching 2032–2051).

9. Error handling
- Wrap solver and Greeks in try/except; continue on failure and mark values as None; set a brief message.

10. Documentation
- Add code comments above helper functions and in calculation blocks explaining formulas, assumptions (forward-based carry, rates/dividends), edge guards, and rounding rules.

## Test Cases
- Live NFO/NIFTY (nearest Tuesday): ATM IV non-null; Delta≈±0.5; Gamma/Vega positive; Theta negative; compare to NSE chain.
- Near-expiry (T<1 day): stable outputs with clamped T; avoid IV blow-ups.
- Missing bid/ask: uses LTP fallback; if prices invalid, IV is None.
- Deep ITM/OTM: IV solvable; Greeks behave per BS (Delta→1/0, Vega small).

## Compatibility
- Preserves Excel sheets and Option_Chain_* logic.
- Only adds helper functions and replaces IV/Greeks block; no change to data acquisition or threading.

## References
- Hull, “Options, Futures and Other Derivatives” (Black–Scholes Greeks).
- Brent’s method for IV.
- Using forward price for carry (r−q).