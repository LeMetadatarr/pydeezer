# Dataset fields
<!-- agent-hint
covers: the fields of one row of deezer_artists.jsonl
source: pydeezer/harvest/deezer_artists.py:map_row
generated: no
verify: python docs/check_examples.py docs/dataset.md
see: harvest.md
-->

The harvester writes one flat JSON object for each artist to `<output>/deezer_artists.jsonl`.

## Example

```python
import json
from pathlib import Path
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.start = source.end = 27
source.run(Path("out"))
row = json.loads(Path("out/deezer_artists.jsonl").read_text("utf-8"))
print(*row, sep="\n")
```

```text
deezer_id
name
picture_url
nb_album
nb_fan
url
```

## Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `deezer_id` | integer | Deezer artist ID, the key for duplicates |
| `name` | string | Artist name |
| `picture_url` | string or `null` | Picture URL, the large size if Deezer gives one |
| `nb_album` | integer or `null` | Number of albums |
| `nb_fan` | integer or `null` | Number of fans |
| `url` | string or `null` | Deezer page of the artist |

The [publisher](harvest.md#publish-to-hugging-face) changes `deezer_id` to a string.

---
[← Run a harvest](harvest.md) · [Home](index.md)
