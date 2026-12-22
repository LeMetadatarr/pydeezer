# pydeezer
<!-- agent-hint
covers: what pydeezer is, how to install it and one first request
source: pydeezer/harvest/deezer_artists.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pydeezer harvests the artist catalogue of [Deezer](https://www.deezer.com) into a JSONL file. It asks the public Deezer API for one artist ID after the other. The request carries no key. It runs on the [harvestkit](https://github.com/LeMetadatarr/harvestkit) engine, which resumes an interrupted harvest.

It has no search or lookup client: it only harvests. The `pydeezer` package on PyPI, by another author, is a wrapper for the API.

You are responsible for the terms of [Deezer](https://developers.deezer.com/termsofuse).

## Install

You need Python 3.11 or later. Install from a clone. Do not install `pydeezer` from PyPI: that is the other project.

```bash
git clone https://github.com/LeMetadatarr/pydeezer
cd pydeezer
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Quickstart

```python
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.end = 999999999999
rows, cursor = source.fetch(999999999999)
print(rows[0]["name"], rows[0]["url"])
print(cursor)
```

```text
Example Artist https://www.deezer.com/artist/999999999999
None
```

The artist ID `999999999999` and the response for it are made up.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Run a harvest](docs/harvest.md) | Commands, options, resume, errors |
| [Dataset fields](docs/dataset.md) | The fields of each row |

## License

Apache-2.0
