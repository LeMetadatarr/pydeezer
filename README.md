# pydeezer
<!-- agent-hint
covers: what pydeezer is, how to install it and one first request
source: pydeezer/harvest/deezer_artists.py, pyproject.toml
generated: no
verify: python docs/check_examples.py README.md
see: docs/index.md
-->

pydeezer harvests the artist catalogue of [Deezer](https://www.deezer.com) into a JSONL file. It asks the public Deezer API for one artist ID after the other, and needs no key. It runs on the [harvestkit](https://github.com/LeMetadatarr/harvestkit) engine, which resumes an interrupted harvest.

The [Deezer developer terms](https://developers.deezer.com/termsofuse) (section III, 4) prohibit a local copy or a separate database of Deezer content. Read the terms before you harvest.

## Install

Install from a clone. The `pydeezer` package on PyPI is a different project.

```bash
git clone https://github.com/LeMetadatarr/pydeezer
cd pydeezer
uv venv
uv pip install --prerelease=allow .
```

## Quickstart

```python
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.end = 27
rows, cursor = source.fetch(27)
print(rows[0]["name"], rows[0]["nb_album"], rows[0]["url"])
print(cursor)
```

```text
Daft Punk 38 https://www.deezer.com/artist/27
None
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Run a harvest](docs/harvest.md) | Commands, options, resume, errors |
| [Dataset fields](docs/dataset.md) | The fields of each row |

## License

Apache-2.0
