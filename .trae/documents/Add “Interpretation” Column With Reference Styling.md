## Reference Review
- Source for styling/logic: `finvasia tool/option_chain_analysis-master/option_chain_analysis-master/public/index.html`
- Uses Bootstrap classes and conditional coloring to render two “Interpretation” columns (CE and PE) based on price change and change-in-OI (lines 49–88). Mapping:
  - If price <= 0 and change-in-OI <= 0 → “Long Liquidation”
  - If price <= 0 and change-in-OI > 0 → “Short Buildup”
  - If price > 0 and change-in-OI > 0 → “Short Covering”
  - If price > 0 and change-in-OI <= 0 → “Long Buildup”
- Visual cues: green/up for positive trend, red/down for negative, applied via `text-success bg-success` vs `text-danger bg-danger` with arrow icons.

## Target Table (Current UI)
- Table lives in `web/index.html` (headers at lines 44–74; rows constructed in `loadChain()` lines ~161–234).
- Available fields for logic: `CE_pc`, `CE_coi`, `PE_pc`, `PE_coi` along with LTP/strike and other metrics provided by backend (`server/option_chain_service.py`).

## Implementation Steps
1. Add table header
- Insert a single new header cell `Interpretation` between CE and `Strike` columns (after `CE_sq1`), to keep layout balanced.
- Header styling matches existing (`th { background: #f3f3f3; font-weight: 600; }`).

2. Compute interpretation values (frontend JS)
- Implement helpers in `web/index.html`:
  - `computeInterpretationCE(r)` and `computeInterpretationPE(r)` reading `r.CE_pc`/`r.CE_coi` and `r.PE_pc`/`r.PE_coi`.
  - Map to the four labels using the exact logic from the reference implementation.
  - Derive `trend` booleans consistent with reference:
    - CE: trendUp when label ∈ {Long Liquidation, Short Buildup}
    - PE: trendUp when label ∈ {Long Buildup, Short Covering}

3. Render cell with conditional coloring
- Add lightweight CSS classes to mimic Bootstrap visuals without adding a dependency:
  - `.interp-up { color:#155724; background:#d4edda; }` (green)
  - `.interp-down { color:#721c24; background:#f8d7da; }` (red)
- Use Unicode arrows `↑` / `↓` for icons to avoid external libraries.
- Update row template in `loadChain()` to include:
  - `CE Interpretation` cell before `Strike`, using `computeInterpretationCE(r)` and `trendUp` to select class and arrow.

4. Alignment and responsiveness
- Ensure the new cell uses the same `td` styles (`padding`, `text-align`) to maintain alignment.
- Add minimal width handling:
  - `.interpretation { white-space: nowrap; }`
  - Let table remain `width: 100%` with auto layout to adapt to content.

5. Optional parity with reference (on request)
- If strict parity is required, load Bootstrap 3 CSS and use `text-success bg-success` / `text-danger bg-danger` and `glyphicon` icons exactly like the reference.
- Otherwise, default to the lightweight, dependency-free replica styles.

## Verification Plan
- Visual consistency: Compare our new “Interpretation” cell colors/labels/arrows with `option_chain_analysis-master/public/index.html` behavior.
- Responsiveness: Resize to mobile/tablet/desktop widths; confirm row alignment and column width adaptation without overflow.
- Conditional formatting rules: Manually validate the 4 cases by inspecting rows where `CE_pc` and `CE_coi` (and `PE_pc`/`PE_coi` if a PE Interpretation is later added) differ in sign.
- Data display/alignment: Confirm header matches style, cell alignment is right/center as appropriate, and ATM row highlighting remains intact.

## Notes
- No backend changes required; all data is already available in `option_chain_service.py`.
- Scope currently adds one “Interpretation” column (CE side). If you prefer symmetrical columns (CE and PE) exactly like the reference, I can include a matching PE “Interpretation” column on the right in the same pass.