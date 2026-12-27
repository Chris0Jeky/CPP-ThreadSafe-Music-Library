"""Cross-check C++ import/export against Python's independent JSON implementation."""
import json
from pathlib import Path
import subprocess
import sys

tracks = [
    {"title": title, "artist": "Beyonc\u00e9", "duration": 180,
     "album": "Album } { \\\"\n" + title, "genre": title}
    for title in ["Caf\u00e9", "\u0218tiin\u021b\u0103", "\u041c\u0443\u0437\u044b\u043a\u0430",
                  "\u97f3\u697d", "\U0001f3b5", "A } B", "{live}", 'quote " slash \\']
]
source = Path("interop-input.json")
destination = Path("interop-output.json")
try:
    for ascii_only in (True, False):
        source.write_text(json.dumps(tracks, ensure_ascii=ascii_only), encoding="utf-8")
        subprocess.run([sys.argv[1], str(source), str(destination)], check=True)
        actual = json.loads(destination.read_text(encoding="utf-8"))
        assert actual == tracks, (actual, tracks)
    # All combinations of nullable metadata normalize to omission. Use Python's
    # encoder for the inputs and its parser to check the C++ output independently.
    optional = {"album": "collection", "genre": "tag", "year": 2001, "play_count": 3, "rating": 3.5}
    rows = []
    for mask in range(1 << len(optional)):
        row = {"title": f"fixture{mask}", "artist": "synthetic", "duration": 123}
        row.update({key: value if mask & (1 << i) else None
                    for i, (key, value) in enumerate(optional.items())})
        rows.append(row)
    source.write_text(json.dumps(rows), encoding="utf-8")
    subprocess.run([sys.argv[1], str(source), str(destination)], check=True)
    actual = json.loads(destination.read_text(encoding="utf-8"))
    expected = [{key: value for key, value in row.items() if value is not None} for row in rows]
    assert actual == expected, (actual, expected)
finally:
    source.unlink(missing_ok=True)
    destination.unlink(missing_ok=True)
