# Frontend guidance

- From repository root: `pnpm --filter frontend dev` or `pnpm --filter frontend build`; build includes Vue type checking. There is no root build script.
- `mise.toml` selects Node 24; pnpm is pinned to 12.8.1 in root `package.json`.
- Routes are generated from `frontend/src/pages/` by the Vue Router Vite plugin. Change page files, not `frontend/typed-router.d.ts`; Vite regenerates the committed route declarations.
