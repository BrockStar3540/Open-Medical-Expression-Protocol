import { readFileSync } from "node:fs";
import { render } from "../js/index.mjs";
const packet = JSON.parse(readFileSync(0, "utf8"));
const view = render(packet, process.argv[2] || "es");
if (view.status === "hold") process.exitCode = 1;
console.log(JSON.stringify(view, null, 2));
