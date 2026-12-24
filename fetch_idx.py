"""Download public report links from IDX and KSEI using browser impersonation."""
import argparse
import html
import io
import json
import os
import random
import re
import time
from datetime import date, datetime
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
MONTHLY_FAMILIES = {"own1", "investor", "types"}
MONTHLY_SUFFIXES = {
    "own1": "satu-persen",
    "investor": "klasifikasi",
    "types": "tipe",
}
KEEP = {"own5": 1, "market": 10, "balance": 12}

SESSION = requests.Session(impersonate="chrome")
CF_SESSION = None  # Session khusus tanpa impersonate agar User-Agent persis sama dengan FlareSolverr
if os.environ.get("PROXY_URL"):
    SESSION.proxies = {"http": os.environ["PROXY_URL"], "https": os.environ["PROXY_URL"]}


class HTTPStatusError(Exception):
    def __init__(self, code, url, headers=None):
        self.code = code
        self.headers = headers or {}
        super().__init__(f"HTTP {code}: {url}")


def select_monthly_reports(filenames, family, latest_month):
    """Pilih file terbaru dan pembanding (1M, 3M, 6M, 9M, YTD, 1Y) dari daftar nama file."""
    suffix = MONTHLY_SUFFIXES[family]
    pattern = re.compile(
        rf"peng-(?P<month>[0-9]{{4}}-(?:0[1-9]|1[0-2]))-"
        rf"(?P<revision>[0-9]+)-{re.escape(suffix)}\.xlsx",
        re.IGNORECASE,
    )

    latest = date.fromisoformat(f"{latest_month}-01")
    current_month = latest.year * 12 + latest.month - 1

    def month_at(offset):
        year, month_index = divmod(current_month - offset, 12)
        return f"{year:04d}-{month_index + 1:02d}"

    targets = {
        "latest": latest_month,
        "1M": month_at(1),
        "3M": month_at(3),
        "6M": month_at(6),
        "9M": month_at(9),
        "YTD": f"{latest.year - 1:04d}-12",
        "1Y": month_at(12),
    }

    by_month = {}
    for filename in filenames:
        match = pattern.fullmatch(filename)
        if not match:
            continue
        month = match["month"]
        revision = int(match["revision"])
        previous = by_month.get(month)
        if previous is None or revision > previous[0]:
            by_month[month] = (revision, filename)

    return {
        timeframe: {
            "month": month,
            "filename": by_month[month][1] if month in by_month else None,
        }
        for timeframe, month in targets.items()
    }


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
    return {
        "Accept": content_types.get(suffix, "text/html, application/xhtml+xml;q=0.9"),
        "Accept-Language": "id-ID, id;q=0.9, en;q=0.8",
        "Referer": f"{parsed.scheme}://{parsed.netloc}/id",
    }


def describe_error(error):
    if isinstance(error, HTTPStatusError) and error.code == 403 and error.headers:
        if error.headers.get("cf-mitigated", "").lower() == "challenge":
            return "HTTP 403 Forbidden (Cloudflare challenge)"
    return str(error)


CF_FAILED_HOSTS = set()


