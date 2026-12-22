# Run a harvest
<!-- agent-hint
covers: how to harvest Deezer artists, resume a run, set HTTP options and read errors
source: pydeezer/harvest/__init__.py:main, pydeezer/harvest/deezer_artists.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

This page gets Deezer artists into a JSONL file, from the command line or from Python. The request carries no key.

## Terms

The [Deezer developer terms](https://developers.deezer.com/termsofuse) say:

- Access to the API "is reserved to Developers who have been expressly selected and approved by DEEZER".
- Use "is limited to the private, personal and non-commercial purpose(s) described and approved in its application to the Services" (III.1).
- "The Developer is not authorised to extract Content in order to make a separate database or to enable its users to do so." (III.4)
- "The Developer is not authorised either to make any local copy of any Content available through the Services or to enable users of the Webpage or Application to make local copies of Content." (III.4)
- "The Developer is not authorised to use any Content in connection with any artificial intelligence systems or large language models (including, without limitation, using Content as input or as AI training material)." (III.8)
- "The Developer is also not authorised to use the Service or enable users of the Webpage or Application to carry out text or data mining on any Content" (III.8)

A harvest makes a local copy and a database. Read the terms before you run one.

## Example

This run asks for one ID. The example outputs come from a made-up response, for an artist that does not exist.

```python
from pathlib import Path
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource()
source.start = source.end = 1001
total = source.run(Path("out"))
print(total)
print(Path("out/deezer_artists_checkpoint.json").read_text())
```

```text
1
{"cursor": null, "total": 1}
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

The rows go to `data/deezer_artists.jsonl`. An ID without an artist gives no row.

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
- After a complete run, the next run stops with `TypeError` ([harvestkit issue 4](https://github.com/LeMetadatarr/harvestkit/issues/4)). Delete the checkpoint file to start again. The harvester adds no `deezer_id` a second time.

## Proxy and user agent

```python
from pydeezer.harvest.deezer_artists import DeezerArtistsSource

source = DeezerArtistsSource(delay=2.0)
source.user_agent = "my-app/1.0"  # set it before the first session() call
source.session().proxies.update({"https": "http://127.0.0.1:3128"})
```

`source.session()` returns the `requests.Session` that sends each request. The timeout of a request is 20 seconds, and `source.timeout` does not change it.

## Errors

The harvester raises no exception for a failed request. It skips the ID, without a retry or a log line, and the checkpoint moves past it ([issue 3](https://github.com/LeMetadatarr/pydeezer/issues/3)). This applies to each of these:

- a network error or a timeout;
- an HTTP status other than 200;
- a response with an `error` object, which Deezer sends for an unknown ID and also for a refused request;
- an artist without a name.

To ask again for skipped IDs, delete the checkpoint and run the same range. Deezer sets [rate limits](https://developers.deezer.com/termsofuse), so keep the default delay.

An unknown harvester name gives exit code 2.

## Publish to Hugging Face

The `hf` extra installs the publisher of harvestkit. `--dry-run` builds the dataset and uploads nothing.

```bash
uv pip install --prerelease=allow ".[hf]"
python -m harvestkit.publish --name deezer_artists --output data --dry-run
```

Without `--dry-run`, it uploads a private dataset to `LeData/media-metadata-deezer-artists`. `--repo` sets another repository, and `--public` makes it public. An upload is a database of Deezer content, which the [terms](#terms) bar.

The dataset card that the command uploads states `license: cc0-1.0`. harvestkit writes this value for each source. Deezer grants no such licence. Correct the `license` field on the card after the upload, and do not use `--public` before you do.

---
[Home](index.md) · [Next →](dataset.md)
