# pydeezer documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: python docs/check_examples.py docs/index.md
see: ../README.md
-->

pydeezer turns a range of Deezer artist IDs into a JSONL file that you can resume.

## Quickstart

```bash
git clone https://github.com/LeMetadatarr/pydeezer
cd pydeezer
uv venv
uv pip install --prerelease=allow .
```

```python
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.end = 27
rows, cursor = source.fetch(27)
print(rows[0]["name"], rows[0]["nb_fan"])
```

```text
Daft Punk 5262683
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Run a harvest](harvest.md) | Commands, options, resume, errors and publication |
| [Dataset fields](dataset.md) | The name, type and meaning of each field |
