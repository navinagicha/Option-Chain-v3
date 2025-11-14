# Parallel TypeScript Frontend Migration Setup

## Folder Structure
```
web/frontend-ts
├─ public
│  ├─ index.html (copied)
│  └─ dist/ (compiled JS)
├─ src
│  ├─ types/
│  ├─ services/
│  ├─ utils/
│  └─ components/
├─ tests
├─ docs
└─ config
```

## Installation
- `npm init -y`
- `npm install react react-dom`
- `npm install -D typescript eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin prettier eslint-config-prettier vitest @testing-library/dom @types/react @types/react-dom`

## Dependencies
- Core: `react`, `react-dom`, `typescript`
- Dev: `eslint`, `@typescript-eslint/parser`, `@typescript-eslint/eslint-plugin`, `prettier`, `eslint-config-prettier`, `vitest`, `@testing-library/dom`, `@types/react`, `@types/react-dom`

## Configuration
- `tsconfig.json`: strict typing, `outDir: public/dist`, `rootDir: src`, `baseUrl: .`, `paths` for `@types/*`, `@services/*`, `@utils/*`, `@components/*`
- ESLint + Prettier for quality
- Scripts: `build`, `watch`, `serve`, `lint`, `format`, `test`
- Serving: `python -m http.server 8081 --directory public`

## Testing & Rollback
- Unit tests for services/utils
- Integration checks against original UI
- Original frontend remains default; TS behind alternate route/port

## Verification
- Paths resolve: imports use `baseUrl` and `paths` from project root
- Dependencies installed: `npm ls` shows no errors
- Build succeeds: `npm run build` outputs to `public/dist`
- Serve succeeds: `npm run serve` exposes `http://127.0.0.1:8081/`
