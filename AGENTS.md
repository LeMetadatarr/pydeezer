# pydeezer

Bulk harvester for the Deezer artist catalogue, on the harvestkit engine. The only interface to Deezer is its public API.

## Map

| Path | Holds |
| :--- | :--- |
| `pydeezer/harvest/deezer_artists.py` | Harvester by artist ID |
| `pydeezer/harvest/__init__.py` | The `pydeezer-harvest` command |
| `tests/test_harvest_schemas.py` | Row schema and cursor tests, offline |
| `docs/check_examples.py` | Runs the examples of the docs on `docs/fixtures/responses.json` |

## Commands

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
pytest tests/ -q
python docs/check_examples.py README.md docs/*.md
```

## Rules

- Tests and docs checks send no request to Deezer.
- `tests/test_harvest_schemas.py` asserts the row fields. Change `map_row` and the table in `docs/dataset.md` together.
- A harvester registers itself with `@register`, and `pydeezer/harvest/__init__.py` imports its module.
- Never edit `pydeezer/version.py` or `CHANGELOG.md`. The release workflows write them.
- Do not install or publish the PyPI name `pydeezer`. It belongs to another project.
