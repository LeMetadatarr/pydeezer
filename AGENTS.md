# pydeezer

Bulk harvester for the Deezer artist catalogue, on the harvestkit engine. The only interface to Deezer is its public API.

## Map

| Path | Holds |
| :--- | :--- |
| `pydeezer/harvest/deezer_artists.py` | Harvester by artist ID |
| `pydeezer/harvest/__init__.py` | The `pydeezer-harvest` command |
| `tests/test_harvest_schemas.py` | Row schema and cursor tests, offline |
| `docs/fixtures/` | Recorded or made-up responses for the examples of the docs |

## Commands

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow -e ".[test]"
pytest tests/ -q
git clone https://github.com/LeMetadatarr/.github ../.github  # once
python ../.github/scripts/check_examples.py
```

The examples of the README and `docs/` are checked by the shared checker in [LeMetadatarr/.github](https://github.com/LeMetadatarr/.github). CI calls it in `.github/workflows/docs.yml`. It answers requests from `docs/fixtures/responses.json`.

## Rules

- Tests and docs checks send no request to Deezer.
- `tests/test_harvest_schemas.py` asserts the row fields. Change `map_row` and the table in `docs/dataset.md` together.
- A harvester registers itself with `@register`, and `pydeezer/harvest/__init__.py` imports its module.
- Never edit `pydeezer/version.py` or `CHANGELOG.md`. The release workflows write them.
- Do not install or publish the PyPI name `pydeezer`. It belongs to another project.
