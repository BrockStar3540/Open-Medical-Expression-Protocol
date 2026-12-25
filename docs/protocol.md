# The Open Medical Expression Protocol

This reference implementation uses the controlled interchange profile `omep/ten-1`. A medical expression can use one category many times and leave others empty. The protocol keeps the expression, the relationship and the basis for each claim available to the next program. The same ten categories can organize a software request or a model response. This preview accepts a compact request and returns the full record.

## The ten semantic categories

| Key | Category | What to keep | Example |
|---|---|---|---|
| T1 | Anatomy | Named body site or structure | Kidney |
| T2 | Pathology | Condition under discussion | Asthma |
| T3 | Observation | Symptom, measurement or finding | Headache |
| T4 | Intervention | Action or procedure | Blood transfusion |
| T5 | Substance | Named substance or medication | Insulin |
| T6 | Technology | Instrument, device or method of measurement | Infusion pump |
| T7 | Context | Setting, timing or other circumstances | Home care |
| T8 | Biological entity | Organism, cell or other living entity | Red blood cell |
| T9 | Logic and relationships | Which detail qualifies which occurrence | Suspected applies to the first asthma entry |
| T10 | Evidence and provenance | Origin, release, method and review status | This label uses the English master and a Spanish draft |

T1 through T8 identify what is being discussed. In this release each input item creates one occurrence in these categories. T9 adds at most one supported qualifier per item. Each occurrence in T1 through T9 has its own T10 evidence record. Empty categories say nothing about presence or absence.

## Exchange a statement

The language-independent entry point is `express(record)`. Use the [record schema](../schema/record.schema.json) and [worked input](../examples/expression.jsonl). Each occurrence has a distinct ID even when the concept repeats. Choose the concept explicitly. Preserve `origin.source`, `origin.release` and `origin.id` as opaque identifiers with the same format as item IDs. Never use a patient's name or identifying number. An empty `links` array is allowed.

The dictionary constrains concept keys and supported qualifiers. Each T9 qualification uses `qualified_by` and points to its owner. Up to 128 distinct directed links can join existing occurrences. The current profile supports these five predicates.

| Predicate | From | To |
|---|---|---|
| `located_at` | T3 observation | T1 anatomy |
| `uses_device` | T4 intervention | T6 technology |
| `care_setting` | T4 intervention | T7 context |
| `involves_substance` | T4 intervention | T5 substance |
| `observed_in` | T3 observation | T8 biological entity |

A link records only what its source declares. Matching categories alone cannot prove a claim is plausible. The schema checks structure. The reader also checks local vocabulary, owner uniqueness, allowed qualifications and link endpoints. It refuses dangling, duplicate and reversed links. A missing fact stays missing.

A successful packet contains `kind: "expression"`, `profile: "omep/ten-1"`, the original `record`, ten `boxes` arrays and review flags. Assign category references in order, starting with `T1.1` for the first anatomical occurrence. Emit the item and any qualifier together, then process links in order. T9 stores `subjectRef` and either a qualifier value or a `targetRef`. T10 gives each claim a field path relative to the record, an owner, the declared origin and the English master edition. It also marks the claim unreviewed. The source locator is supplied by the caller.

- `render(packet, language)` regenerates the expected structure before display. It returns the complete expression, localized lines and separate label evidence. Display connections along with the lines. A bare list loses the links.
- `check_expression(trusted, candidate)` in Python and `checkExpression(trusted, candidate)` in JavaScript require internal consistency and exact agreement with an independently retained packet. A coherent rewrite passes internal checks alone. Keep the original outside the editing process.
- This is a strict comparison within one edition. Order, identifiers, source information and review fields must survive. Even a harmless reordering produces a hold. This preview does not decide whether differently structured statements are logically equivalent.

## Dictionary input for individual terms

`translate` and `verify` support simpler term and qualification requests. They do not encode links between items. Use `express` for a linked record.


```json
{
  "source": "en",
  "target": "es",
  "items": [
    {"id": "a", "concept": "asthma", "qualifier": "suspected"},
    {"id": "b", "concept": "pneumonia", "qualifier": "confirmed"}
  ]
}
```

The first T9 entry references `T2.1` with owner `a`. The second references `T2.2` with owner `b`. If someone moves “confirmed” onto asthma, both disease names still appear. Matching the words alone misses that change. The verifier compares by owner, concept and qualification so the change creates a hold.

## Dictionary integration contract

Supply one to 64 items. Each needs an opaque unique ID of 1–48 ASCII letters, digits, underscores or hyphens. Never put personal information in an ID. Use either `text` for a controlled string or `concept` with optional `qualifier` for an explicit choice. Extra fields, unsupported senses and duplicate owners stop the whole request. Text matching is case-sensitive with NFC and whitespace normalization. Use a single line and no more than 512 characters. JSON callers should reject duplicate keys before constructing objects.

- `needs_review` returns a draft. Show each `lines[].translation` with its `englishControl.text`, `definition` and optional `qualification`. Retain the original and boxes. `text` alone is a display convenience.
- `hold` returns a reason, null text and boxes, and no lines. Preserve the original in the calling application. Ask a reviewer who understands the source. Do not fall back to a nearest word.
- `matched_for_review` means the proposed controlled wording decoded to the expected meanings and owners. It makes no claim about fluency, medical truth or clinical appropriateness.
- All three outcomes carry `reviewRequired: true` and `allowAutomaticUse: false`. A missing or damaged pack can also produce a startup or integrity exception. Stop on errors.

T10 identifies the local packs, English master digest, input field and owner. An unreviewed label remains unreviewed when the clinical statement says “confirmed.” A source record may itself be mistaken. The hash helps identify an edition and detect accidental drift. It cannot authenticate a publisher or verify meaning.

## Model and data pipelines

Preserve the request and the returned record together. Train and evaluate with the owner bindings intact. Keep unfamiliar, unrecorded, denied, unknown and forgotten information separate. Never convert an empty category into a negative finding. When testing translation, use independent readers who cannot see the expected answer. Exclude private records from public examples and model prompts.

The protocol can express more than this limited reader implements. This release does not parse unrestricted text, temporal sequences, compound ownership, drug doses, units, laboratory values, code systems or multiple qualifiers on one item. Reject such inputs before reducing them to a supported label.
