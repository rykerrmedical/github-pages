"""
Finds every PDF Ryan has uploaded to archive.org, linked from the site or not.

Why (Ryan, 2026-12-27/28): search is meant to cover all of his archive.org
PDFs, including things shared only on social media. Until now a PDF was found
only when a crawled rykerrmedical.com page linked it.

How it works, each run:
  1. Ask archive.org for every item uploaded by config.ARCHIVE_UPLOADER, so a
     new item is picked up with no list to maintain.
  2. Read each item's file list. Only files Ryan uploaded count ("original");
     the "..._text.pdf" copies archive.org makes are marked "derivative".
  3. Skip config.ARCHIVE_SKIP_ITEMS, curation/excluded_urls.txt, and exact
     copies of a file (same md5) that is already covered under another name.
  4. PDFs already in the index are always kept. New ones are added a batch at
     a time (config.ARCHIVE_NEW_PER_RUN), so the first catch-up spreads over
     about a week of nights.

If archive.org can't be reached, the last good file list (saved in the index
itself) is used. Without that, one bad night would look like "every PDF was
deleted" and prune_missing_sources would remove them all.
"""
import html
import re
import time
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from concurrent.futures.process import BrokenProcessPool
from urllib.parse import quote

import config
import curation
import pdf_ingest
import reference_citations
import reference_titles
import store
from crawl import SESSION

_MISSING_RUNS_BEFORE_DROP = 3  # an item must be gone this many runs in a row
_MAX_ATTEMPTS = 3              # stop retrying a PDF that never yields text


# ---------------------------------------------------------------- listing

