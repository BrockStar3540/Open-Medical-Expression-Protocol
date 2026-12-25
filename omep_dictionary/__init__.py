"""OMEP Dictionary. Controlled medical expressions for human review."""

from __future__ import annotations
import json, re, hashlib, unicodedata
from pathlib import Path
from functools import lru_cache
from copy import deepcopy

__version__ = "0.1.0"
PROFILE = "omep/ten-1"
ROOT = Path(__file__).parent / "packs"
PIN = "852bd5ca7e32d57d0f41b3f51d25cb7ec06794ab02c5c54fdadce36ddf1df3cb"
__all__ = [
    "express",
    "render",
    "check_expression",
    "translate",
    "verify",
    "about",
    "catalog",
    "languages",
]


def _read(file, digest):
    raw = file.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Pack integrity check failed")
    return json.loads(raw)


_INDEX = _read(ROOT / "index.json", PIN)
languages = tuple(_INDEX["sha256"])


def _normal(s):
    return " ".join(unicodedata.normalize("NFC", s).strip().split())


def _valid(k):
    return isinstance(k, str) and bool(re.fullmatch("[a-zA-Z0-9_-]{1,48}", k))


def _display(d, key, q):
    label = d["terms"][key]["label"]
    return (
        label
        if q is None
        else d["qualifiers"][q]["label"]
        + ("：" if d["language"] in ("zh", "ja") else ": ")
        + label
    )


@lru_cache(maxsize=18)
def _load(lang):
    if lang not in languages:
        raise ValueError("Unknown language")
    pack = _read(ROOT / (lang + ".json"), _INDEX["sha256"][lang])
    en = pack if lang == "en" else _load("en")[0]
    if (
        pack["role"] != ("master" if lang == "en" else "overlay")
        or pack["language"] != lang
        or pack["profile"] != PROFILE
        or pack["masterVersion"] != __version__
        or {**pack["about"], "plugin": _INDEX["about"]["plugin"]} != _INDEX["about"]
        or pack["review"] != "unreviewed"
        or (lang != "en" and pack["masterSha256"] != _INDEX["sha256"]["en"])
    ):
        raise ValueError("Pack and master mismatch")
    for group in ["terms", "qualifiers"]:
        if pack[group].keys() != en[group].keys():
            raise ValueError("Incomplete inventory")
        for key, x in pack[group].items():
            base = en[group][key]
            if x["english"] != base["label"] or x["definition"] != base["definition"]:
                raise ValueError("English reference mismatch")
    lookup = {}
    for key, base in en["terms"].items():
        for q in [None, *base["allowed"]]:
            for label in [pack["terms"][key]["label"], *pack["terms"][key]["aliases"]]:
                text = (
                    label
                    if q is None
                    else pack["qualifiers"][q]["label"]
                    + ("：" if lang in ("zh", "ja") else ": ")
                    + label
                )
                name = _normal(text)
                if not name or (name in lookup and lookup[name] != (key, q)):
                    raise ValueError("Ambiguous expression")
                lookup[name] = (key, q)
    return pack, lookup


def about(language="en"):
    """Project metadata. No external requests."""
    p = _load(language)[0]
    return {
        **p["about"],
        "language": language,
        "role": p["role"],
        "version": p["version"],
        "masterVersion": p["masterVersion"],
        "review": p["review"],
    }


def catalog(language="en"):
    """Return a detached copy. Local edits cannot change the English master."""
    return deepcopy(_load(language)[0])


def _hold(reason):
    return dict(
        status="hold",
        reason=reason,
        reviewRequired=True,
        allowAutomaticUse=False,
        text=None,
        lines=[],
        boxes=None,
    )


def _parse(item, lookup):
    if set(item) == {"id", "text"}:
        t = item["text"]
        if isinstance(t, str) and len(t) <= 512 and "\n" not in t and "\r" not in t:
            return lookup.get(_normal(t))
    elif set(item) in ({"id", "concept"}, {"id", "concept", "qualifier"}):
        k = item["concept"]
        q = item.get("qualifier")
        en = _load("en")[0]
        if (
            isinstance(k, str)
            and k in en["terms"]
            and (q is None or q in en["terms"][k]["allowed"])
        ):
            return k, q
    return None


