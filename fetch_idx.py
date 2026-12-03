"""Download public report links from IDX and KSEI using browser impersonation."""
import argparse
import html
import io
import json
import os
import random
import re
import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import BadZipFile, ZipFile
from zoneinfo import ZoneInfo

from curl_cffi import requests
from curl_cffi.requests import RequestsError

from build_data import investor_type, ownership1, ownership5
from detail_data import classification_report
from market_data import parse_pdf

IDX = "https://www.idx.co.id"
KSEI = "https://www.ksei.co.id"
OWNERSHIP = IDX + "/id/perusahaan-tercatat/data-kepemilikan-saham/"
STATISTICS = IDX + "/id/data-pasar/laporan-statistik/statistik"
BALANCE = KSEI + "/id/publikasi/data-dan-statistik/kepemilikan-efek"
MAX_BYTES = 24 * 1024 * 1024
RETRY_CODES = {429, 500, 502, 503, 504}
JAKARTA = ZoneInfo("Asia/Jakarta")
FLARESOLVERR_URL = os.environ.get("FLARESOLVERR_URL", "http://localhost:8191/v1")

REPORTS = {
    "own5": re.compile(r"peng-\d{4}-\d{2}-\d{2}-\d+-lima-persen\.xlsx", re.I),
    "own1": re.compile(r"peng-\d{4}-\d{2}-\d+-satu-persen\.xlsx", re.I),
    "types": re.compile(r"peng-\d{4}-\d{2}-\d+-tipe\.xlsx", re.I),
    "investor": re.compile(r"peng-\d{4}-\d{2}-\d+-klasifikasi\.xlsx", re.I),
    "market": re.compile(r"ds_\d{6}\.pdf", re.I),
    "balance": re.compile(r"BalanceposEfek\d{8}\.zip", re.I),
}
KEEP = {"own5": 1, "own1": 2, "types": 2, "investor": 2, "market": 10, "balance": 12}

SESSION = requests.Session(impersonate="chrome")
CF_SESSION = None  # Session khusus tanpa impersonate agar User-Agent persis sama dengan FlareSolverr
if os.environ.get("PROXY_URL"):
    SESSION.proxies = {"http": os.environ["PROXY_URL"], "https": os.environ["PROXY_URL"]}


class HTTPStatusError(Exception):
    def __init__(self, code, url, headers=None):
        self.code = code
        self.headers = headers or {}
        super().__init__(f"HTTP {code}: {url}")


