"""Pipe this example into examples/protocol.mjs to demonstrate cross-runtime exchange."""

import json
from pathlib import Path
from omep_dictionary import express

record = json.loads(Path(__file__).with_name("expression.jsonl").read_text())
print(json.dumps(express(record), ensure_ascii=False))
