## Goals
- Consolidate all runtime backend code under `backend/`
- Consolidate all frontend/UI assets under `frontend/`
- Move Finvasia tool, legacy scripts, and tests under `Reference/`
- Update imports, paths, and scripts to match the new structure

## Target Structure
```
Option Chain v3/
├─ backend/
│  ├─ api/main.py
│  ├─ core/
│  │  ├─ option_chain_service.py
│  │  └─ greeks_calculator.py
│  ├─ requirements.txt
│  ├─ Dockerfile
│  └─ main.py
├─ frontend/
│  ├─ public/
│  │  ├─ index.html
│  │  ├─ scripts/app.js
│  │  └─ styles/main.css
│  ├─ Dockerfile
│  ├─ nginx.conf
│  └─ package.json
├─ Reference/
│  ├─ finvasia tool/** (entire folder)
│  ├─ option_chain_analysis-master/**
│  ├─ EnhancedGreeksCalculator.py
│  ├─ GetIVGreeks.py
│  ├─ Finvasia_Integration_Code.py
│  ├─ test_enhanced_greeks.py
│  ├─ test_frontend_integration.py
│  ├─ test_greeks.py
│  ├─ final_validation_test.py
│  └─ fixed_final_validation_test.py
├─ docker-compose.yml (updated to new paths)
└─ README.md (optional)
```

## Move/Consolidation Plan
### Backend
- Move `server/backend/**` to top-level `backend/**`
- Move `server/main.py`, `server/greeks_calculator.py`, `server/option_chain_service.py` into `backend/core/` if not duplicates
- Ensure `backend/api/main.py` imports `core.option_chain_service`
- Keep `backend/main.py` starting the app (`uvicorn api.main:app`)

### Frontend
- Merge `web/index.html` into `frontend/public/index.html` (keep the CE/PE interpretation headers)
- Consolidate `server/frontend/public/**` into `frontend/public/**`
- Keep `frontend/Dockerfile`, `nginx.conf`, `package.json`

### Reference
- Move `finvasia tool/**` entire folder to `Reference/`
- Move root legacy and tests:
  - `EnhancedGreeksCalculator.py`, `GetIVGreeks.py`, `Finvasia_Integration_Code.py`
  - `final_validation_test.py`, `fixed_final_validation_test.py`, `test_*`
  - `option_chain_analysis-master/**` (nested in finvasia tool) under `Reference/option_chain_analysis-master/**`

## Path & Code Updates
- Update any relative imports in `backend/api/main.py` to `from core.option_chain_service import app`
- Remove duplicate files under `server/` after consolidation
- Update frontend fetch base if needed (`/api/...` continues to proxy to backend)
- Update `docker-compose.yml` build contexts to `./backend` and `./frontend`

## Verification
- Start backend locally and hit `GET /api/option-chain` to ensure service loads
- Open frontend and verify:
  - CE Interpretation and PE Interpretation headers present
  - Interpretation labels use corrected truth table
- Confirm no broken imports or 404s

## Notes
- No secrets touched; environment variables remain external
- Only runtime code stays in backend/frontend; all reference/legacy content moved to `Reference/`

## Next Steps
- Proceed with moves, update imports and docker-compose paths
- Run local verification and share a short checklist with screenshots