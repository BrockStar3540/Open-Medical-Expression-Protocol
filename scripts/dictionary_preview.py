"""Render the README, GitHub file-finder pages and browser page from the pinned English plugin."""

import base64, json, re
from html import escape
from omep_dictionary import catalog, translate

START = "<!-- OMEP:BEGIN DICTIONARY -->"
END = "<!-- OMEP:END DICTIONARY -->"


def render_dictionary(root):
    outputs = {}
    en = catalog("en")
    terms = en["terms"]

    def filename(k):
        if not re.fullmatch(r"[a-z0-9_]+", k):
            raise ValueError("Unsafe concept slug")
        return "dictionary/" + k.replace("_", "-") + ".md"

    def icon(name):
        return (
            "data:image/svg+xml;base64,"
            + base64.b64encode(
                (root / "assets" / (name + ".svg")).read_bytes()
            ).decode()
        )

    def embed(data):
        return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
            "<", "\\u003c"
        )

    index = json.loads((root / "omep_dictionary/packs/index.json").read_bytes())
    index["sha256"] = {"en": index["sha256"]["en"]}
    template = (root / "scripts/dictionary.template.html").read_text()
    for slot, body in {
        "ENGINE": (root / "js/core.mjs").read_text(),
        "INDEX": embed(index),
        "PACK": embed(en),
        "ICON": icon("favicon"),
        "LOGO": icon("logo-light"),
    }.items():
        template = template.replace("@@" + slot + "@@", body)
    outputs[root / "dictionary.html"] = template

    def label(k):
        return escape(terms[k]["label"])

    def link(k, prefix=""):
        return "[" + label(k) + "](" + prefix + filename(k) + ")"

    def tag(k):
        c = terms[k]["category"]
        return c + " · " + en["categories"][c]

    def variants(k):
        result = []
        for q in terms[k]["allowed"]:
            record = translate(
                dict(
                    source="en",
                    target="en",
                    items=[dict(id="term1", concept=k, qualifier=q)],
                )
            )
            if record["status"] != "needs_review":
                raise ValueError(k)
            result.append((record["text"], en["qualifiers"][q]["definition"]))
        return result

    names = sorted(terms, key=lambda k: label(k).lower())
    for i, k in enumerate(names):
        d = terms[k]
        body = [
            "[← Back to OMEP](../README.md#try-the-english-dictionary) · [Browse all terms](README.md)",
            "",
            "# " + label(k),
            "",
            "**" + tag(k) + "** · English control",
            "",
            d["definition"],
            "",
        ]
        if d["aliases"]:
            body.extend(["**Search aliases**  " + " · ".join(d["aliases"]), ""])
        body.extend(["## T9 · Logic and relationships", ""])
        if d["allowed"]:
            body.extend(["| Expression | Meaning of the qualification |", "|---|---|"])
            body.extend("| " + a + " | " + b + " |" for a, b in variants(k))
        else:
            body.append("This example has no listed qualifiers.")
        body.extend(
            [
                "",
                "## T10 · Evidence and provenance",
                "",
                "OMEP English practice vocabulary "
                + en["version"]
                + " · `demo:"
                + k
                + "` · [English source](../omep_dictionary/packs/en.json)",
                "",
                "Review required. This teaching entry cannot establish a clinical fact.",
                "",
                "**Previous**  "
                + link(names[i - 1], "../")
                + " &nbsp; · &nbsp; **Next**  "
                + link(names[(i + 1) % len(names)], "../"),
                "",
                "Designed by Carl B. Brock, BrockStar Media Corp (2026).",
            ]
        )
        outputs[root / filename(k)] = "\n".join(body) + "\n"
    listing = [
        "# English dictionary · practice index",
        "",
        "[Back to OMEP](../README.md) · [Interactive search instructions](../docs/try-dictionary.md)",
        "",
        "Choose a term to explore its English definition, qualifications and evidence. These unreviewed examples come from the pinned English plugin.",
        "",
        "| Term | Category | English control |",
        "|---|---|---|",
    ]
    listing.extend(
        "| " + link(k, "../") + " | " + tag(k) + " | " + terms[k]["definition"] + " |"
        for k in names
    )
    outputs[root / "dictionary/README.md"] = "\n".join(listing) + "\n"
    intro = [
        START,
        "## Try the English dictionary",
        "",
        "**Look up a term here.** Expand an example, or press <kbd>t</kbd> on the repository home page and type `headache` to find its entry.",
        "",
    ]
    for k in ["asthma", "knee", "insulin"]:
        d = terms[k]
        intro.extend(
            [
                "<details>",
                "<summary><strong>"
                + label(k)
                + "</strong> &nbsp; · &nbsp; "
                + tag(k)
                + "</summary>",
                "",
                "**English control** &nbsp; " + d["definition"],
                "",
                "| Expression | T9 · What changes |",
                "|---|---|",
            ]
        )
        intro.extend("| " + a + " | " + b + " |" for a, b in variants(k)[:2])
        intro.extend(
            [
                "",
                "[All qualifications and T10 evidence](" + filename(k) + ")",
                "",
                "</details>",
                "",
            ]
        )
    intro.extend(
        [
            "<details>",
            "<summary><strong>Browse all "
            + str(len(names))
            + " practice terms by category</strong></summary>",
            "",
            "| Category | Select a term |",
            "|---|---|",
        ]
    )
    for code, title in en["categories"].items():
        keys = [k for k in names if terms[k]["category"] == code]
        if keys:
            intro.append(
                "| " + code + " · " + title + " | " + " · ".join(map(link, keys)) + " |"
            )
    intro.extend(
        [
            "",
            "T9 links each qualifier to the term it modifies. T10 records the source and review status.",
            "",
            "</details>",
            "",
            "[**Open interactive search**](dictionary.html) &nbsp; · &nbsp; [How to open it](docs/try-dictionary.md) &nbsp; · &nbsp; [A–Z index](dictionary/README.md) &nbsp; · &nbsp; [English plugin](english-dictionary-pluggin/)",
            "",
            "The interactive preview has "
            + str(len(names))
            + " unreviewed English examples. Search 574,120 publisher IDs in the separate [local library](english-medical-library/). No patient information is needed.",
            END,
        ]
    )
    page = root / "README.md"
    before, after = page.read_text().split(START)
    after = after.split(END, 1)[1]
    outputs[page] = before + "\n".join(intro) + after
    return outputs
