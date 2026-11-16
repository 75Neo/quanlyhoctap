import { execFileSync } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";

import openapiTS, { astToString } from "openapi-typescript";

const backendDirectory = fileURLToPath(new URL("../../backend/", import.meta.url));
const output = new URL("../shared/types/api.d.ts", import.meta.url);
const check = process.argv[2] === "--check";

const schemaJson = execFileSync(
  "uv",
  [
    "run",
    "--no-sync",
    "--package",
    "backend",
    "python",
    "-c",
    "import json; from app.main import app; print(json.dumps(app.openapi()))",
  ],
  { cwd: backendDirectory, encoding: "utf8" },
);
const schema = JSON.parse(schemaJson);
const generated = astToString(await openapiTS(schema));

if (check) {
  const committed = await readFile(output, "utf8").catch((error) => {
    if (error.code === "ENOENT") return "";
    throw error;
  });
  if (committed !== generated) {
    console.error("API types are stale. Run `just generate-api-types`.");
    process.exitCode = 1;
  }
} else {
  await mkdir(new URL("../shared/types/", import.meta.url), { recursive: true });
  await writeFile(output, generated);
  console.log("Generated frontend/shared/types/api.d.ts");
}
