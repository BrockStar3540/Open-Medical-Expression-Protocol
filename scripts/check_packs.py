"""Check the public pack inventory. Optionally pin edited overlays to the fixed master."""

from pathlib import Path
import json, re, hashlib, sys, unicodedata

ROOT = Path(__file__).resolve().parents[1]
p = ROOT / "omep_dictionary" / "packs"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), "Duplicate JSON key")
    return d


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def valid(s):
    return (
        type(s) is str
        and 0 < len(s) < 300
        and s == " ".join(unicodedata.normalize("NFC", s).split())
        and all(unicodedata.category(c) != "Cc" for c in s)
    )


def main():
    index = p / "index.json"
    old = index.read_bytes()
    cfg = load(index)
    en = load(p / "en.json")
    pin = cfg["sha256"]["en"]
    require(
        pin == digest((p / "en.json").read_bytes()),
        "English changed. Create a new master release separately.",
    )
    files = {x.stem: x for x in p.glob("*.json") if x != index}
    require(not (set(cfg["sha256"]) - set(files)), "An installed language is missing")
    hashes = {}
    for l, path in sorted(files.items()):
        x = load(path)
        hashes[l] = digest(path.read_bytes())
        if l == "en":
            continue
        require(
            re.fullmatch("[a-z]{2,3}", l)
            and x["language"] == l
            and x["role"] == "overlay",
            "Invalid locale",
        )
        require(
            set(x) == set(en) | {"masterSha256"} and x["masterSha256"] == pin,
            "Incorrect master",
        )
        require(
            x["review"] == "unreviewed"
            and {**x["about"], "plugin": cfg["about"]["plugin"]} == cfg["about"]
            and re.fullmatch("OMEP English/[a-zA-Z ]+ Plugin", x["about"]["plugin"])
            and x["profile"] == en["profile"]
            and x["masterVersion"] == en["version"],
            "Invalid pack header",
        )
        require(
            valid(x["name"]) and re.fullmatch(r"\d+\.\d+\.\d+", x["version"]),
            "Name or release missing",
        )
        require(
            set(x["categories"]) == set(en["categories"])
            and all(map(valid, x["categories"].values())),
            "Invalid categories",
        )
        for group in ("terms", "qualifiers"):
            require(
                set(x[group]) == set(en[group]), "Inventory differs from the master"
            )
            for k, v in x[group].items():
                require(
                    set(v) == set(en[group][k]) - {"category", "allowed"}
                    and all(v[m] == en[group][k][m] for m in ("english", "definition")),
                    "English control changed",
                )
                require(
                    valid(v["label"])
                    and type(v.get("aliases", [])) is list
                    and all(map(valid, v.get("aliases", []))),
                    "Check label text",
                )
        seen = {}
        for k, t in en["terms"].items():
            for q in [None, *t["allowed"]]:
                for word in [x["terms"][k]["label"], *x["terms"][k]["aliases"]]:
                    name = (
                        x["qualifiers"][q]["label"]
                        + ("：" if l in ("zh", "ja") else ": ")
                        if q
                        else ""
                    ) + word
                    require(
                        seen.setdefault(name, (k, q)) == (k, q), "Ambiguous expression"
                    )
    if sys.argv[1:] == ["--pin-overlays"]:
        if hashes == cfg["sha256"]:
            return
        cfg["sha256"] = hashes
        new = (json.dumps(cfg, ensure_ascii=False, indent=2) + "\n").encode()
        sources = [ROOT / "js/core.mjs", p.parent / "__init__.py"]
        require(
            all(digest(old) in f.read_text() for f in sources),
            "Release pins have drifted",
        )
        for f in sources:
            f.write_text(f.read_text().replace(digest(old), digest(new)))
        index.write_bytes(new)
    else:
        require(
            hashes == cfg["sha256"],
            "Unpinned pack. Review the diff before running --pin-overlays.",
        )
    print("Verified", len(files), "packs. English master", pin)


if __name__ == "__main__":
    main()
