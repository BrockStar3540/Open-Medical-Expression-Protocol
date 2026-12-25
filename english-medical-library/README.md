# English Medical Library

Search 574,120 publisher identifiers and preferred names from 12 sources. The original spelling, ID and source are preserved. [Publisher credits and terms](ATTRIBUTION.md) and [source manifest](sources.json) travel with the inventory.

From the repository root, use Python 3.11 or later.

~~~sh
python3 library.py --check
python3 library.py "heart"
python3 library.py HGNC:1100
python3 python-bot/browse.py
~~~

Exact identifiers and names come first. The search returns up to 20 candidates. Confirm identity against the publisher before use. Names alone do not establish equivalence, meaning, diagnosis, safety or approval. No account or internet connection is needed. Keep personal information out of browser searches.
