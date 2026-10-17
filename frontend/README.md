# frontend

## API types

Run `just generate-api-types` from the repository root after changing backend HTTP
routes or schemas. This generates `src/api/schema.d.ts` directly from FastAPI's
OpenAPI schema without starting the server or writing an `openapi.json` file.
Run `pnpm --filter frontend check:api-types` to verify that the committed types
match the current backend schema. Backend dependencies must be installed first.

Import `paths` and `components` as types from `@/api/schema` when using API
request or response shapes.

## API client

Import `api` from `@/api/client` for typed requests. Paths, request bodies, and
responses come from the generated schema:

```ts
const { data, error } = await api.GET("/auth/me");
```

Set `VITE_API_URL` in `frontend/.env` (see `.env.example`) before starting Vite
or building the app. It defaults to `/api`. Vite embeds the value in the browser
bundle at build time, so it must not contain secrets.

For the default same-origin `/api` URL, configure a web server to forward
`/api/*` to the backend, remove the `/api` prefix, and preserve the original
`Host` header. Vite's development server does not proxy API requests. An
absolute URL on another origin also requires backend CORS, trusted-origin, and
cookie settings.

For local development with Vite at `http://localhost:5173`, set
`CORS_ORIGINS=["http://localhost:5173"]` and
`AUTH_TRUSTED_ORIGINS=["http://localhost:5173"]` in `backend/.env`.
Set `AUTH_COOKIE_SECURE=false` for local HTTP only. Use `localhost` for both
frontend and API URLs so the session cookie works with `SameSite=Lax`.

## Resources

- Vue.js: [https://vuejs.org/](https://vuejs.org/)
- Vue Router: [https://router.vuejs.org/](https://router.vuejs.org/)
