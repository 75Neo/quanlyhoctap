# frontend

## API types

Run `just generate-api-types` from the repository root after changing backend HTTP
routes or schemas. This generates `src/api/schema.d.ts` directly from FastAPI's
OpenAPI schema without starting the server or writing an `openapi.json` file.
Run `pnpm --filter frontend check:api-types` to verify that the committed types
match the current backend schema. Backend dependencies must be installed first.

Import `paths` and `components` as types from `@/api/schema` when using API
request or response shapes.

## Resources

- Vue.js: [https://vuejs.org/](https://vuejs.org/)
- Vue Router: [https://router.vuejs.org/](https://router.vuejs.org/)
