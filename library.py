"""Lookup English medical publisher names by ID or name, using the bundled source manifest."""

import gzip, hashlib, io, json, unicodedata
from pathlib import Path

MANIFEST = Path(__file__).parent / "english-medical-library/sources.json"


def _rows():
    data = MANIFEST.read_bytes()
    if hashlib.sha256(data).hexdigest() != "7739145c3e3887ee3abf0d9df2f4ea6bc576f09283703a94f60e8411d09ee027":
        raise ValueError("Unknown English library edition")
    providers = json.loads(data)
    if len(providers) != 12:
        raise ValueError("Expected 12 publishers")
    count, seen = 0, set()
    for ns, meta in providers.items():
        path = MANIFEST.parent / (meta["file"] + ".gz")
        raw = gzip.decompress(path.read_bytes())
        if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
            raise ValueError("Name pack checksum mismatch")
        lines = io.BytesIO(raw)
        before=count
        for line in lines:
            ref, name = json.loads(line)
            if ref in seen or not ref.startswith(ns + ":") or not name.strip():
                raise ValueError("Invalid row")
            # Normalize for lookup
            norm = " ".join(unicodedata.normalize("NFC", name).split())
            seen.add(ref)
            yield (ref,name,meta["authority"],norm.casefold())
            count += 1
        if count-before != meta["count"]: raise ValueError("Publisher count mismatch")
    if count != 574120:
        raise ValueError("Unexpected record count")


def lookup(query,rows=None):
    term = " ".join(unicodedata.normalize("NFC",query).split()).lstrip("@").casefold()
    if not term or len(term)>160:raise ValueError("Use a name or ID of up to 160 characters")
    matches=[[],[],[]]
    for ref,name,authority,norm in (_rows() if rows is None else rows):
        score=0 if ref.casefold()==term else 1 if norm==term else 2 if term in norm else None
        if score is not None and len(matches[score])<20:
            matches[score].append((ref,name,authority))
    return sum(matches,[])[:20]

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check",action="store_true")
    group.add_argument("query",nargs="?")
    args=parser.parse_args()
    if args.check:
        print(sum(1 for row in _rows()),"publisher IDs verified across 12 sources")
    else:
        try:results=lookup(args.query)
        except ValueError as e:parser.error(str(e))
        for ref,title,author in results:print(ref,title,author,sep=" · ")
        if not results:print("No matching reference in this edition.")
