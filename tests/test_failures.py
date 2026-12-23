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


@pytest.mark.parametrize("answer, error", [
    (down, requests.ConnectionError),
    (lambda i: reply({}, 500), requests.HTTPError),
    (lambda i: reply(QUOTA), RuntimeError),
    (lambda i: reply({}), KeyError),
])
def test_lasting_failure_stops_the_run_on_the_batch(answer, error, tmp_path, caplog):
    broken = [True]
    src = source(lambda i: answer(i) if i == 3 and broken else reply(ARTIST))
    src.chunk = 2
    with pytest.raises(error):
        src.run(tmp_path)
    assert [i for i, _ in src._session.sent] == [1, 2, 3, 3, 3, 3]
    saved = json.loads((tmp_path / "deezer_artists_checkpoint.json").read_text())
    assert saved["cursor"] == 3
    assert "attempt 3/4" in caplog.text
    broken.clear()
    assert src.run(tmp_path) == 3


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
