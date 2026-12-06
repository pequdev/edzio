// tests/contract/ajv_verdict.cjs: the ajv half of the Python–ajv parity test (BRO-213). Loads every
// EDZIO schema the way scripts/validate-data.mjs does (ajv 6, draft-07, allErrors) and prints one JSON verdict per
// document: [{"file": ..., "valid": bool, "errors": n}]. Input on stdin: [{"file": name, "schema": file, "doc": {...}}].
/* eslint-disable */
const fs = require("fs");
const path = require("path");
// ajv from the engine's own node_modules, or from the host repository's (EDZIO_AJV_ROOT).
const Ajv = require(require.resolve("ajv", { paths: [process.env.EDZIO_AJV_ROOT || "", path.resolve(__dirname, "../..")] }));
const schemaDir = path.resolve(__dirname, "../../src/edzio/evidence/schemas");
const ajv = new Ajv({ allErrors: true, jsonPointers: true });
fs.readdirSync(schemaDir).filter((f) => f.endsWith(".schema.json"))
  .forEach((f) => ajv.addSchema(JSON.parse(fs.readFileSync(path.join(schemaDir, f), "utf8"))));
const items = JSON.parse(fs.readFileSync(0, "utf8"));
const out = items.map(({ file, schema, doc }) => {
  const validate = ajv.getSchema(`https://pequ.dev/schemas/research/${schema}`);
  const ok = validate(doc);
  return { file, valid: !!ok, errors: ok ? 0 : validate.errors.length };
});
process.stdout.write(JSON.stringify(out));