def translate(request, target=None, source="en"):
    """Translate one exact catalog string or a batch of explicitly identified items."""
    if isinstance(request, str):
        request = dict(source=source, target=target, items=[dict(id="1", text=request)])
    elif target is not None or source != "en":
        return _hold("invalid_request")
    if not isinstance(request, dict) or set(request) != {"source", "target", "items"}:
        return _hold("invalid_request")
    src, dst, items = (request[k] for k in ("source", "target", "items"))
    if src not in languages or dst not in languages:
        return _hold("unsupported_language")
    if not isinstance(items, list) or not 1 <= len(items) <= 64:
        return _hold("invalid_items")
    en = _load("en")[0]
    local, index = _load(src)
    out = _load(dst)[0]
    seen = set()
    lines = []
    boxes = {f"T{i}": [] for i in range(1, 11)}

    def emit(tag, owner, field, **data):
        ref = tag + "." + str(len(boxes[tag]) + 1)
        boxes[tag].append(dict(ref=ref, owner=owner, field=field, **data))
        boxes["T10"].append(
            dict(
                claim=ref,
                owner=owner,
                field=field,
                method="controlled_lookup",
                verification="unreviewed",
                source=src,
                target=dst,
                sourceRelease=local["version"],
                targetRelease=out["version"],
                masterRelease=en["version"],
                masterSha256=_INDEX["sha256"]["en"],
            )
        )
        return ref

    for item in items:
        if (
            not isinstance(item, dict)
            or not _valid(item.get("id"))
            or item["id"] in seen
        ):
            return _hold("invalid_owner")
        owner = item["id"]
        seen.add(owner)
        pair = _parse(item, index)
        if not pair:
            return _hold("unsupported_expression")
        k, q = pair
        control = en["terms"][k]
        label = _display(out, k, q)
        field = "text" if "text" in item else "concept"
        ref = emit(control["category"], owner, field, concept=k)
        if q is not None:
            emit(
                "T9",
                owner,
                "text" if field == "text" else "qualifier",
                subjectRef=ref,
                predicate="qualified_by",
                value=q,
            )
        lines.append(
            dict(
                id=owner,
                concept=k,
                qualifier=q,
                sourceText=item.get("text", _display(local, k, q)),
                translation=label,
                englishControl=dict(
                    text=_display(en, k, q),
                    definition=control["definition"],
                    qualification=en["qualifiers"][q]["definition"] if q else None,
                ),
            )
        )
    return dict(
        profile=PROFILE,
        version=__version__,
        source=src,
        target=dst,
        status="needs_review",
        reviewRequired=True,
        allowAutomaticUse=False,
        text="\n".join(x["translation"] for x in lines),
        lines=lines,
        boxes=boxes,
    )


def verify(request, proposed):
    """Read target strings again and compare by owner. A match still needs human review."""
    a = translate(request)
    if a["status"] == "hold":
        return a
    if not isinstance(proposed, list) or any(
        not isinstance(x, dict) or set(x) != {"id", "text"} for x in proposed
    ):
        return _hold("invalid_candidate")
    b = translate(dict(source=a["target"], target="en", items=proposed))
    if b["status"] == "hold":
        return b

    def facts(v):
        return {x["id"]: (x["concept"], x["qualifier"]) for x in v["lines"]}

    if facts(a) != facts(b):
        return _hold("meaning_or_owner_changed")
    return dict(
        status="matched_for_review", reviewRequired=True, allowAutomaticUse=False
    )


# The wire form has no destination language. Catalog keys are local to this profile.
LINKS = {
    "located_at": ("T3", "T1"),
    "uses_device": ("T4", "T6"),
    "care_setting": ("T4", "T7"),
    "involves_substance": ("T4", "T5"),
    "observed_in": ("T3", "T8"),
}


