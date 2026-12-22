# Dataset fields
<!-- agent-hint
covers: the fields of one row of deezer_artists.jsonl
source: pydeezer/harvest/deezer_artists.py:map_row
generated: no
verify: python ../.github/scripts/check_examples.py
see: harvest.md
-->

The harvester writes one flat JSON object for each artist to `<output>/deezer_artists.jsonl`.

## Example

The example outputs come from a made-up response, for an artist that does not exist.

```python
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.end = 1001
rows, _ = source.fetch(1001)
print(rows[0]["deezer_id"], rows[0]["picture_url"])
```

```text
1001 https://example.invalid/artist-big.jpg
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
