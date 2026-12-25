from unittest import TestCase, main
from copy import deepcopy
from pathlib import Path
import json, hashlib, tempfile, subprocess, sys
from omep_dictionary import translate, verify, languages, catalog, about, _read


def sample(items):
    return dict(source="en", target="es", items=items)


class Translation(TestCase):
    def test_metadata(self):
        for lang in languages:
            self.assertEqual(
                about(lang)["role"], "master" if lang == "en" else "overlay"
            )
            self.assertIn(
                "Carl B. Brock, BrockStar Media Corp (2026)", about(lang)["credit"]
            )
        self.assertNotIn("BrockStar", json.dumps(translate("headache", "es")))

    def test_more_words(self):
        a = translate("headache", "es")
        self.assertEqual(a["text"], "dolor de cabeza")
        self.assertEqual(translate(a["text"], "en", "es")["text"], "headache")
        self.assertEqual(translate("cefalea", "zh", "es")["text"], "头痛")
        self.assertEqual(
            a["lines"][0]["englishControl"]["definition"], "Pain in the head."
        )

    def test_locked(self):
        a = catalog("ar")
        a["terms"]["headache"]["definition"] = "changed"
        self.assertNotEqual(catalog("ar")["terms"]["headache"]["definition"], "changed")
        self.assertEqual(
            catalog("ar")["terms"]["headache"]["definition"],
            catalog()["terms"]["headache"]["definition"],
        )
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "pack.json"
            f.write_text('{"a":1}')
            with self.assertRaises(ValueError):
                _read(f, hashlib.sha256(b"{}").hexdigest())

    def test_missing_unknown(self):
        for x in [
            "headache?",
            "headache\ncough",
            "no headache",
            "",
            "unknown phrase",
            "reported: asthma",
            "prescribed: insulin 20 units",
        ]:
            self.assertEqual(translate(x, "es")["status"], "hold")
        self.assertEqual(translate("headache", "xx")["status"], "hold")

    def test_transaction(self):
        for items in [
            [],
            [dict(id="1", text="headache"), dict(id="2", text="unknown")],
            [dict(id="1", text="headache")] * 2,
            [dict(id="a", concept="kidney", qualifier="administered")],
            [dict(id="a", text="heart", dose=1)],
            [dict(id="a", text="headache", concept="headache")],
            [dict(id="a", concept="kidney", qualifier=["right"])],
        ]:
            r = translate(sample(items))
            self.assertEqual((r["status"], r["text"], r["lines"]), ("hold", None, []))

    def test_logic(self):
        req = sample(
            [
                dict(id="a", concept="kidney", qualifier="unilateral"),
                dict(id="b", concept="kidney", qualifier="bilateral"),
            ]
        )
        r = translate(req)
        self.assertEqual([x["subjectRef"] for x in r["boxes"]["T9"]], ["T1.1", "T1.2"])
        good = [dict(id=x["id"], text=x["translation"]) for x in r["lines"]]
        self.assertEqual(verify(req, good[::-1])["status"], "matched_for_review")
        for bad in [
            good[:1],
            good + [good[1]],
            [dict(id="a", text=good[1]["text"]), dict(id="b", text=good[0]["text"])],
            [dict(id="a", text="riñón"), good[1]],
        ]:
            self.assertEqual(verify(req, bad)["status"], "hold")

    def test_uncertainty(self):
        req = sample([dict(id="q", concept="asthma", qualifier="not_known")])
        for state in (
            "not_recorded",
            "no_recall",
            "confirmed",
            "suspected",
            "ruled_out",
        ):
            r = translate(sample([dict(id="q", concept="asthma", qualifier=state)]))
            self.assertEqual(
                verify(req, [dict(id="q", text=r["text"])])["status"], "hold"
            )

    def test_profile(self):
        r = translate(
            sample(
                [
                    dict(
                        id=str(n),
                        concept=k,
                        qualifier=v["allowed"][0] if v["allowed"] else None,
                    )
                    for n, (k, v) in enumerate(catalog()["terms"].items())
                ]
            )
        )
        boxes = r["boxes"]
        self.assertEqual(len(boxes), 10)
        self.assertTrue(all(boxes.values()))
        evidence = boxes.pop("T10")
        refs = {x["ref"]: x["owner"] for group in boxes.values() for x in group}
        self.assertEqual(len(evidence), len(refs))
        self.assertEqual({v["claim"]: v["owner"] for v in evidence}, refs)

    def test_cli(self):
        p = subprocess.run(
            [sys.executable, "-m", "omep_dictionary"],
            input='{"a":1,"a":2}\nBAD\n'
            + json.dumps(sample([dict(id="a", text="headache")]))
            + "\n",
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(
            [json.loads(v)["status"] for v in p.stdout.splitlines()],
            ["hold", "hold", "needs_review"],
        )

    def test_bilingual(self):
        en = catalog()
        for k, x in en["terms"].items():
            for q in [None, *x["allowed"]]:
                for l in languages:
                    request = dict(
                        source="en",
                        target=l,
                        items=[dict(id="a", concept=k, qualifier=q)],
                    )
                    t = translate(request)
                    self.assertTrue(t["reviewRequired"])
                    self.assertFalse(t["allowAutomaticUse"])
                    self.assertEqual(
                        verify(request, [dict(id="a", text=t["text"])])["status"],
                        "matched_for_review",
                    )


if __name__ == "__main__":
    main()
