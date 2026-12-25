import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createTranslator, PIN } from "./core.mjs";
function read(name, sha) {
  const raw = readFileSync(
    new URL("../omep_dictionary/packs/" + name + ".json", import.meta.url),
  );
  if (createHash("sha256").update(raw).digest("hex") !== sha)
    throw Error("OMEP pack integrity check failed");
  return JSON.parse(raw.toString("utf8"));
}
const index = read("index", PIN);
const runtime = createTranslator(
  index,
  Object.fromEntries(
    Object.entries(index.sha256).map(([key, sha]) => [key, read(key, sha)]),
  ),
);
export const {
  express,
  render,
  checkExpression,
  catalog,
  about,
  translate,
  verify,
  languages,
} = runtime;
