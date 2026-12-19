"""Shared HTTP client with retries on transient failures (429 / 5xx / network)."""

from __future__ import annotations

import logging
import re
from typing import Any

import httpx
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from ne_loadforecast.config import get_settings

log = logging.getLogger(__name__)

RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})

# Query parameters that carry secrets. EIA only accepts its key in the URL, so every URL
# we log or put in an error message must go through `redact` first.
_SECRET_PARAM = re.compile(r"((?:api_key|apikey|token|password)=)[^&\s\"'<>]+", re.IGNORECASE)


def redact(text: str) -> str:
    """Replace secret query-parameter values with ``***``."""
    return _SECRET_PARAM.sub(r"\1***", text)


class RedactSecrets(logging.Filter):
    """Logging filter: redacts a record's final message before any handler sees it."""

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        clean = redact(message)
        if clean != message:
            record.msg, record.args = clean, None
        return True


# httpx logs every request URL at INFO. A filter on its own logger applies however logging
# is configured (CLI, notebook, tests), unlike a filter on one handler.
_httpx_log = logging.getLogger("httpx")
if not any(isinstance(f, RedactSecrets) for f in _httpx_log.filters):
    _httpx_log.addFilter(RedactSecrets())


class RetryableHTTPError(Exception):
    pass


def make_client() -> httpx.Client:
    s = get_settings()
    return httpx.Client(
        timeout=s.http_timeout_s,
        headers={"User-Agent": s.user_agent},
        follow_redirects=True,
    )


@retry(
    retry=retry_if_exception_type((RetryableHTTPError, httpx.TransportError)),
    wait=wait_exponential_jitter(multiplier=2, max=60),
    stop=stop_after_attempt(6),
    before_sleep=before_sleep_log(log, logging.WARNING),
    reraise=True,
)
def get(client: httpx.Client, url: str, params: Any = None) -> httpx.Response:
    """GET with retries. Non-retryable errors (e.g. 404) raise httpx.HTTPStatusError."""
    resp = client.get(url, params=params)
    if resp.status_code in RETRYABLE_STATUS:
        raise RetryableHTTPError(redact(f"{resp.status_code} from {resp.url}"))
    try:
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        # httpx puts the full URL in the message; `from None` drops the original from tracebacks.
        safe = httpx.HTTPStatusError(redact(str(e)), request=e.request, response=e.response)
        raise safe from None
    return resp
