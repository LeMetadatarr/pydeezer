"""A refresh of another id range keeps the old file; of the same range, none."""
import json

import pytest
from harvestkit import run_cli

from pydeezer.harvest import deezer_artists
from pydeezer.harvest.deezer_artists import DeezerArtistsSource


def harvest(monkeypatch, folder, *args, gone=(), fail=()):
    def fetch(self, number):
        if number in fail:
            raise RuntimeError("no reply")
        return None if number in gone else {"deezer_id": number}

    monkeypatch.setattr(DeezerArtistsSource, "_fetch_artist", fetch)
    run_cli(DeezerArtistsSource, ["--output", str(folder), *args])


def ids(path):
    return sorted(json.loads(line)["deezer_id"] for line in path.read_text().splitlines())


RANGE = ("--start", "1", "--end", "3")


def test_the_same_range_drops_a_removed_id_and_keeps_no_file(tmp_path, monkeypatch):
    harvest(monkeypatch, tmp_path, *RANGE)
    harvest(monkeypatch, tmp_path, *RANGE, "--refresh", gone=(2,))

    assert ids(tmp_path / "deezer_artists.jsonl") == [1, 3]
    assert not list(tmp_path.glob("*.kept-*"))


def test_an_id_that_failed_once_does_not_lose_the_range(tmp_path, monkeypatch):
    harvest(monkeypatch, tmp_path, *RANGE, fail=(2,))
    harvest(monkeypatch, tmp_path, *RANGE)  # fetches the failed id
    harvest(monkeypatch, tmp_path, *RANGE, "--refresh", gone=(3,))

    assert ids(tmp_path / "deezer_artists.jsonl") == [1, 2]
    assert not list(tmp_path.glob("*.kept-*"))


def test_another_range_keeps_the_old_file(tmp_path, monkeypatch):
    harvest(monkeypatch, tmp_path, *RANGE)
    harvest(monkeypatch, tmp_path, "--start", "4", "--end", "6", "--refresh")

    assert ids(tmp_path / "deezer_artists.jsonl") == [4, 5, 6]
    assert ids(tmp_path / "deezer_artists.jsonl.kept-1") == [1, 2, 3]


class Stop(BaseException):
    """The process stops; no ``except Exception`` catches it."""


def stop_at_the_write_of_the_failed_ids(monkeypatch, folder, *args, **kwargs):
    def stop(*_):
        raise Stop

    with monkeypatch.context() as patch:
        patch.setattr(deezer_artists, "save_checkpoint", stop)
        with pytest.raises(Stop):
            harvest(patch, folder, *args, **kwargs)


def manifest(folder):
    return json.loads((folder / "deezer_artists_manifest.json").read_text())


def test_a_stop_of_a_refresh_with_a_failed_id_loses_nothing(tmp_path, monkeypatch):
    four = ("--start", "1", "--end", "4")
    harvest(monkeypatch, tmp_path, *four)
    stop_at_the_write_of_the_failed_ids(monkeypatch, tmp_path, *four, "--refresh", fail=(3,))

    assert ids(tmp_path / "deezer_artists.jsonl") == [1, 2, 3, 4]
    harvest(monkeypatch, tmp_path, *four, "--refresh")
    assert ids(tmp_path / "deezer_artists.jsonl") == [1, 2, 3, 4]


def test_a_stop_of_a_run_with_a_failed_id_does_not_forget_it(tmp_path, monkeypatch):
    stop_at_the_write_of_the_failed_ids(monkeypatch, tmp_path, *RANGE, fail=(2,))
    assert manifest(tmp_path)["state"] == "partial"

    harvest(monkeypatch, tmp_path, *RANGE)
    assert ids(tmp_path / "deezer_artists.jsonl") == [1, 2, 3]
    assert manifest(tmp_path)["state"] == "complete"


def test_a_run_with_a_failed_id_is_partial_until_the_id_succeeds(tmp_path, monkeypatch):
    harvest(monkeypatch, tmp_path, *RANGE, fail=(2,))
    assert manifest(tmp_path)["state"] == "partial"
    harvest(monkeypatch, tmp_path, *RANGE, fail=(2,))
    assert manifest(tmp_path)["state"] == "partial"

    harvest(monkeypatch, tmp_path, *RANGE)
    assert manifest(tmp_path)["state"] == "complete"
