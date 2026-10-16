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

The client requests `/api/*` on the frontend origin, so browser session cookies
are sent with requests. In development, Vite forwards `/api/*` to the backend at
`http://localhost:8080` and removes the `/api` prefix. Run the backend on that
port and set `AUTH_COOKIE_SECURE=false` for local HTTP development. In production,
configure the web server to forward `/api/*` to the backend with the same prefix
removal and original `Host` header.

## Resources

- Vue.js: [https://vuejs.org/](https://vuejs.org/)
- Vue Router: [https://router.vuejs.org/](https://router.vuejs.org/)
