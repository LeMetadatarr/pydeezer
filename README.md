# pydeezer
<!-- agent-hint
covers: what pydeezer is, how to install it and one first request
source: pydeezer/harvest/deezer_artists.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pydeezer harvests the artist catalogue of [Deezer](https://www.deezer.com) into a JSONL file. It asks the public Deezer API for one artist ID after the other. The request carries no key, but the terms reserve access to approved developers. It runs on the [harvestkit](https://github.com/LeMetadatarr/harvestkit) engine, which resumes an interrupted harvest.

It has no search or lookup client: it only harvests. The `pydeezer` package on PyPI, by another author, is a wrapper for the API.

## Terms

The [Deezer developer terms](https://developers.deezer.com/termsofuse) say:

- Access to the API "is reserved to Developers who have been expressly selected and approved by DEEZER".
- Use "is limited to the private, personal and non-commercial purpose(s) described and approved in its application to the Services" (III.1).
- "The Developer is not authorised to extract Content in order to make a separate database or to enable its users to do so." (III.4)
- "The Developer is not authorised either to make any local copy of any Content available through the Services or to enable users of the Webpage or Application to make local copies of Content." (III.4)
- "The Developer is not authorised to use any Content in connection with any artificial intelligence systems or large language models (including, without limitation, using Content as input or as AI training material)." (III.8)
- "The Developer is also not authorised to use the Service or enable users of the Webpage or Application to carry out text or data mining on any Content" (III.8)

A harvest makes a local copy and a database. Read the terms before you run one.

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
