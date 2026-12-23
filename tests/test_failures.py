"""Only an unknown ID is skipped. A failed request never loses an ID."""
import json

import pytest
import requests

from pydeezer.harvest.deezer_artists import DeezerArtistsSource


def reply(body, status=200):
    resp = requests.Response()
    resp.status_code = status
    resp._content = json.dumps(body).encode()
    return resp


ARTIST = {"id": 1, "name": "A"}
NO_DATA = {"error": {"type": "DataException", "message": "no data", "code": 800}}
QUOTA = {"error": {"type": "Exception", "message": "Quota limit exceeded", "code": 4}}


class Session:
    def __init__(self, answer):
        self.answer = answer
        self.sent = []

    def get(self, url, timeout=None):
        self.sent.append((int(url.rsplit("/", 1)[1]), timeout))
        return self.answer(self.sent[-1][0])


def source(answer):
    src = DeezerArtistsSource(delay=0)
    src.backoff_base = 0
    src.end = 3
    src._session = Session(answer)
    return src


def down(deezer_id):
    raise requests.ConnectionError("no network")


def saved(path):
    return json.loads((path / "deezer_artists_checkpoint.json").read_text())["cursor"]


@pytest.mark.parametrize("answer", [
    down,
    lambda i: reply({}, 500),
    lambda i: reply(QUOTA),
    lambda i: reply({}),
])
def test_a_failed_id_is_named_and_fetched_again(answer, tmp_path, caplog):
    broken = [True]
    src = source(lambda i: answer(i) if i == 3 and broken else reply(ARTIST))
    src.end, src.chunk = 5, 2
    assert src.run(tmp_path) == 4
    assert saved(tmp_path) == {"next": None, "failed": [3]}
    assert "attempt 3/4" in caplog.text and "failed ids: 3" in caplog.text
    broken.clear()
    src._session.sent.clear()
    assert src.run(tmp_path) == 5
    assert [i for i, _ in src._session.sent] == [3]
    assert saved(tmp_path) is None


def test_five_failed_ids_in_a_row_stop_the_run_after_its_rows_are_written(tmp_path):
    broken = [True]
    src = source(lambda i: reply({}, 500) if i >= 3 and broken else reply(ARTIST))
    src.end = 20
    with pytest.raises(requests.HTTPError):
        src.run(tmp_path)
    assert len((tmp_path / "deezer_artists.jsonl").read_text().splitlines()) == 2
    assert saved(tmp_path) == {"next": 8, "failed": [3, 4, 5, 6, 7]}
    broken.clear()
    assert src.run(tmp_path) == 20


def test_old_failures_do_not_stop_the_next_run(tmp_path):
    src = source(lambda i: reply({}, 500) if i <= 5 else reply(ARTIST))
    src.end = 7
    with pytest.raises(requests.HTTPError):
        src.run(tmp_path)
    assert src.run(tmp_path) == 2
    assert src.run(tmp_path) == 2


def test_a_good_id_ends_the_row_of_failures(tmp_path):
    src = source(lambda i: reply({}, 500) if i % 5 else reply(ARTIST))
    src.end = 20
    assert src.run(tmp_path) == 4


def test_no_retries_still_means_one_attempt(tmp_path):
    src = source(down)
    src.end, src.max_retries = 1, 0
    assert src.run(tmp_path) == 0
    assert len(src._session.sent) == 1


def test_unknown_id_is_skipped_without_a_retry(tmp_path):
    src = source(lambda i: reply(NO_DATA if i == 2 else ARTIST))
    src.timeout = 7
    assert src.run(tmp_path) == 2
    assert src._session.sent == [(1, 7), (2, 7), (3, 7)]


def test_one_failed_request_is_tried_again(tmp_path):
    replies = [reply(QUOTA), reply(ARTIST)]
    src = source(lambda i: replies.pop(0))
    src.end = 1
    assert src.run(tmp_path) == 1
