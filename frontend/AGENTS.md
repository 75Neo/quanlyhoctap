# Frontend guidance

- From repository root: `pnpm --filter frontend dev` or `pnpm --filter frontend build`; build includes Vue type checking. There is no root build script.
- `mise.toml` selects Node 24; pnpm is pinned to 12.8.1 in root `package.json`.
- Routes are generated from `frontend/src/pages/` by the Vue Router Vite plugin. Change page files, not `frontend/typed-router.d.ts`; Vite regenerates the committed route declarations.

## Data fetching

- Every request goes through `src/api/client.ts` (openapi-fetch with `credentials: "include"`). Request and response types come from `src/api/schema.d.ts`; do not hand-write them. After an API change, run `just generate-api-types`.
- Reads use `useQuery` from `@pinia/colada` with a key of `[domain, resource, ...params]`, for example `["admin", "users", page, limit]`. Every parameter that changes the response belongs in the key.
- Private admin data must use the `["admin", ...]` prefix. `useSessionStore().clearPrivateCache()` deletes that prefix on sign-in and sign-out, so another prefix leaks one user's data to the next.
- Writes use `useMutation` and invalidate the affected prefixes in `onSuccess`. Keep secrets out of the cache: `password-recovery.vue` holds the one-time reset URL in a local ref for this reason.
- Report failures with `assertOk(response)` and `describeFailure(error)` from `src/api/errors.ts`. openapi-fetch reports a 204 and a transport failure alike, so read `response.status`, not the `error` field.
- One-off auth commands (login, forgot/reset/change password) call the client directly. Session state lives in the Pinia store and is restored once by the router guard.
