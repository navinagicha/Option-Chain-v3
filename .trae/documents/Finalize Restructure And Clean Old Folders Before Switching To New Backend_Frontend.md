## Objectives
- Finish consolidation so only `backend/`, `frontend/`, and `Reference/` remain in use
- Remove duplicate legacy folders (`server/`, `web/`) after verifying content migrated
- Update local run flow to use the new paths, and verify CE/PE interpretation headers and labels

## Changes To Apply
1. Stop legacy terminals
- Stop the old backend (`server/main.py`) and static web server (`web/`) that are still running

2. Backend cleanup and path checks
- Ensure `backend/api/main.py` imports `from core.option_chain_service import app`
- Confirm static mounting path (dev-only) points to `../frontend/public`
- Validate `backend/main.py` runs `uvicorn "api.main:app"` with correct host/port

3. Frontend consolidation
- Ensure `frontend/public/index.html` is the primary entry (with CE Interpretation and PE Interpretation headers)
- Confirm scripts and styles under `frontend/public/scripts` and `frontend/public/styles`
- Remove duplicate `web/` once verified

4. Reference archiving
- Keep all Finvasia tool items and tests under `Reference/` only
- Ensure no runtime imports depend on `Reference/`

5. Orchestration
- Root-level `docker-compose.yml` references `./backend` and `./frontend`
- Verify Dockerfiles and compose build contexts

## Verification Steps
- Start backend from `backend/`: `python main.py` (or `uvicorn api.main:app --host 127.0.0.1 --port 8000`)
- Start frontend from `frontend/`: `python -m http.server 8080 --directory public`
- Load UI and confirm:
  - CE/PE interpretation headers present
  - PUT case: Price ↑ and OI ↓ shows Short Covering
- Hit API: `GET /api/option-chain` with NFO/NIFTY to confirm data flow

## Deliverables
- Cleaned folder tree with only `backend/`, `frontend/`, `Reference/`, and root configs
- Verified UI behavior (CE/PE labels) and API endpoints
- Short run instructions in this chat (no new docs created)