def _get_json(url, params=None, _retry=True):
    try:
        resp = SESSION.get(url, params=params, timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        if _retry:
            time.sleep(3)
            return _get_json(url, params, _retry=False)
        print(f"  ! archive.org request failed ({url}): {e}")
        return None


def _list_items():
    """Identifiers of every item on the account, or None if the answer can't
    be trusted (request failed, empty, or cut short)."""
    data = _get_json("https://archive.org/advancedsearch.php", {
        "q": f'uploader:"{config.ARCHIVE_UPLOADER}"',
        "fl[]": "identifier", "rows": 1000, "output": "json",
    })
    resp = (data or {}).get("response") or {}
    ids = [d["identifier"] for d in resp.get("docs") or [] if d.get("identifier")]
    if not ids or len(ids) < resp.get("numFound", 0):
        return None
    return ids


def _pdf_url(item, name):
    return f"https://archive.org/download/{item}/" + quote(name, safe="/")


def _item_pdfs(item):
    """{pdf_url: md5} for the PDFs uploaded to one item. None if the request
    failed; "gone" if archive.org answers but has no such item."""
    data = _get_json(f"https://archive.org/metadata/{item}")
    if data is None:
        return None
    if not data.get("files"):
        return "gone"
    return {
        _pdf_url(item, f["name"]): f.get("md5") or ""
        for f in data["files"]
        if f.get("name", "").lower().endswith(".pdf")
        and f.get("source") == "original"
        and f.get("private") != "true"
    }


def list_account_pdfs(conn):
    """{item: {pdf_url: md5}} for the whole account, falling back per item to
    the list saved by the last good run."""
    saved = store.get_meta(conn, "archive_items", {}) or {}
    missing = store.get_meta(conn, "archive_items_missing", {}) or {}
    ids = _list_items()
    if ids is None:
        print("  ! could not list the archive.org account; using the last saved list")
        return saved

    current, still_missing = {}, {}
    # An item we know about but that the search left out is still asked for
    # directly, in case the search itself is behind.
    for item in sorted(set(ids) | set(saved)):
        if item in config.ARCHIVE_SKIP_ITEMS:
            continue
        pdfs = _item_pdfs(item)
        time.sleep(0.3)
        if isinstance(pdfs, dict):
            if pdfs:
                current[item] = pdfs
        elif item in saved:
            if pdfs == "gone":
                still_missing[item] = missing.get(item, 0) + 1
                if still_missing[item] >= _MISSING_RUNS_BEFORE_DROP:
                    print(f"  archive.org item '{item}' has been gone {still_missing[item]} runs; dropping it")
                    continue
            print(f"  ! no file list for archive.org item '{item}'; using its last saved list")
            current[item] = saved[item]
    store.set_meta(conn, archive_items=current, archive_items_missing=still_missing)
    return current


# ---------------------------------------------------------------- planning

def _item_of(url):
    m = re.search(r"/download/([^/]+)/", url)
    return m.group(1) if m else ""


def plan(conn, site_pdfs, excluded_patterns, by_permalink):
    """Decides what this run does with the account's PDFs. Returns
    (known, new, md5s):
      known  PDFs already in the index: always checked, never capped
      new    this run's batch of PDFs to add, in order
      md5s   {pdf_url: md5}, used to spot a changed file without a request
             per PDF"""
    items = list_account_pdfs(conn)
    md5s = {url: md5 for pdfs in items.values() for url, md5 in pdfs.items() if md5}
    urls, excluded = curation.filter_excluded(
        sorted({u for pdfs in items.values() for u in pdfs}), excluded_patterns)
    superseded = pdf_ingest.find_superseded_pdf_urls(set(urls) | set(site_pdfs))
    urls = [u for u in urls if u not in superseded]

    indexed = {r[0] for r in conn.execute("SELECT source_id FROM sources WHERE source_type='pdf'")}
    with_page = set(reference_pages_by_pdf(by_permalink))
    site_pdfs = set(site_pdfs)

    # Exact copies: keep whichever is linked from the site, else already
    # indexed, else has a reference page, else is not in a "last" item.
    def preference(u):
        return (u not in site_pdfs, u not in indexed, u not in with_page,
                _item_of(u) in config.ARCHIVE_LAST_ITEMS, u)

    kept, seen_md5, copies = [], set(), 0
    for u in sorted(urls, key=preference):
        md5 = md5s.get(u)
        if md5 and md5 in seen_md5 and u not in site_pdfs:
            copies += 1
            continue
        if md5:
            seen_md5.add(md5)
        kept.append(u)

    extra = [u for u in kept if u not in site_pdfs]
    known = [u for u in extra if u in indexed]
    attempts = store.get_meta(conn, "archive_attempts", {}) or {}
    waiting = [u for u in extra if u not in indexed]
    given_up = [u for u in waiting if attempts.get(_attempt_key(u, md5s), 0) >= _MAX_ATTEMPTS]
    waiting = [u for u in waiting if u not in set(given_up)]

    def order(u):
        item = _item_of(u)
        return (item in config.ARCHIVE_LAST_ITEMS, item not in config.ARCHIVE_FIRST_ITEMS,
                attempts.get(_attempt_key(u, md5s), 0), u)

    waiting.sort(key=order)
    new = waiting[:config.ARCHIVE_NEW_PER_RUN]
    print(
        f"\narchive.org account: {len(items)} item(s) with PDFs; {len(known)} unlinked PDF(s) already indexed, "
        f"{len(new)} to add this run, {len(waiting) - len(new)} waiting for later runs "
        f"({len(excluded)} excluded, {copies} exact copies skipped)"
    )
    for u in given_up:
        print(f"  ! given up after {_MAX_ATTEMPTS} tries (no usable text, or it fails to open): {u}")
    return known, new, md5s


def _attempt_key(url, md5s):
    return f"{url}|{md5s.get(url, '')}"  # a replaced file starts over


def record_attempts(conn, tried, md5s):
    """Counts the PDFs that were tried and still aren't indexed. Skipped when
    nothing at all succeeded: that means archive.org was down, not that every
    file is bad."""
    indexed = {r[0] for r in conn.execute("SELECT source_id FROM sources WHERE source_type='pdf'")}
    failed = [u for u in tried if u not in indexed]
    if not failed or len(failed) == len(tried):
        return
    attempts = store.get_meta(conn, "archive_attempts", {}) or {}
    for u in failed:
        key = _attempt_key(u, md5s)
        attempts[key] = attempts.get(key, 0) + 1
    store.set_meta(conn, archive_attempts=attempts)


# ---------------------------------------------------------------- crash safety

_pool = None


def isolated(fn, *args):
    """Runs fn in a separate process. pymupdf has crashed outright on a bad
    PDF before (a native segfault, 2026-10-02), which no try/except can catch.
    Here that would end the whole nightly run, and the same PDF would do it
    again every night. In its own process it just counts as one failed PDF."""
    global _pool
    if _pool is None:
        _pool = ProcessPoolExecutor(max_workers=1)
    try:
        return _pool.submit(fn, *args).result(timeout=config.ARCHIVE_PDF_TIMEOUT_SECONDS)
    except BrokenProcessPool:
        close_pool()
        raise RuntimeError("the PDF reader crashed on this file")
    except FutureTimeout:
        close_pool()
        raise RuntimeError(f"gave up after {config.ARCHIVE_PDF_TIMEOUT_SECONDS} seconds")


def close_pool():
    global _pool
    if _pool is None:
        return
    for proc in list((getattr(_pool, "_processes", None) or {}).values()):
        proc.kill()
    _pool.shutdown(wait=False)
    _pool = None


# ---------------------------------------------------------------- card links

def reference_pages_by_pdf(by_permalink):
    """{pdf_url: reference page URL} from each page's "View PDF on
    Archive.org" link."""
    out = {}
    for permalink in sorted(by_permalink):
        link = by_permalink[permalink].get("pdf_link")
        if link:
            pdf = pdf_ingest._canonicalize_pdf_url(html.unescape(link))
            out.setdefault(pdf, f"https://{reference_citations.REFERENCES_HOST}{permalink}")
    return out


def link_pdfs_to_reference_pages(conn, by_permalink):
    """A paper with a reference page opens that page from its search card;
    otherwise it opens the archive.org file (Ryan, 2026-12-28). Runs over
    every stored third-party PDF each time, so a reference page added or
    removed later takes effect without re-reading the PDF.

    Two cases, both using what the search server already does:
      - The page is also a citation source (one of Ryan's documents cites
        it): links_to points there, so the paper and its citation blurb come
        out as one card instead of two.
      - It isn't: the card's own link is set to the reference page.
    Returns how many PDFs open a reference page."""
    if not by_permalink:
        return 0  # no rykerr-references checkout: leave things as they are
    pages = reference_pages_by_pdf(by_permalink)
    host = f"https://{reference_citations.REFERENCES_HOST}/"
    cited = {r[0] for r in conn.execute("SELECT source_id FROM sources WHERE source_type='citation'")}
    linked = 0
    for (pdf_url,) in conn.execute("SELECT source_id FROM sources WHERE source_type='pdf'").fetchall():
        if pdf_ingest.content_type_tag(pdf_url):
            continue  # Ryan's own documents keep their page links
        page = pages.get(pdf_url)
        rows = conn.execute(
            "SELECT id, locator, locator_url, links_to, source_title FROM chunks "
            "WHERE source_type='pdf' AND source_id=?", (pdf_url,)
        ).fetchall()
        title = None
        if page:
            linked += 1
            if not curation.resolve_title_override(pdf_url):
                title = reference_titles.title_for(page)
        for row_id, locator, locator_url, links_to, old_title in rows:
            if not page and not ((locator_url or "").startswith(host) or (links_to or "").startswith(host)):
                continue
            m = re.match(r"pages? (\d+)", locator or "")
            url = pdf_ingest.locator_url_for_page(pdf_url, m.group(1)) if m else pdf_url
            target = None
            if page in cited:
                target = page
            elif page:
                url = page
            new = (url, target, title or old_title)
            if new != (locator_url, links_to, old_title):
                conn.execute("UPDATE chunks SET locator_url=?, links_to=?, source_title=? WHERE id=?", new + (row_id,))
    conn.commit()
    return linked
