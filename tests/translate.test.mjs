import test from "node:test";
import assert from "node:assert/strict";
import { about, catalog, languages, translate, verify } from "../js/index.mjs";
test("master and overlays", () => {
  for (const lang of languages) {
    assert.equal(about(lang).role, lang === "en" ? "master" : "overlay");
    assert.equal(catalog(lang).terms.headache.english, "headache");
  }
  const t = catalog("es");
  t.terms.headache.label = "changed";
  assert.equal(translate("headache", "es").text, "dolor de cabeza");
});
test("do not replace unknown text or allow prototype names", () => {
  for (const concept of ["unknown", "__proto__", "toString", "constructor", ""])
    assert.equal(
      translate({ source: "en", target: "es", items: [{ id: "a", concept }] })
        .status,
      "hold",
    );
  assert.equal(translate("headache", "xx").status, "hold");
  assert.equal(translate("headache\ncough", "es").text, null);
  assert.equal(
    translate({
      source: "en",
      target: "es",
      items: [
        { id: "a", text: "headache" },
        { id: "b", text: "other" },
      ],
    }).text,
    null,
  );
});
test("check ownership, omission and duplicates", () => {
  const req = {
    source: "en",
    target: "zh",
    items: [
      { id: "a", text: "suspected: asthma" },
      { id: "b", text: "confirmed: asthma" },
    ],
  };
  const a = translate(req);
  assert.equal(a.status, "needs_review");
  const lines = a.lines.map((x) => ({ id: x.id, text: x.translation }));
  assert.equal(verify(req, [...lines].reverse()).status, "matched_for_review");
  assert.equal(verify(req, [lines[0]]).status, "hold");
  assert.equal(verify(req, [lines[0], lines[0]]).status, "hold");
  assert.equal(
    verify(req, [
      { id: "a", text: lines[1].text },
      { id: "b", text: lines[0].text },
    ]).status,
    "hold",
  );
});
test("all controlled expressions", () => {
  for (const [concept, x] of Object.entries(catalog().terms))
    for (const qualifier of [null, ...x.allowed])
      for (const target of languages) {
        const req = {
          source: "en",
          target,
          items: [{ id: "x", concept, qualifier }],
        };
        const o = translate(req);
        assert.equal(o.status, "needs_review");
        assert.equal(
          verify(req, [{ id: "x", text: o.text }]).status,
          "matched_for_review",
        );
        assert.equal(o.allowAutomaticUse, false);
      }
});

import { express, render, checkExpression } from "../js/index.mjs";
const record = () => ({
  origin: { source: "demo", release: "1", id: "sample" },
  items: [
    { id: "a", concept: "pain", qualifier: "reported" },
    { id: "b", concept: "pain", qualifier: "denied" },
    { id: "k", concept: "knee", qualifier: "left" },
    { id: "e", concept: "elbow", qualifier: "right" },
  ],
  links: [
    { subject: "a", predicate: "located_at", target: "k" },
    { subject: "b", predicate: "located_at", target: "e" },
  ],
});
test("one expression survives all installed languages", () => {
  const r = record(),
    packet = express(r);
  r.items.length = 0;
  assert.equal(packet.boxes.T10.length, 10);
  for (const lang of languages) {
    const display = render(packet, lang);
    assert.equal(display.status, "needs_review");
    assert.equal(display.allowAutomaticUse, false);
    assert.deepEqual(display.expression, packet);
    assert.equal(
      checkExpression(packet, display.expression).status,
      "matched_for_review",
    );
    display.expression.record.links.length = 0;
    assert.equal(packet.record.links.length, 2);
  }
});
test("a consistent change to relationships needs a trusted original to detect", () => {
  const r = record(),
    p = express(r);
  r.links[0].target = "e";
  r.links[1].target = "k";
  const q = express(r);
  assert.deepEqual(render(p, "es").lines, render(q, "es").lines);
  assert.equal(checkExpression(p, q).reason, "expression_changed");
  q.boxes.T10[0].verification = "confirmed";
  assert.equal(render(q, "es").reason, "invalid_packet");
  assert.equal(checkExpression(q, q).status, "hold");
});
test("invalid endpoints, owners, source or incomplete evidence cause a hold", () => {
  for (const change of [
    (r) => r.items.push(r.items[1]),
    (r) => r.links.push(r.links[0]),
    (r) => (r.links[0].target = "missing"),
    (r) => (r.links[1].predicate = "unknown"),
    (r) => (r.links[0].subject = "e"),
    (r) => (r.origin.release = "bad id"),
  ]) {
    const r = record();
    change(r);
    assert.equal(express(r).status, "hold");
  }
  const p = express(record());
  p.boxes.T10.pop();
  assert.equal(render(p, "en").status, "hold");
});
