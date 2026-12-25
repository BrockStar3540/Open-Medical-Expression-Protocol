"""Compare the full Python and JavaScript packets in every language direction."""

from omep_dictionary import translate, catalog, languages
from pathlib import Path
import json, subprocess
from hashlib import sha256

en = catalog()
cases = []
n = 0
representations = {}
for lang in languages:
    items = []
    for k, r in en["terms"].items():
        for q in [None, *r["allowed"]]:
            x = translate(
                dict(
                    source="en",
                    target=lang,
                    items=[dict(id="a", concept=k, qualifier=q)],
                )
            )
            items.append(dict(id=str(len(items)), text=x["text"]))
    representations[lang] = items
for source in languages:
    items = representations[source]
    for target in languages:
        for start in range(0, len(items), 40):
            group = items[start : start + 40]
            cases.append(dict(source=source, target=target, items=group))
            n += len(group)
proc = subprocess.run(
    ["node", "tests/parity.mjs"],
    input=json.dumps(cases, ensure_ascii=False),
    text=True,
    capture_output=True,
    check=True,
)
digests = json.loads(proc.stdout)
assert len(digests) == len(cases)
for req, h in zip(cases, digests):
    packet = translate(req)
    assert packet["status"] == "needs_review"
    assert [v["translation"] for v in packet["lines"]] == [
        representations[req["target"]][int(v["id"])]["text"] for v in req["items"]
    ]
    data = json.dumps(
        packet, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode()
    assert sha256(data).hexdigest() == h, (req["source"], req["target"])
print(
    len(items),
    "expressions",
    len(languages) ** 2,
    "directions",
    n,
    "renderings",
    len(digests),
    "packets passed",
)

from omep_dictionary import express, render

record = json.loads(Path("examples/expression.jsonl").read_text())
expected = express(record)
wire = json.dumps(expected)
received = json.loads(
    subprocess.check_output(
        ["node", "examples/protocol.mjs", "es"], input=wire, text=True
    )
)
assert received == render(expected, "es")
other = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {readFileSync} from 'node:fs';
import {express,render,languages} from './js/index.mjs';
const p=express(JSON.parse(readFileSync(0,'utf8')));
console.log(JSON.stringify([p,...languages.map(l=>render(p,l))]));
""",
        ],
        input=json.dumps(record),
        text=True,
    )
)
assert other == [expected, *(render(expected, l) for l in languages)]
print(
    "Linked expression exchanged in both runtimes and rendered identically in",
    len(languages),
    "languages",
)
