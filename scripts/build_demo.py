"""Bundle the live web implementation and local assets into one offline HTML file."""

from pathlib import Path
import json, sys, re, base64

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omep_dictionary import languages, catalog

site = (ROOT / "scripts/demo.template.html").read_text()


def inline(pattern, v):
    global site
    if pattern not in site:
        raise ValueError("Expected asset declaration missing")
    site = site.replace(pattern, v)


inline(
    '<link rel="stylesheet" href="assets/theme.css">',
    "<style>" + (ROOT / "assets/theme.css").read_text() + "</style>",
)
for name in ["favicon", "logo-light", "mark-dark"]:
    f = "assets/" + name + ".svg"
    inline(
        f,
        "data:image/svg+xml;base64,"
        + base64.b64encode((ROOT / f).read_bytes()).decode(),
    )
core = (ROOT / "js/core.mjs").read_text()


def embed(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).replace(
        "<", "\\u003c"
    )


packs = {l: catalog(l) for l in languages}
index = json.loads((ROOT / "omep_dictionary/packs/index.json").read_bytes())
inline(
    'import {loadOMEP} from "./js/browser.mjs";',
    core
    + "\nasync function loadOMEP(){return createTranslator("
    + embed(index)
    + ","
    + embed(packs)
    + ")}",
)
site = re.sub('<meta property="og:image"[^>]*>', "", site)
if "--write" in sys.argv:
    (ROOT / "index.html").write_text(site)
elif (ROOT / "index.html").read_text() != site:
    raise SystemExit("Run python scripts/build_demo.py --write to refresh index.html")
dest = ROOT / "dist"
dest.mkdir(exist_ok=True)
for name in ("index.html", "dictionary.html", "LICENSING.md"):
    (dest / name).write_bytes((ROOT / name).read_bytes())
