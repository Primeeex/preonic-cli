"""HTTP client service — request helper using urllib (no external deps)."""

from __future__ import annotations

import contextlib
import json as json_mod
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "HttpService",
]

_HEADER_PREFIX = "X-Preonic-Http"
_MAX_REDIRECTS = 20

log = logging.getLogger(__name__)


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Prevent urllib from automatically following redirects."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> None:
        return None


class HttpService:
    """Make HTTP requests using only the standard library."""

    @staticmethod
    def request(
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        body: str | None = None,
        timeout: int = 30,
        follow_redirects: bool = True,
        save_to: str | None = None,
        auth: tuple[str, str] | None = None,
        cookies: dict[str, str] | None = None,
        proxy_url: str | None = None,
        verify_tls: bool = True,
    ) -> dict[str, Any]:
        method = method.upper()

        if not url or not url.startswith(("http://", "https://")):
            raise CommandError(f"Invalid URL: {url!r}. Must start with http:// or https://")

        req_headers: dict[str, str] = {
            "User-Agent": f"{_HEADER_PREFIX}/1.0",
            "Accept": "*/*",
        }
        if headers:
            req_headers.update(headers)

        # Basic auth
        if auth is not None:
            import base64

            user, password = auth
            credentials = base64.b64encode(f"{user}:{password}".encode()).decode()
            req_headers["Authorization"] = f"Basic {credentials}"

        # Cookies
        if cookies:
            cookie_str = "; ".join(f"{k}={v}" for k, v in cookies.items())
            req_headers["Cookie"] = cookie_str

        encoded_body: bytes | None = None
        if body is not None:
            encoded_body = body.encode("utf-8") if isinstance(body, str) else body
            if "Content-Type" not in req_headers and "content-type" not in {
                k.lower() for k in req_headers
            }:
                req_headers["Content-Type"] = "application/json"

        req = urllib.request.Request(
            url,
            data=encoded_body,
            headers=req_headers,
            method=method,
        )

        handlers: list[urllib.request.BaseHandler] = []
        if not follow_redirects:
            handlers.append(_NoRedirectHandler())
        if proxy_url:
            handlers.append(
                urllib.request.ProxyHandler(
                    {
                        "http": proxy_url,
                        "https": proxy_url,
                    }
                )
            )
        if not verify_tls:
            import ssl

            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            handlers.append(urllib.request.HTTPSHandler(context=ctx))

        opener = (
            urllib.request.build_opener(*handlers) if handlers else urllib.request.build_opener()
        )

        start = time.monotonic()
        try:
            raw_resp = opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as exc:
            elapsed_ms = (time.monotonic() - start) * 1000
            resp_body = exc.read()
            content_type = exc.headers.get("Content-Type", "")
            if "json" in content_type:
                with contextlib.suppress(json_mod.JSONDecodeError, UnicodeDecodeError):
                    resp_body = json_mod.loads(resp_body.decode("utf-8", errors="replace"))
            return {
                "status_code": exc.code,
                "status_text": exc.reason,
                "headers": dict(exc.headers),
                "body": resp_body,
                "elapsed_ms": round(elapsed_ms, 2),
                "url": exc.url or url,
                "content_type": content_type,
                "content_length": len(resp_body) if isinstance(resp_body, (str, bytes)) else 0,
                "error": str(exc),
            }
        except urllib.error.URLError as exc:
            elapsed_ms = (time.monotonic() - start) * 1000
            raise CommandError(f"Request failed: {exc.reason} (after {elapsed_ms:.0f}ms)") from exc
        except TimeoutError:
            elapsed_ms = (time.monotonic() - start) * 1000
            raise CommandError(f"Request timed out after {elapsed_ms:.0f}ms") from None
        except OSError as exc:
            elapsed_ms = (time.monotonic() - start) * 1000
            raise CommandError(f"Connection failed: {exc} (after {elapsed_ms:.0f}ms)") from exc

        elapsed_ms = (time.monotonic() - start) * 1000

        resp_headers = dict(raw_resp.headers)
        content_type = resp_headers.get("Content-Type", "")
        content_length_raw = resp_headers.get("Content-Length", "0")
        content_length = int(content_length_raw) if content_length_raw.isdigit() else 0

        resp_body_raw: bytes = raw_resp.read()

        body_value: str | bytes
        if "json" in content_type:
            try:
                body_value = json_mod.loads(resp_body_raw.decode("utf-8", errors="replace"))
            except (json_mod.JSONDecodeError, UnicodeDecodeError):
                body_value = resp_body_raw
        elif "text" in content_type or "xml" in content_type or "html" in content_type:
            body_value = resp_body_raw.decode("utf-8", errors="replace")
        else:
            body_value = resp_body_raw

        if save_to and isinstance(resp_body_raw, bytes):
            try:
                with open(save_to, "wb") as fh:
                    fh.write(resp_body_raw)
            except OSError as exc:
                raise CommandError(f"Failed to save response to {save_to}: {exc}") from exc

        final_url = getattr(raw_resp, "url", url)

        return {
            "status_code": getattr(raw_resp, "status", 0),
            "status_text": getattr(raw_resp, "reason", ""),
            "headers": resp_headers,
            "body": body_value,
            "elapsed_ms": round(elapsed_ms, 2),
            "url": final_url,
            "content_type": content_type,
            "content_length": content_length or len(resp_body_raw),
        }

    @staticmethod
    def get(url: str, **kwargs: Any) -> dict[str, Any]:
        kwargs.setdefault("headers", {})
        return HttpService.request("GET", url, **kwargs)

    @staticmethod
    def post(url: str, **kwargs: Any) -> dict[str, Any]:
        kwargs.setdefault("headers", {})
        return HttpService.request("POST", url, **kwargs)

    @staticmethod
    def put(url: str, **kwargs: Any) -> dict[str, Any]:
        kwargs.setdefault("headers", {})
        return HttpService.request("PUT", url, **kwargs)

    @staticmethod
    def delete(url: str, **kwargs: Any) -> dict[str, Any]:
        kwargs.setdefault("headers", {})
        return HttpService.request("DELETE", url, **kwargs)

    @staticmethod
    def head(url: str, **kwargs: Any) -> dict[str, Any]:
        kwargs.setdefault("headers", {})
        return HttpService.request("HEAD", url, **kwargs)
