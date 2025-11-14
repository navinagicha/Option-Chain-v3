## Summary
- Correct the interpretation label mapping so Price/OI combinations yield the same labels for CE and PE, matching your reference tables.
- Keep CE vs PE color semantics different (bullish/bearish) while labels remain identical.
- Verify with the specific case: 26000 PUT, Price ↑, OI ↓ must show Short Covering.

## Findings
- Current label function maps Price ↑ + OI ↑ to Short Covering, which is incorrect; it should be Long Buildup.
- Backend computes labels with the same incorrect mapping, so both frontend and API can produce wrong labels.
- PE rendering in the UI adjusts colors, but labels remain wrong because the mapping is wrong.

## Changes (Precise)
### Frontend (src/index.html)
- Replace computeInterpretationLabel with correct mapping:
```javascript
function computeInterpretationLabel(pc, coi) {
  const priceUp = typeof pc === 'number' ? pc > 0 : (parseFloat(pc) || 0) > 0;
  const oiUp = typeof coi === 'number' ? coi > 0 : (parseFloat(coi) || 0) > 0;
  if (priceUp && oiUp) return 'Long Buildup';
  if (priceUp && !oiUp) return 'Short Covering';
  if (!priceUp && oiUp) return 'Short Buildup';
  return 'Long Liquidation';
}
```
- Keep CE vs PE color classes distinct:
  - CE up: labels ['Long Buildup','Short Covering'] → green; ['Short Buildup','Long Liquidation'] → red
  - PE up: labels ['Short Buildup','Long Liquidation'] → green; ['Long Buildup','Short Covering'] → red

### Backend (backend/core/option_chain_service.py)
- Fix compute_interpretation to the same truth table:
```python
def compute_interpretation(price_change, oi_change):
    price_up = float(price_change or 0) > 0
    oi_up = float(oi_change or 0) > 0
    if price_up and oi_up:
        return 'Long Buildup'
    if price_up and not oi_up:
        return 'Short Covering'
    if (not price_up) and oi_up:
        return 'Short Buildup'
    return 'Long Liquidation'
```
- Ensure response includes `CE_interpretation` and `PE_interpretation` and UI consumes those.

## Verification
- Unit-test mapping with assertions (conceptual):
  - CE: (↑,↑) → Long Buildup; (↑,↓) → Short Covering; (↓,↑) → Short Buildup; (↓,↓) → Long Liquidation
  - PE: Labels identical to CE for the same Price/OI signs; color semantics differ in UI
- Specific case: 26000 PUT, Price ↑, OI ↓ → label Short Covering, colored as bearish for PE.

## Rollout
- Update frontend and backend mapping functions.
- Restart backend and refresh frontend.
- Spot-check live strikes for both CE and PE to ensure labels align with the table.

## Notes
- Labels are identical for CE and PE for the same Price/OI signs; only the meaning/color differs for PE.
- This ensures consistency and matches your summary tables exactly.
