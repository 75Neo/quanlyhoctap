# Frontend

## Development

From the repository root, install dependencies with `just deps`, then run the
backend on `http://localhost:8000` and the frontend with
`pnpm --filter frontend dev` (`http://localhost:5173`). Copy `.env.example` to
`frontend/.env` if you need a local override. Set
`VITE_API_URL=http://localhost:8000` so requests go directly to FastAPI (for
example, `/auth/me` becomes `http://localhost:8000/auth/me`). Vite does not proxy
API requests.

The backend handles cross-origin requests with CORS. For local HTTP, set
`CORS_ORIGINS=["http://localhost:5173"]`,
`AUTH_TRUSTED_ORIGINS=["http://localhost:5173"]`, and
`AUTH_COOKIE_SECURE=false` in `backend/.env`. Use `localhost` for both servers
so the `SameSite=Lax` session cookie works. In production, configure the
deployed frontend origin in both backend lists and use HTTPS with
`AUTH_COOKIE_SECURE=true`.

Run `pnpm --filter frontend lint`, `pnpm --filter frontend format:check`, and
`pnpm --filter frontend build` before committing. The build runs Vue/TypeScript
checking. The formatter skips the generated API schema. Only implemented screens
appear in the navigation; other backend modules still need frontend pages.

## Fonts

The UI uses Nunito Sans, optimized and self-hosted through the `fontless` Vite
plugin. Font assets are generated under `dist/assets/_fonts` during build;
there is no runtime Google Fonts stylesheet dependency. Configure the family,
weights, and preload behavior in `vite.config.ts`, and the font stack in
`src/assets/theme/tokens.css`.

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

`VITE_API_URL` defaults to `http://localhost:8000` and is embedded in the
browser bundle at build time; never use it for secrets. For deployments, set it
to the public API origin and configure matching CORS, trusted-origin, and cookie
settings in the backend.

## Resources

- Vue.js: [https://vuejs.org/](https://vuejs.org/)
- Vue Router: [https://router.vuejs.org/](https://router.vuejs.org/)
