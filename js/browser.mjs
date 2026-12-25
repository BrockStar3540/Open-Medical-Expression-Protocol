import { createTranslator, PIN } from "./core.mjs";
export async function loadOMEP() {
  async function read(name, sha) {
    const url = new URL(
      "../omep_dictionary/packs/" + name + ".json",
      import.meta.url,
    );
    const r = await fetch(url, { credentials: "omit", redirect: "error" });
    if (!r.ok) throw Error("Missing OMEP pack");
    const b = await r.arrayBuffer();
    const digest = Array.from(
      new Uint8Array(await crypto.subtle.digest("SHA-256", b)),
      (n) => n.toString(16).padStart(2, "0"),
    ).join("");
    if (sha !== digest) throw Error("OMEP pack integrity check failed");
    return JSON.parse(new TextDecoder().decode(b));
  }
  const index = await read("index", PIN);
  const entries = await Promise.all(
    Object.entries(index.sha256).map(async ([l, h]) => [l, await read(l, h)]),
  );
  return createTranslator(index, Object.fromEntries(entries));
}
