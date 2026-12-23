# Run a harvest
<!-- agent-hint
covers: how to harvest Deezer artists, resume a run, set HTTP options and read errors
source: pydeezer/harvest/__init__.py:main, pydeezer/harvest/deezer_artists.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

This page gets Deezer artists into a JSONL file, from the command line or from Python. The request carries no key.

## Example

This run asks for one ID. The artist ID `999999999999` and the response for it are made up.

```python
from pathlib import Path
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.start = source.end = 999999999999
total = source.run(Path("out"))
print(total)
print(Path("out/deezer_artists_checkpoint.json").read_text())
```

```text
1
{"cursor": null, "total": 1, "size": 194, "dataset": "deezer_artists", "added": 1, "options": {"start": "999999999999", "end": "999999999999"}}
```

## Steps

1. List the harvesters.

```bash
pydeezer-harvest --list
```

```text
deezer_artists
```

2. Harvest a range of IDs.

```bash
pydeezer-harvest deezer_artists --start 1 --end 5000 --output data
```

The rows go to `data/deezer_artists.jsonl`. An ID without an artist gives no row. A request that fails is tried again (see [Errors](#errors)).

## Options

| Option | Default | Effect |
| :--- | :--- | :--- |
| `--output DIR` | `~/.cache/metadatarr/scrapers` | Directory of the data file and the checkpoint |
| `--start ID` | `1` | First artist ID of a run without a checkpoint |
| `--end ID` | `2000000` | Last artist ID |
| `--delay SECONDS` | `1.0` | Minimum time between requests |
| `--limit N` | `0` (no limit) | Stop after the batch that brings the file to `N` rows |
| `-v` | off | Debug log |

One batch is 1000 IDs, so it takes at least 1000 times the delay. `--limit` does not stop a batch.

## Python calls

| Call | Returns |
| :--- | :--- |
| `source.run(output_dir, limit=0)` | The number of rows in the data file. `output_dir` is a `pathlib.Path`, and `limit` is keyword-only |
| `source.fetch(cursor)` | `(rows, next_cursor)` for the batch that starts at ID `cursor`. `next_cursor` is `None` at the end |
| `source.initial_cursor()` | The value of `source.start` |

Set `source.start` and `source.end` before the call.

## Resume

The harvester writes the rows and the checkpoint, `deezer_artists_checkpoint.json`, after each batch. Run the same command again to continue.

- An interrupted batch leaves no rows, and the next run asks for all its IDs again.
- A checkpoint replaces `--start`. Use another `--output` directory for another range.
- A run after a complete harvest fetches nothing until you delete the checkpoint file, also with another `--start` or `--end`. The harvester adds no `deezer_id` a second time.
- `--refresh` collects the range again and replaces the dataset. When IDs of the old file are not in the new one and `--start` or `--end` differ, the old file stays as `deezer_artists.jsonl.kept-1`, or the next free number, with a warning. With the same `--start` and `--end`, an artist that Deezer removed is dropped and no old file stays.
- For a folder of harvestkit 0.1.4a1, or one with a failed ID, the first `--refresh` can add the old rows to the new file and keep no copy, as the [run page of harvestkit](https://github.com/LeMetadatarr/harvestkit/blob/dev/docs/run.md) says.

## Proxy and user agent

```python
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource(delay=2.0)
source.user_agent = "my-app/1.0"  # set it before the first session() call
source.session().proxies.update({"https": "http://127.0.0.1:3128"})
```

`source.session()` returns the `requests.Session` that sends each request. The timeout of a request is `source.timeout`, 20 seconds by default.

## Errors

The harvester skips an ID only when Deezer answers `error.code` 800 (no data) or gives an artist without a name. All other failures get 4 attempts (`source.max_retries`), with waits of 10, 20 and 30 seconds:

| Failure | Error of the attempts |
| :--- | :--- |
| Network error or timeout | An exception of `requests` |
| HTTP error status | `requests.HTTPError` |
| Another `error` object, for example a quota limit | `RuntimeError` |
| A reply that is not an artist | An exception of the parser or `KeyError` |

Each failure goes to the log. An ID that still fails goes into the checkpoint, and the run continues. A warning at the end names the failed IDs, and the next run fetches them again. After 5 failed IDs in a row the run writes its rows and stops with the error of the last one. The number 5 is a choice of this harvester: it takes such a row to mean that the service is down. `source.max_retries = 0` means one attempt.

Deezer sets [rate limits](https://developers.deezer.com/termsofuse), so keep the default delay.

An unknown harvester name gives exit code 2.

## Publish to Hugging Face

The `hf` extra installs the publisher of harvestkit. `--dry-run` builds the dataset and uploads nothing.

```bash
uv pip install --prerelease=allow ".[hf]"
python -m harvestkit.publish --name deezer_artists --output data --dry-run
```

An upload needs `--license`. The data label is CC BY-NC-SA 4.0. It is a label for the data, not for the code:

```bash
python -m harvestkit.publish --name deezer_artists --output data --license cc-by-nc-sa-4.0 --source-name Deezer --source-url https://www.deezer.com
```

The command uploads a private dataset to `LeData/media-metadata-deezer-artists`.

---
[Home](index.md) · [Next →](dataset.md)
