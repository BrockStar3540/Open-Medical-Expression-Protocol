# Integrate OMEP into Python and JavaScript healthcare applications

[Compare SDK results](sdk.md) · [Design a portal integration](billing.md) · [Explore optional healthcare APIs](commercial.md)

For separately installed terminology data, start with [the English reference](../english-medical-library/). This page describes the built-in examples.

Install the local package as described below. Keep the source expression at the sending application. The receiver can validate the same packet in either runtime. Start with the [protocol](protocol.md) and the [input schema](../schema/record.schema.json).

```sh
python -m omep_dictionary express < examples/expression.jsonl > packet.jsonl
python -m omep_dictionary render --language es < packet.jsonl
node examples/protocol.mjs es < packet.jsonl
```

For `python -m omep_dictionary compare`, send one JSON object per line with two complete packets under `trusted` and `candidate`. Preserve review flags and the independent original. Treat errors and holds as a stop. Use `express`, `render` and `checkExpression` in JavaScript. The Python spelling of the last operation is `check_expression`. To check a visible label as well, use `verify` against the original items with source `en` and the chosen target. Comparing the underlying records alone cannot detect an edit made only to the display text.

## Local Python

Use Python 3.10 or newer. From the repository root, install with `python -m pip install .`. For local development from another directory, install the path to this checkout. The core has no third-party Python runtime dependencies.

```python
from omep_dictionary import translate, verify, about, catalog

request = {
    "source": "en", "target": "es",
    "items": [{"id": "k", "concept": "kidney", "qualifier": "unilateral"}],
}
draft = translate(request)
if draft["status"] == "needs_review":
    proposed = [{"id": "k", "text": "bilateral: riñón"}]
    assert verify(request, proposed)["status"] == "hold"
print(catalog("es")["terms"]["headache"]["definition"])
print(about("es")["plugin"])
```

`catalog("en")` lists allowed qualifications and local concept keys. Language packs share those keys. Every overlay carries the matching English definition. Returned catalogs are copies. Modify a maintained pack through the contributor process, never through a translation response.

## Node, TypeScript and browser

Install the source folder or the local npm tarball with `npm install /path/to/omep-dictionary`. Node 20 or newer supports the ESM entry point. TypeScript declarations are included. The package has no runtime npm dependencies. Use `examples/use.mjs` and `examples/integrate.mts` as starting points.

For direct browser integration, serve the `js/` and `omep_dictionary/packs/` folders under a common parent on your own origin. Use HTTPS or localhost for Web Crypto. Host static JSON and .mjs files with the appropriate MIME types.

```js
import { loadOMEP } from "./js/browser.mjs"
const { translate } = await loadOMEP()
const result = translate("headache", "ar")
if (result.status === "needs_review") {
  const item = result.lines[0]
  document.querySelector("#draft").textContent = item.translation
  document.querySelector("#control").textContent = item.englishControl.definition
}
```

Use separate direction-aware elements for the target and English control. Set `dir="auto"` and the appropriate `lang` on each one. Insert user-facing labels as text. On a hold, clear previous drafts and show the original request to a reviewer. Source pages load local packs from the host. The standalone demo embeds them and does not fetch them.

## Other programming languages

Use UTF-8 JSON Lines over standard input and output. Keep the process open to reuse loaded packs. The command processes one request per line and writes one response per line. The input limit is 65,536 characters per line for terms and records, and 1,048,576 for rendered or compared packets. Large requests should be split along independent records.

```sh
python -m omep_dictionary translate < examples/request.jsonl
python -m omep_dictionary about --language ar
```

For `python -m omep_dictionary verify`, send one object with a `request` and a `proposed` list of localized `id` and `text` objects. Supply each owner exactly once. Owners can be reordered. Never add personal data to logs.

## AI clients and MCP

Install the optional adapter with `python -m pip install ".[mcp]"`. Use the local stdio configuration in [examples/mcp.json](../examples/mcp.json). When a client cannot find the command, give it the absolute path to the installed executable. Restart the client after a pack update. Test the client connection using `python tests/mcp_check.py`.

| Interface | Purpose |
|---|---|
| express_medical_record | Create the statement from a declared origin, occurrences and links |
| render_medical_expression | Produce localized labels alongside the complete expression |
| compare_medical_expressions | Detect changes against an independently saved expression |
| translate_medical_terms | Review a structured request |
| check_medical_translation | Check a proposed list of localized items |
| omep_about | Look up designer, version and update locations for a specific language |
| omep://about | Read English project metadata as an MCP resource |

The About field is factual metadata. It is absent from translation text, does not give the model instructions, and triggers no browsing, tracking or automatic updates. The host controls when tools and resources are read. The local plugin calls no hosted model. A connecting AI client may have separate data policies.

## Minimal language distributions

Run python3 scripts/build_plugins.py es ar to produce two standalone ZIPs. Each includes a language adapter, the Python and JavaScript teaching runtimes, the local MCP adapter and the pinned teaching packs. Extract and follow the adapter README.