def solve_cloudflare(url):
    global CF_SESSION
    host = origin(url)
    if host in CF_FAILED_HOSTS:
        return None
    last_err = None
    res = None
    for _ in range(3):
        try:
            # 1. Replaced requests.post(...) with payload + optional PROXY_URL
            payload = {"cmd": "request.get", "url": url, "maxTimeout": 120000}
            if os.environ.get("PROXY_URL"):
                payload["proxy"] = {"url": os.environ["PROXY_URL"]}

            resp = requests.post(FLARESOLVERR_URL, json=payload, timeout=135)
            res = resp.json()
            break
        except Exception as exc:
            last_err = exc
            time.sleep(3)

    if res is None:
        print(f"[FlareSolverr unreachable] {last_err}")
        CF_FAILED_HOSTS.add(host)
        return None

    # 2. Replaced error check to also print Byparr's 'detail' field
    if resp.status_code >= 400 or res.get("status") != "ok":
        print(
            f"[Solver failed] HTTP {resp.status_code}: "
            f"{res.get('detail') or res.get('message') or 'No message returned'}"
        )
        CF_FAILED_HOSTS.add(host)
        return None

    solution = res["solution"]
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
            response = active_session.get(url, headers=request_headers(url), timeout=45, allow_redirects=True)
            if origin(response.url) != expected_host:
                raise ValueError("Report redirected outside the publisher")
            if response.status_code == 403 and response.headers.get("cf-mitigated", "").lower() == "challenge":
                solved = solve_cloudflare(url)
                if solved is not None:
                    if Path(urlsplit(url).path.lower()).suffix in {".xlsx", ".pdf", ".zip"}:
                        response = CF_SESSION.get(url, headers=request_headers(url), timeout=45, allow_redirects=True)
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
            if family in MONTHLY_FAMILIES and period[:7] != name[5:12]:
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
    # Selalu tarik halaman tahun berjalan & tahun lalu agar 1M, 3M, 6M, 9M, YTD, dan 1Y tercakup
    pages = [
        (OWNERSHIP, ("own5", "own1", "types", "investor")),
        (f"{OWNERSHIP}?year={day.year - 1}", ("own1", "types", "investor")),
        (STATISTICS, ("market",)),
        (BALANCE, ("balance",)),
        (BALANCE + "?page=2", ("balance",)),
    ]
    # Jika Januari, laporan terbaru kemungkinan masih Desember tahun lalu sehingga 1Y butuh 2 tahun lalu
    if day.month == 1:
        pages.append((f"{OWNERSHIP}?year={day.year - 2}", ("own1", "types", "investor")))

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

    kept_monthly_files = {family: set() for family in MONTHLY_FAMILIES}

    for family, links in candidates.items():
        info = status[family]
        if family in MONTHLY_FAMILIES:
            if links:
                # Ambil bulan terbaru dari nama file (format: peng-YYYY-MM-rev-suffix.xlsx)
                latest_month = max(name[5:12] for name in links)
                selected = select_monthly_reports(links.keys(), family, latest_month)
                info["timeframes"] = selected

                # Deduplikasi nama file jika misalnya 1M dan YTD jatuh di bulan yang sama (misal Januari -> Desember)
                unique_targets = []
                seen = set()
                for item in selected.values():
                    fname = item["filename"]
                    if fname and fname not in seen:
                        seen.add(fname)
                        unique_targets.append((fname, links[fname]))
                ordered = unique_targets
            else:
                ordered = []
        else:
            ordered = sorted(links.items(), reverse=True)[:KEEP[family]]

        for name, url in ordered:
            try:
                filename = save_report(family, name, url, args.folder)
                if filename:
                    info["downloads"].append(filename)
                if family in MONTHLY_FAMILIES:
                    kept_monthly_files[family].add(name)
            except (OSError, ValueError, RuntimeError, KeyError, BadZipFile, IndexError, HTTPStatusError, RequestsError) as exc:
                info["errors"].append(f"{name}: {describe_error(exc)}")
                if isinstance(exc, HTTPStatusError) and exc.code in {401, 403, 429}:
                    break

        info["state"] = "partial" if links and info["errors"] else "ok" if links else "unavailable" if info["errors"] else "missing"
        print(f"{family}: {info['state']} ({len(info['downloads'])} downloaded)")
        for message in info["errors"]:
            print(f"  {message}")

    args.status.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")

    # Pembersihan file lama
    for family, pattern in REPORTS.items():
        if family == "balance":
            pattern = re.compile(r"Balancepos\d{8}\.txt")
        files = sorted(path for path in args.folder.iterdir() if path.is_file() and pattern.fullmatch(path.name))
        if family in MONTHLY_FAMILIES:
            # Hanya pertahankan file yang terpilih untuk timeframe (latest, 1M, 3M, 6M, 9M, YTD, 1Y)
            if kept_monthly_files[family]:
                for path in files:
                    if path.name not in kept_monthly_files[family]:
                        path.unlink()
        else:
            for path in files[:-KEEP[family]]:
                path.unlink()


if __name__ == "__main__":
    main()
