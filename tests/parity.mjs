import { translate } from "../js/index.mjs";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
const sort = (v) =>
  Array.isArray(v)
    ? v.map(sort)
    : v && typeof v === "object"
      ? Object.fromEntries(
          Object.keys(v)
            .sort()
            .map((k) => [k, sort(v[k])]),
        )
      : v;
console.log(
  JSON.stringify(
    JSON.parse(readFileSync(0, "utf8")).map((req) =>
      createHash("sha256")
        .update(JSON.stringify(sort(translate(req))))
        .digest("hex"),
    ),
  ),
);