def origin(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError("Expected a public HTTPS URL")
    host = (parsed.hostname or "").removeprefix("www.")
    if host not in {"idx.co.id", "ksei.co.id"}:
        raise ValueError("Expected an IDX or KSEI URL")
    return host


def retry_after(value):
    if not value:
        return 0
    try:
        return max(0, int(value))
    except ValueError:
        try:
            return max(0, (parsedate_to_datetime(value) - datetime.now(JAKARTA)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return 0


def request_headers(url):
    parsed = urlsplit(url)
    path = parsed.path.lower()
    content_types = {
        ".pdf": "application/pdf, application/octet-stream;q=0.9",
        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, application/octet-stream;q=0.9",
        ".zip": "application/zip, application/octet-stream;q=0.9",
    }
    suffix = Path(path).suffix
    headers = {
        "Accept": content_types.get(suffix, "text/html, application/xhtml+xml;q=0.9"),
        "Accept-Language": "id-ID, id;q=0.9, en;q=0.8",
        "Referer": f"{parsed.scheme}://{parsed.netloc}/id",
    }
    return headers


def describe_error(error):
    if isinstance(error, HTTPStatusError) and error.code == 403 and error.headers:
        if error.headers.get("cf-mitigated", "").lower() == "challenge":
            return "HTTP 403 Forbidden (Cloudflare challenge)"
    return str(error)


def solve_cloudflare(url):
    global CF_SESSION
    # Tunggu sebentar jika container flaresolverr baru saja menyala
    last_err = None
    res = None
    for _ in range(3):
        try:
            resp = requests.post(
                FLARESOLVERR_URL,
                json={"cmd": "request.get", "url": url, "maxTimeout": 60000},
                timeout=65,
            )
            res = resp.json()
            break
        except Exception as exc:
            last_err = exc
            time.sleep(3)

    if res is None:
        print(f"[FlareSolverr unreachable] {last_err}")
        return None
    if res.get("status") != "ok":
        print(f"[FlareSolverr failed] {res.get('message')}")
        return None

    solution = res["solution"]
    # Buat session baru TANPA impersonate agar User-Agent & Sec-Ch-Ua tidak ditimpa curl_cffi
    sess = requests.Session()
    if os.environ.get("PROXY_URL"):
        sess.proxies = {"http": os.environ["PROXY_URL"], "https": os.environ["PROXY_URL"]}
    for cookie in solution.get("cookies", []):
        sess.cookies.set(
            cookie["name"],
            cookie["value"],
            domain=cookie.get("domain", ".idx.co.id"),
            path=cookie.get("path", "/"),
        )
    sess.headers["User-Agent"] = solution["userAgent"]
    CF_SESSION = sess
    return solution.get("response", "").encode("utf-8")


def get(url):
    expected_host = origin(url)
    for attempt in range(3):
        time.sleep(random.uniform(1.0, 2.5))
        delay = 2 ** attempt
        active_session = CF_SESSION or SESSION
        try:
            response = active_session.get(url, headers=request_headers(url), timeout=25, allow_redirects=True)
            if origin(response.url) != expected_host:
                raise ValueError("Report redirected outside the publisher")
            if response.status_code == 403 and response.headers.get("cf-mitigated", "").lower() == "challenge":
                solved = solve_cloudflare(url)
                if solved is not None:
                    if Path(urlsplit(url).path.lower()).suffix in {".xlsx", ".pdf", ".zip"}:
                        response = CF_SESSION.get(url, headers=request_headers(url), timeout=25, allow_redirects=True)
                    else:
                        if len(solved) > MAX_BYTES:
                            raise ValueError("Response exceeds size limit")
                        return solved
            if response.status_code >= 400:
                raise HTTPStatusError(response.status_code, url, response.headers)
            data = response.content
            if len(data) > MAX_BYTES:
                raise ValueError("Response exceeds size limit")
            return data
        except HTTPStatusError as exc:
            if exc.code not in RETRY_CODES or attempt == 2:
                raise
            delay = max(delay, retry_after(exc.headers.get("Retry-After")))
            if delay > 30:
                raise
        except (RequestsError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
        time.sleep(delay)


def identify(url):
    host = origin(url)
    path = unquote(urlsplit(url).path)
    name = path.rsplit("/", 1)[-1]
    for family, pattern in REPORTS.items():
        if family == "balance":
            prefix, expected = "/storage/download/", "ksei.co.id"
        else:
            prefix, expected = "/media/", "idx.co.id"
        if host == expected and path.lower().startswith(prefix) and pattern.fullmatch(name):
            return family, name.lower() if family != "balance" else name
    raise ValueError("Unrecognized public report URL")


def report_links(document, base):
    page = html.unescape(document.decode("utf-8", "replace"))
    page = page.replace(r"\u002F", "/").replace(r"\u002f", "/").replace(r"\/", "/")
    for value in re.findall(r"""(?:https?://[^\s"'<>]+)?/(?:media|storage/download)/[^\s"'<>?#]+\.(?:xlsx|pdf|zip)\b""", page, re.I):
        url = urljoin(base, value)
        try:
            yield (*identify(url), url)
        except ValueError:
            continue


def validate_workbook(data):
    with ZipFile(io.BytesIO(data)) as report:
        entries = {item.filename: item for item in report.infolist()}
        if "xl/workbook.xml" not in entries or sum(item.file_size for item in entries.values()) > 80_000_000:
            raise ValueError("Unexpected workbook package")


def save_report(family, name, url, folder):
    if family == "balance":
        day = re.search(r"\d{8}", name)[0]
        filename = f"Balancepos{day}.txt"
    else:
        filename = name
    path = folder / filename
    if path.is_file():
        return None
    data = get(url)
    if family == "balance":
        with ZipFile(io.BytesIO(data)) as report:
            match = [info for info in report.infolist() if Path(info.filename).name.lower() == filename.lower()]
            if len(match) != 1 or match[0].file_size > MAX_BYTES:
                raise ValueError("Unexpected KSEI archive")
            data = report.read(match[0])
        if not data.removeprefix(b"\xef\xbb\xbf").startswith(b"Date|Code|Type|"):
            raise ValueError("Unexpected KSEI report header")
    elif family == "market":
        if not data.startswith(b"%PDF-"):
            raise ValueError("Expected a PDF report")
    else:
        validate_workbook(data)
    candidate_dir = folder / ".incoming"
    candidate_dir.mkdir(exist_ok=True)
    temporary = candidate_dir / filename
    temporary.write_bytes(data)
    try:
        validators = {
            "own5": ownership5, "own1": ownership1, "types": investor_type,
            "investor": classification_report, "market": parse_pdf,
        }
        if family in validators:
            result = validators[family](temporary)
            period = result["date"] if family == "market" else result[1][-1] if family == "own5" else result[0]
            if family == "own5" and period != name[5:15]:
                raise ValueError("Reporting day disagrees with filename")
            if family in {"own1", "types", "investor"} and period[:7] != name[5:12]:
                raise ValueError("Reporting month disagrees with filename")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return filename


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("status", type=Path)
    parser.add_argument("--links", default="", help="Optional official report URLs, one per line")
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    status = {family: {"state": "missing", "downloads": [], "errors": []} for family in REPORTS}
    candidates = {family: {} for family in REPORTS}
    for url in args.links.split():
        family, filename = identify(url)
        candidates[family][filename] = url

    day = datetime.now(JAKARTA)
    pages = [
        (OWNERSHIP, ("own5", "own1", "types", "investor")),
        (STATISTICS, ("market",)),
        (BALANCE, ("balance",)),
        (BALANCE + "?page=2", ("balance",)),
    ]
    if day.month == 1:
        pages.append((OWNERSHIP + "?year=" + str(day.year - 1), ("own5", "own1", "types", "investor")))
    for url, families in pages:
        try:
            links = list(report_links(get(url), url))
        except (OSError, ValueError, HTTPStatusError, RequestsError) as exc:
            for family in families:
                status[family]["errors"].append(describe_error(exc))
            continue
        for family, filename, link in links:
            if family in families:
                candidates[family].setdefault(filename, link)

    for family, links in candidates.items():
        info = status[family]
        if family == "types":
            latest_by_month = {name[5:12]: (name, url) for name, url in sorted(links.items())}
            ordered = [latest_by_month[month] for month in sorted(latest_by_month, reverse=True)]
        else:
            ordered = sorted(links.items(), reverse=True)
        for name, url in ordered[:KEEP[family]]:
            try:
                filename = save_report(family, name, url, args.folder)
                if filename:
                    info["downloads"].append(filename)
            except (OSError, ValueError, RuntimeError, KeyError, BadZipFile, IndexError, HTTPStatusError, RequestsError) as exc:
                info["errors"].append(f"{name}: {describe_error(exc)}")
                if isinstance(exc, HTTPStatusError) and exc.code in {401, 403, 429}:
                    break
        info["state"] = "partial" if links and info["errors"] else "ok" if links else "unavailable" if info["errors"] else "missing"
        print(f"{family}: {info['state']} ({len(info['downloads'])} downloaded)")
        for message in info["errors"]:
            print(f"  {message}")
    args.status.write_text(json.dumps(status, ensure_ascii=False), encoding="utf-8")
    for family, pattern in REPORTS.items():
        if family == "balance":
            pattern = re.compile(r"Balancepos\d{8}\.txt")
        limit = max(KEEP[family], 4) if family in {"own1", "types", "investor"} else KEEP[family]
        files = sorted(path for path in args.folder.iterdir() if path.is_file() and pattern.fullmatch(path.name))
        for path in files[:-limit]:
            path.unlink()


if __name__ == "__main__":
    main()
