"""Download the two vocabularies the co-pilot's alignment check reads (Chapter 17).

They are not stored in this repository because they belong to their publishers:
  gist core     - Semantic Arts, https://github.com/semanticarts/gist (develop branch, as used in the book)
  schema.org    - release 29.4, https://schema.org (Creative Commons Attribution-ShareAlike 3.0)
Run once:  python vocab/get_vocab.py
"""
import urllib.request
from pathlib import Path
HERE = Path(__file__).parent
FILES = {
    "gistCore.ttl": "https://raw.githubusercontent.com/semanticarts/gist/develop/ontologies/gistCore.ttl",
    "schemaorg.ttl": "https://raw.githubusercontent.com/schemaorg/schemaorg/main/data/releases/29.4/schemaorg-current-https.ttl",
}
for name, url in FILES.items():
    target = HERE / name
    if target.exists():
        print(f"{name}: already present"); continue
    print(f"Downloading {name} ...")
    urllib.request.urlretrieve(url, target)
    print(f"  {target.stat().st_size:,} bytes")
