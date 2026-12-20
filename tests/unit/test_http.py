"""The EIA API key travels in the URL, so it must never reach logs or error messages."""

import logging

import httpx
import pytest
import respx
from tenacity import stop_after_attempt, wait_none

from ne_loadforecast.ingest import eia
from ne_loadforecast.ingest.http import get, redact

KEY = "S3CRETKEY0123456789abcdefghijklmnopqrstuv"
URL = f"{eia.BASE_URL}/region-data/data/"


def test_redact_hides_only_the_key() -> None:
    text = f"GET {URL}?api_key={KEY}&frequency=hourly"
    assert redact(text) == f"GET {URL}?api_key=***&frequency=hourly"


@respx.mock
def test_request_log_hides_key(caplog: pytest.LogCaptureFixture) -> None:
    respx.get(URL).mock(return_value=httpx.Response(200, json={"response": {"data": []}}))
    with caplog.at_level(logging.INFO), httpx.Client() as client:
        get(client, URL, params=[("api_key", KEY)])
    assert "HTTP Request" in caplog.text  # httpx still logs the request...
    assert KEY not in caplog.text  # ...but without the key


@respx.mock
def test_http_error_message_hides_key() -> None:
    respx.get(URL).mock(return_value=httpx.Response(403))
    with httpx.Client() as client, pytest.raises(httpx.HTTPStatusError) as err:
        get(client, URL, params=[("api_key", KEY)])
    assert KEY not in str(err.value)
    assert err.value.response.status_code == 403


@respx.mock
def test_retry_warning_and_error_hide_key(caplog: pytest.LogCaptureFixture) -> None:
    respx.get(URL).mock(return_value=httpx.Response(503))
    fast_get = get.retry_with(wait=wait_none(), stop=stop_after_attempt(2))  # type: ignore[attr-defined]
    with caplog.at_level(logging.INFO), httpx.Client() as client, pytest.raises(Exception) as err:
        fast_get(client, URL, params=[("api_key", KEY)])
    assert "Retrying" in caplog.text
    assert KEY not in caplog.text
    assert KEY not in str(err.value)
