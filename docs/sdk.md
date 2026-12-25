# Exchange structured medical terminology with Python and JavaScript

A translation can use the right words and still put **suspected** on the wrong diagnosis. The OMEP SDK keeps each qualification connected to its finding. Use this free example to compare two runtimes before connecting a user interface.

## Run the same JSON example in two runtimes

Start in the extracted repository root with Python 3.10 or later and Node.js 20 or later. The example uses an English control and a Spanish teaching pack. No package installation or network access is required.

```sh
python3 -m omep_dictionary express < examples/expression.jsonl > packet.jsonl
python3 -m omep_dictionary render --language es < packet.jsonl > python-result.json
node examples/protocol.mjs es < packet.jsonl > node-result.json
```

Compare the parsed responses with Python.

```python
import json
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_text(encoding="utf-8"))

result = read("python-result.json")
assert result == read("node-result.json")
assert result["status"] == "needs_review"
assert result["allowAutomaticUse"] is False
print(result["lines"][0]["translation"])
```

The first line prints `sospecha de: asma`. Matching output establishes agreement between the two implementations. A qualified reviewer still needs to evaluate the wording.

## What to keep when you store a packet

| Part | Example in the [input record](../examples/expression.jsonl) | Application behavior |
| --- | --- | --- |
| Concept and owner | Asthma is item `a`, pneumonia is item `b` | Keep each stable item ID. |
| T9 qualification | Asthma is suspected and pneumonia is confirmed. | Use the owner when applying a qualifier. |
| Relationship | Pain points to the left knee. | Preserve the body site when reordering the display. |
| T10 evidence | The example carries a source, release and ID. | Store the original packet alongside any edited label. |

[Inspect the schema](../schema/record.schema.json) · [Application integration](integration.md) · [Test an edited response](preview.md) · [Component licenses](../LICENSING.md)

## Self-host OMEP or use a managed service?

Keep the SDK local when your team already operates the application. The MIT SDK supports independent applications. The full inquiry engine has its own [application permission](../LICENSES/application-exception.txt).

For an existing portal, start with one optional service such as [coverage policy lookup](billing.md). If your team wants the engine operated for you, [prepare a managed OMEP request](https://brockstarmedia.com/contact). Include your runtime, expected volume and a fictional input and output. Confirm support, cost and licensing before deciding.
