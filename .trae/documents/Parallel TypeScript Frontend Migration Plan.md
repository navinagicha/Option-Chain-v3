## Goals
- Create a new isolated project `web/frontend-ts` to host the parallel TypeScript frontend.
- Keep existing `web/frontend/public` unchanged and fully operational.
- Provide strict typing, identical UI/UX and behavior, and comprehensive documentation/testing.

## Folder Structure
- Root: `web/frontend-ts`
  - `src/` — TypeScript sources (vanilla TS first; optional React support available)
  - `docs/` — migration docs, ADRs, architecture diagrams
  - `assets/` — images, fonts, icons (copied or referenced relatively)
  - `tests/` — unit and integration tests
  - `config/` — tooling configs (Vite/Jest/ESLint/Prettier)
  - `public/` — exact duplicate of current HTML/CSS (no edits), loads `./dist/main.js`
  - `public/dist/` — compiled JS output from TS

## Initialization
- Initialize package: `npm init -y` in `web/frontend-ts`.
- Add config files:
  - `.gitignore` — node_modules, dist, coverage, temp files
  - `README.md` — overview, setup, dev/CI usage
  - `tsconfig.json` — `strict: true`, `outDir: public/dist`, `rootDir: src`, `lib: ["dom", "es2020"]`, `target: es2017`, `module: es6`
  - `.eslintrc` — `@typescript-eslint` rules
  - `.prettierrc` — formatting rules
- Duplicate HTML/CSS:
  - Copy `web/frontend/public/index.html` → `web/frontend-ts/public/index.html`
  - Copy `styles/` as-is → `web/frontend-ts/public/styles/`

## Dependencies
- Core:
  - `typescript`, `react`, `react-dom` (available but not required for parity phase)
- Dev:
  - `@types/react`, `@types/react-dom`
  - `eslint`, `@typescript-eslint/parser`, `@typescript-eslint/eslint-plugin`, `prettier`, `eslint-config-prettier`
  - Testing: choose `vitest` + `@testing-library/dom` (lightweight), or `jest` if preferred
  - Optional: `vite` for dev server and build (or use `tsc` only)

## Build & Serve
- Option A (no bundler):
  - Scripts: `build: tsc -p .`, `watch: tsc -w`, `serve: python -m http.server 8081 --directory public`
- Option B (Vite):
  - `vite` config in `config/vite.config.ts` with `root: .` and `publicDir: public`.
  - Scripts: `dev: vite`, `build: vite build`, `preview: vite preview --port 8081`.
- Preserve API base `http://127.0.0.1:8000` and all endpoint contracts.

## Source Layout & Migration
- `src/types/` — DTOs for `symbols`, `expiries`, `option-chain`, `login`, `status`.
- `src/services/api.ts` — typed client mirroring existing endpoints and retry/timeout behavior.
- `src/utils/formatters.ts` — port formatting helpers.
- `src/components/OptionChainApp.ts` — DOM rendering with identical structure and event handlers.
- `src/scripts/app.ts` — bootstrap to wire UI to services; output `public/dist/main.js`.

## Path Configuration
- `tsconfig.json`:
  - `baseUrl: "."`
  - `paths` (if needed): `{ "@types/*": ["src/types/*"], "@services/*": ["src/services/*"], "@utils/*": ["src/utils/*"], "@components/*": ["src/components/*"] }`
- Ensure all imports use project‑root‑relative paths; HTML references remain relative within `public`.
- If using Vite/Webpack, configure module resolution to mirror `paths`.

## Documentation Update
- Create `docs/Parallel TypeScript Frontend Migration Plan.md`:
  - Folder structure diagram (tree)
  - Installation instructions (`npm init`, installs, scripts)
  - Dependency list and rationale
  - Configuration details (`tsconfig`, ESLint/Prettier, Vite/Jest/Vitest)
  - Testing and rollback strategy

## Quality Assurance
- Automated tests:
  - Unit tests for `utils` and `services` using `vitest` or `jest`.
  - Integration tests: headless browser (Playwright) to compare DOM/state between `http://127.0.0.1:8080` and `http://127.0.0.1:8081`.
- Side‑by‑side checks:
  - Script to exercise core flows and diff rendered HTML regions.
- Performance metrics:
  - Instrument fetch/render timings via `performance.now()`; compare distributions.
- Rollback:
  - Original frontend remains default; TS version behind a feature flag or alternate route.

## Verification
- Paths: Run build, confirm `public/dist/main.js` loads with identical behavior.
- Dependencies: `npm ls` clean; scripts run under Windows.
- Build: `npm run build` succeeds; `serve` exposes `8081` with full parity.
- Docs: Ensure `docs/Parallel TypeScript Frontend Migration Plan.md` reflects the final setup and scripts.

## Milestones
- Phase 0: Initialize project and configs; duplicate `public`.
- Phase 1: Implement types, services, utils.
- Phase 2: Port components and event handlers.
- Phase 3: Tests and side‑by‑side automation; performance instrumentation.
- Phase 4: Docker parallel service (optional) and rollout gating; finalize docs.