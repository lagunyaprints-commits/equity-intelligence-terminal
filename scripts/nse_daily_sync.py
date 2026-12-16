#!/usr/bin/env python3
"""Fetch NSE's publicly listed daily CM files and import them into EIT.

Only follows direct file links published on NSE All Reports. It does not call
undocumented APIs, bypass access controls, or emulate browser sessions.
"""
from __future__ import annotations

import datetime as dt
import html.parser
import os
import re
import sys
import urllib.error
import urllib.request
import uuid

CATALOGUE = "https://www.nseindia.in/all-reports/"
USER_AGENT = "EquityIntelligenceTerminal/1.0 (scheduled official-report download)"
MAX_FILE_BYTES = 35_000_000


class LinkParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return
        values = dict(attrs)
        href = values.get("href", "")
        if href:
            self.links.append((href, ""))

    def handle_data(self, data):
        if self.links and not self.links[-1][1]:
            href, _ = self.links[-1]
            self.links[-1] = (href, data.strip())


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=45) as response:
        data = response.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise RuntimeError(f"Download exceeds {MAX_FILE_BYTES} bytes: {url}")
    return data


def find_latest(links: list[tuple[str, str]], kind: str) -> str:
    candidates = []
    for href, label in links:
        decoded = href.replace("&amp;", "&")
        name = decoded.rsplit("/", 1)[-1].split("?", 1)[0]
        if kind == "security":
            match = re.search(r"NSE_CM_security_(\d{8})\.csv\.gz$", name, re.I)
        else:
            match = re.search(r"BhavCopy_NSE_CM_0_0_0_(\d{8})_F_0000\.csv\.zip$", name, re.I)
        if match:
            candidates.append((match.group(1), decoded))
    if not candidates:
        raise RuntimeError(
            f"NSE All Reports page did not publish a direct {kind} file link. "
            "No undocumented endpoint or alternate host will be tried."
        )
    return max(candidates, key=lambda item: item[0])[1]


def upload(base_url: str, token: str, endpoint: str, filename: str, payload: bytes) -> dict:
    boundary = "----EIT" + uuid.uuid4().hex
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + payload + f"\r\n--{boundary}--\r\n".encode()
    url = base_url.rstrip("/") + endpoint
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "X-EIT-Admin-Token": token,
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return {"endpoint": endpoint, "http_status": response.status, "response": response.read().decode("utf-8")}
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"EIT import failed ({exc.code}) at {endpoint}: {details}") from exc


def main() -> int:
    base_url = os.environ.get("EIT_API_BASE_URL", "").strip()
    token = os.environ.get("EIT_ADMIN_TOKEN", "").strip()
    if not base_url or not token:
        raise RuntimeError(
            "Set GitHub Actions secrets EIT_API_BASE_URL (deployed API origin) "
            "and EIT_ADMIN_TOKEN. Without these, the scheduled job cannot write to your database."
        )
    page = fetch(CATALOGUE)
    parser = LinkParser()
    parser.feed(page.decode("utf-8", errors="replace"))
    security_url = find_latest(parser.links, "security")
    bhavcopy_url = find_latest(parser.links, "bhavcopy")

    results = []
    for url, endpoint in (
        (security_url, "/api/v1/admin/import/nse-security-master"),
        (bhavcopy_url, "/api/v1/admin/import/nse-udiff-bhavcopy-zip"),
    ):
        # Restrict downloads to links on the official NSE domain.
        from urllib.parse import urljoin, urlparse
        absolute = urljoin(CATALOGUE, url)
        parsed = urlparse(absolute)
        if parsed.scheme != "https" or parsed.hostname not in {"www.nseindia.com", "nsearchives.nseindia.com"}:
            raise RuntimeError(f"Refusing non-official NSE download host: {parsed.hostname}")
        filename = absolute.split("?", 1)[0].rsplit("/", 1)[-1]
        payload = fetch(absolute)
        if not payload:
            raise RuntimeError(f"Empty NSE download: {filename}")
        results.append(upload(base_url, token, endpoint, filename, payload))
        print(f"Imported {filename}: {results[-1]['response']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"NSE daily sync failed: {exc}", file=sys.stderr)
        sys.exit(1)
