# Check the free tools

Use Python 3.11 or 3.12 and Node 20 or later. From the root of a clean extraction run the following.

~~~sh
python3 library.py --check
python3 tests/check_lookup.py
python3 scripts/check_packs.py
python3 scripts/plugin_folders.py --check
python3 -m unittest discover -s tests
npm test
PYTHONPATH=. python3 tests/parity.py
python3 scripts/build_demo.py
python3 scripts/build_plugins.py en es
~~~

Use only synthetic records. The local redaction browser test requires Pillow, Playwright, Chromium and a local test font. Set CHROMIUM and RDACTOR_TEST_FONT to their paths and run python3 tests/rdactor_browser.py. Use [the build notes](release.md) for optional components.