def express(record):
    """Bind occurrences and typed links to the declared source without translating them."""
    if not isinstance(record, dict) or set(record) != {"origin", "items", "links"}:
        return _hold("invalid_record")
    origin, items, links = record["origin"], record["items"], record["links"]
    if (
        not isinstance(origin, dict)
        or set(origin) != {"source", "release", "id"}
        or not all(_valid(k) for k in origin.values())
    ):
        return _hold("invalid_origin")
    if (
        not isinstance(items, list)
        or not 1 <= len(items) <= 64
        or not isinstance(links, list)
        or len(links) > 128
    ):
        return _hold("invalid_record")
    en = _load("en")[0]
    boxes = {f"T{i}": [] for i in range(1, 11)}
    refs = {}
    seen = set()

    def emit(tag, owner, field, **values):
        ref = tag + "." + str(1 + len(boxes[tag]))
        boxes[tag].append(dict(ref=ref, owner=owner, field=field, **values))
        boxes["T10"].append(
            dict(
                claim=ref,
                owner=owner,
                field=field,
                origin=dict(origin),
                method="declared",
                verification="unreviewed",
                masterRelease=en["version"],
                masterSha256=_INDEX["sha256"]["en"],
            )
        )
        return ref

    for n, item in enumerate(items):
        if not isinstance(item, dict) or "text" in item:
            return _hold("invalid_item")
        owner = item.get("id")
        if not _valid(owner) or owner in refs:
            return _hold("invalid_owner")
        pair = _parse(item, {})
        if not pair:
            return _hold("unsupported_expression")
        key, q = pair
        ref = emit(
            en["terms"][key]["category"], owner, f"/items/{n}/concept", concept=key
        )
        refs[owner] = ref
        if q is not None:
            emit(
                "T9",
                owner,
                f"/items/{n}/qualifier",
                subjectRef=ref,
                predicate="qualified_by",
                value=q,
            )
    for n, link in enumerate(links):
        if (
            not isinstance(link, dict)
            or set(link) != {"subject", "predicate", "target"}
            or not all(_valid(k) for k in link.values())
        ):
            return _hold("invalid_link")
        a, r, b = (link[k] for k in ("subject", "predicate", "target"))
        if (
            a not in refs
            or b not in refs
            or LINKS.get(r) != (refs[a].split(".")[0], refs[b].split(".")[0])
            or (a, r, b) in seen
        ):
            return _hold("invalid_link")
        seen.add((a, r, b))
        emit("T9", a, f"/links/{n}", subjectRef=refs[a], predicate=r, targetRef=refs[b])
    return dict(
        profile=PROFILE,
        kind="expression",
        record=deepcopy(record),
        boxes=boxes,
        status="needs_review",
        reviewRequired=True,
        allowAutomaticUse=False,
    )


def _consistent(packet):
    if not isinstance(packet, dict) or packet.get("kind") != "expression":
        return False
    fresh = express(packet.get("record"))
    if fresh["status"] == "hold":
        return False
    try:
        return json.dumps(packet, sort_keys=True, allow_nan=False) == json.dumps(
            fresh, sort_keys=True, allow_nan=False
        )
    except (TypeError, ValueError, RecursionError):
        return False


def check_expression(trusted, candidate):
    """Require exact agreement with an independently retained original."""
    if not _consistent(trusted) or not _consistent(candidate):
        return _hold("invalid_packet")
    if trusted != candidate:
        return _hold("expression_changed")
    return dict(
        status="matched_for_review", reviewRequired=True, allowAutomaticUse=False
    )


def render(packet, language):
    """Render occurrence labels and preserve the complete graph, never a flattened sentence."""
    if not _consistent(packet):
        return _hold("invalid_packet")
    r = translate(dict(source="en", target=language, items=packet["record"]["items"]))
    if r["status"] == "hold":
        return r
    return dict(
        status="needs_review",
        reviewRequired=True,
        allowAutomaticUse=False,
        language=language,
        expression=deepcopy(packet),
        lines=r["lines"],
        labelEvidence=r["boxes"]["T10"],
    )
