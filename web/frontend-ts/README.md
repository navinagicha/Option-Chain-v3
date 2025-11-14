# Parallel TypeScript Frontend

This project hosts a parallel TypeScript implementation of the Option Chain frontend, fully isolated from the original HTML/JS UI.

## Setup

- Install dependencies: `npm install`
- Build: `npm run build`
- Serve: `npm run serve`

## Structure

- `src/` TypeScript sources
- `public/` Exact HTML/CSS duplicate; loads compiled JS from `public/dist`
- `tests/` Unit/integration tests
- `docs/` Migration and architecture docs
- `config/` Tooling configs
