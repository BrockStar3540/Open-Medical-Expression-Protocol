"""Controlled interchange, including internally valid changes to a claim."""

import copy
import unittest
import json
from pathlib import Path
from omep_dictionary import express, render, check_expression, languages


def record():
    return dict(
        origin=dict(source="demo", release="1", id="sample"),
        items=[
            dict(id="a", concept="pain", qualifier="reported"),
            dict(id="b", concept="pain", qualifier="denied"),
            dict(id="k", concept="knee", qualifier="left"),
            dict(id="e", concept="elbow", qualifier="right"),
        ],
        links=[
            dict(subject="a", predicate="located_at", target="k"),
            dict(subject="b", predicate="located_at", target="e"),
        ],
    )


class ExpressionTest(unittest.TestCase):
    def test_cross_language(self):
        r = record()
        original = express(r)
        r["items"].clear()
        self.assertEqual(len(original["record"]["items"]), 4)
        self.assertEqual(len(original["boxes"]["T10"]), 10)
        self.assertEqual(original["boxes"]["T9"][-1]["targetRef"], "T1.2")
        for lang in languages:
            view = render(original, lang)
            self.assertEqual(view["status"], "needs_review")
            self.assertFalse(view["allowAutomaticUse"])
            self.assertEqual(view["expression"], original)
            self.assertEqual(
                check_expression(original, view["expression"])["status"],
                "matched_for_review",
            )
            self.assertEqual(view["lines"][2]["englishControl"]["text"], "left: knee")
            view["expression"]["record"]["links"].clear()
            self.assertEqual(len(original["record"]["links"]), 2)

    def test_identical_words_different_statements(self):
        r = record()
        original = express(r)
        r["links"][0]["target"], r["links"][1]["target"] = "e", "k"
        other = express(r)
        self.assertEqual(render(original, "es")["lines"], render(other, "es")["lines"])
        self.assertEqual(
            check_expression(original, other)["reason"], "expression_changed"
        )
        for key in ("source", "release", "id"):
            r = record()
            r["origin"][key] = "different"
            self.assertEqual(
                check_expression(original, express(r))["reason"], "expression_changed"
            )
        r = record()
        r["items"][0]["qualifier"] = "denied"
        self.assertEqual(check_expression(original, express(r))["status"], "hold")

    def test_bad_record(self):
        for link in (
            None,
            {},
            dict(subject="a", predicate="located_at", target="missing"),
            dict(subject="e", predicate="located_at", target="a"),
            dict(subject="a", predicate="unknown", target="e"),
            record()["links"][0],
        ):
            r = record()
            r["links"].append(link)
            self.assertEqual(express(r)["status"], "hold")
        for k in ("invalid id", True, "", "a" * 49):
            r = record()
            r["origin"]["source"] = k
            self.assertEqual(express(r)["reason"], "invalid_origin")
        for item in (
            dict(id="k", concept="knee"),
            dict(id="x", text="headache"),
            dict(id="x", concept="wrong_key"),
            dict(id="x", concept="pain", qualifier="left"),
        ):
            r = record()
            r["items"].append(item)
            self.assertEqual(express(r)["status"], "hold")

    def test_malformed_packets(self):
        original = express(record())
        for path, field, value in [
            ("T1", "owner", "e"),
            ("T9", "subjectRef", "T3.2"),
            ("T10", "verification", "confirmed"),
        ]:
            bad = copy.deepcopy(original)
            bad["boxes"][path][0][field] = value
            self.assertEqual(render(bad, "en")["reason"], "invalid_packet")
            self.assertEqual(check_expression(bad, bad)["status"], "hold")
        bad = copy.deepcopy(original)
        bad["allowAutomaticUse"] = 0
        self.assertEqual(render(bad, "es")["status"], "hold")
        self.assertEqual(render(original, "unknown")["status"], "hold")

    def test_schema_matches_predicates(self):
        # Category pairs exercise the wire format only. They make no medical claim.
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "schema/record.schema.json").read_text())
        types = {
            "located_at": ("pain", "knee"),
            "uses_device": ("blood_transfusion", "infusion_pump"),
            "care_setting": ("electrocardiography", "outpatient_care"),
            "involves_substance": ("blood_transfusion", "insulin"),
            "observed_in": ("pain", "neuron"),
        }
        self.assertEqual(
            set(
                schema["properties"]["links"]["items"]["properties"]["predicate"][
                    "enum"
                ]
            ),
            set(types),
        )
        for predicate, (a, b) in types.items():
            r = dict(
                origin=record()["origin"],
                items=[dict(id="a", concept=a), dict(id="b", concept=b)],
                links=[dict(subject="a", predicate=predicate, target="b")],
            )
            self.assertEqual(express(r)["status"], "needs_review")
            r["links"][0].update(subject="b", target="a")
            self.assertEqual(express(r)["status"], "hold")
