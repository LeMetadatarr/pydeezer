"""Deezer artist catalog scraper.

Uses the public Deezer API (no auth required) to crawl the catalog by walking
artist IDs sequentially — Deezer IDs are dense from ~1 onward, and each id is
a single ``GET /artist/{id}`` call rather than an offset-paginated listing, so
:meth:`fetch` is overridden directly. The cursor is the next Deezer id to try;
each call walks a 1000-id chunk (matching the original's checkpoint interval)
and returns whatever artists resolved in that range.

A body with ``error.code`` 800 means "no artist at this id" (very common: ids
are sparse in practice despite being dense in principle) and the id is skipped.
Every other failure is retried. An id that still fails goes into the checkpoint
(``{"next": id, "failed": [...]}``) and the next run fetches it again. Several
in a row stop the run.

Schema per row:
  deezer_id, name, picture_url, nb_album, nb_fan, url

Run it::

    python -m harvestkit deezer_artists [--output DIR] [--start ID] [--end ID] [--delay SECS]
"""
from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any, Dict, Optional

from harvestkit.checkpoint import (dataset_size, default_output_dir,
                                   load_checkpoint, save_checkpoint)
from harvestkit.engine import Source, _HttpMixin, register, run_cli

BASE = "https://api.deezer.com/artist/{}"
ID_CHUNK = 1000
DEFAULT_START = 1
DEFAULT_END = 2_000_000
NO_DATA = 800  # Deezer error code for an unknown id
MAX_FAILED_IN_A_ROW = 5  # so many in a row mean that the service is down

LOG = logging.getLogger("metadatarr.scrapers")


@register
class DeezerArtistsSource(_HttpMixin, Source):
    name = "deezer_artists"
    id_field = "deezer_id"
    default_delay = 1.0
    row_options = ("start", "end")
    timeout = 20

    base = BASE
    chunk = ID_CHUNK

    def __init__(self, *, delay: Optional[float] = None) -> None:
        super().__init__(delay=delay)
        self.start = DEFAULT_START
        self.end = DEFAULT_END
        self._reset()

    def _reset(self) -> None:
        self._retry = True  # fetch the failed ids of the checkpoint once
        self._in_a_row = 0
        self._stop: Optional[Exception] = None
        self._open: Optional[Dict[str, Any]] = None  # failed ids at the end

    @classmethod
    def add_cli_arguments(cls, parser) -> None:
        parser.add_argument("--start", type=int, default=DEFAULT_START,
                            help="first Deezer artist id to fetch")
        parser.add_argument("--end", type=int, default=DEFAULT_END,
                            help="last Deezer artist id to fetch")

    def configure(self, args) -> None:
        self.start = args.start
        self.end = args.end

    def initial_cursor(self) -> int:
        return self.start

    def map_row(self, deezer_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "deezer_id": deezer_id,
            "name": data.get("name"),
            "picture_url": data.get("picture_big") or data.get("picture"),
            "nb_album": data.get("nb_album"),
            "nb_fan": data.get("nb_fan"),
            "url": data.get("link"),
        }

    def _fetch_artist(self, deezer_id: int) -> Optional[Dict[str, Any]]:
        """The row of one artist, or ``None`` when Deezer has no such artist."""
        attempts = max(1, self.max_retries)
        for attempt in range(1, attempts + 1):
            self.throttle.wait()
            try:
                r = self.session().get(self.base.format(deezer_id), timeout=self.timeout)
                r.raise_for_status()
                data = r.json()
                error = data.get("error")
                if error:
                    if error.get("code") == NO_DATA:
                        return None
                    raise RuntimeError(f"Deezer artist {deezer_id}: {error}")
                if not data.get("name"):
                    data["id"]  # a reply that is not an artist fails
            except Exception as exc:
                if attempt == attempts:
                    LOG.error("[%s] artist %d failed: %s", self.name, deezer_id, exc)
                    raise
                wait = self.backoff_base * attempt
                LOG.warning("[%s] artist %d: %s (attempt %d/%d), retrying in %.0fs",
                            self.name, deezer_id, exc, attempt, attempts, wait)
                time.sleep(wait)
            else:
                return self.map_row(deezer_id, data) if data.get("name") else None

    def fetch(self, cursor):
        """One chunk of ids. The cursor is the next id, or
        ``{"next": ..., "failed": [...]}`` when ids failed."""
        if self._stop:
            raise self._stop
        if isinstance(cursor, dict):
            start, failed = cursor["next"], list(cursor["failed"])
        else:
            start, failed = int(cursor), []
        rows = []
        if self._retry:
            self._retry = False
            old, failed = failed, []
            for deezer_id in old:
                try:
                    rows.append(self._fetch_artist(deezer_id))
                except Exception:  # _fetch_artist logged it
                    failed.append(deezer_id)

        next_start = None
        if start is not None and start <= self.end:
            end = min(start + self.chunk - 1, self.end)
            for deezer_id in range(start, end + 1):
                try:
                    rows.append(self._fetch_artist(deezer_id))
                    self._in_a_row = 0
                except Exception as exc:  # _fetch_artist logged it
                    failed.append(deezer_id)
                    self._in_a_row += 1
                    if self._in_a_row >= MAX_FAILED_IN_A_ROW:
                        self._stop = exc  # raised after the engine wrote the rows
                        return ([row for row in rows if row],
                                {"next": deezer_id + 1, "failed": failed})
            if end < self.end:
                next_start = end + 1

        rows = [row for row in rows if row]
        if next_start is not None:
            return rows, {"next": next_start, "failed": failed} if failed else next_start
        self._open = {"next": None, "failed": failed} if failed else None
        # the engine records them with the end: no stop leaves "complete"
        for deezer_id in failed:
            self.item_failed(deezer_id)
        return rows, None

    def _reopen(self, out_dir: Path) -> None:
        """Make the failed ids of the checkpoint the work of this run."""
        ckpt = load_checkpoint(self.name, out_dir)
        lost = ckpt.get("failed")
        if not lost:
            return
        if ckpt.get("cursor") is None:  # a stop before run() wrote the open ids
            ckpt["cursor"] = {"next": None, "failed": [int(n) for n in lost["ids"]]}
            if lost["count"] > len(lost["ids"]):  # ids the engine did not keep
                save_checkpoint(self.name, ckpt, out_dir)
                return
        del ckpt["failed"]  # fetch() reports those that fail again
        save_checkpoint(self.name, ckpt, out_dir)

    def run(self, output_dir: Optional[Path] = None, *, limit: int = 0) -> int:
        """As :meth:`Source.run`, with the failed ids kept in the checkpoint."""
        out_dir = output_dir or default_output_dir()
        self._reset()
        self._reopen(out_dir)
        total = super().run(out_dir, limit=limit)
        if self._stop:
            raise self._stop
        if self._open:
            dataset = self.dataset_name or self.name
            save_checkpoint(self.name, {**load_checkpoint(self.name, out_dir),
                                        "cursor": self._open, "total": total,
                                        "size": dataset_size(dataset, out_dir)}, out_dir)
            LOG.warning("[%s] not complete, failed ids: %s. The next run fetches "
                        "them again.", self.name,
                        ", ".join(map(str, self._open["failed"])))
        return total


if __name__ == "__main__":
    raise SystemExit(run_cli(DeezerArtistsSource))
