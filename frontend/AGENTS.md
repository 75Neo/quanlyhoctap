# Frontend guidance

## Commands

- From the repository root: `pnpm --filter frontend dev` (http://localhost:5173), `pnpm --filter frontend build` (runs `vue-tsc` before `vite build`), `lint` (Oxlint), `format` / `format:check` (Oxfmt). Lint and format configs (`.oxlintrc.json`, `.oxfmtrc.json`) cover the whole package and ignore generated files, so the scripts take no paths. There is no root build script.
- `just generate-api-types` regenerates `shared/types/api.d.ts` from FastAPI's OpenAPI schema (backend dependencies must be installed); `pnpm --filter frontend check:api-types` fails when the committed file is stale.
- `mise.toml` selects Node 24; pnpm is pinned to 12.8.1 in the root `package.json`.
- `VITE_API_URL` (default `http://localhost:8000`) is embedded in the bundle at build time; never put secrets in it.

## Structure

- `app/` holds `app.vue`, `main.ts`, `router.ts`, `pages/`, `components/`, `composables/`, `stores/`, `utils/`, `assets/`; `shared/types/` holds framework-free types, including the generated `api.d.ts`. Aliases: `@/` and `~/` point to `app/`, `#shared/` to `shared/`. Imports are explicit; there are no auto-imports or global components.
- Implemented screens: sign-in, forgot and reset password, dashboard (with the locked-account notice), change password, and the admin pages for accounts and password recovery. Other backend modules still need pages.

## Routing and data

- Routes are generated from `app/pages/` by the Vue Router Vite plugin. Change page files, not `typed-router.d.ts`, which Vite regenerates. Layouts follow the file-based routing conventions: route groups `pages/(auth)/` and `pages/(app)/` keep URLs unchanged, and each group's `_parent.vue` is the shared shell that renders children in its `<RouterView>`. Meta set in a parent's `definePage` (e.g. `public: true` for `(auth)`) applies to its children. Route meta (`public`, `roles`, `title`) is typed in `env.d.ts`.
- The guard in `router.ts` restores the session once, sends anonymous users to `/login?redirect=…`, keeps signed-in users off public pages, enforces `meta.roles`, and sends LOCKED accounts to the dashboard. A 403 `Account locked` from any request reloads the session through `onAccountLocked` in `utils/api.ts`. The API enforces the same rules.
- Call the API through `api` from `@/utils/api` (`openapi-fetch`, cookies included) with types from `#shared/types/api`; check responses with `assertOk` and show `describeFailure` messages from `utils/api-errors.ts`. Lists use Pinia Colada `useQuery` with keys under `["admin", …]`, which the session store clears on sign-in and sign-out. Form rules come from Valibot schemas in `utils/validation.ts`.
- Prefer VueUse over hand-written helpers. `composables/useAction.ts` wraps `useAsyncState` for submit actions (`pending`, `failure`, `run`).

## Styling and components

- Vuetify is installed with a bare `createVuetify({ theme: false, locale })` in `main.ts`: no plugin file, no `vite-plugin-vuetify`, no global components, icon sets or defaults. Import each Vuetify component from its subpath (`vuetify/components/VBtn`) and each Lucide icon where it is used, and pass Vuetify's internal icons explicitly (`menu-icon`, `close-icon`, pagination and sort icons). `components/ui/` wraps the repeated configurations: `AppButton` (`tone`), `AppAlert` and `AppDataTable` (server table with its own pagination footer).
- Design tokens live in `assets/tokens.css` as CSS custom properties: the `--v-theme-*` and opacity variables Vuetify reads (its theme is off), plus brand, neutral, radius and shadow tokens. `assets/main.css` only maps them into Tailwind with `@theme inline`; style everything else with Tailwind utilities. `public/layers.css` keeps Tailwind utilities above Vuetify's layers. Preflight is skipped; a zero-specificity margin reset sits on `<html>` in `index.html`. Do not add CSS rules, `<style>` blocks or comments.
- Nunito Sans is self-hosted through the `fontless` Vite plugin (configured in `vite.config.ts`); there is no runtime Google Fonts dependency.
- Keep the UI in Vietnamese and accessible: labelled icon buttons, `aria-*` on toggles, focus returned after dialogs (`useReturnFocus`), and the skip link in the app shell.
