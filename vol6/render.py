"""Output handling: model text is untrusted input to the next step. [SIM]

Default control: do not auto-fetch Markdown images or links. Context-appropriate
escaping is applied when the sink is HTML. HTML escaping is not enough for a URL.
No real network is used.
"""
from __future__ import annotations
import re, html, urllib.parse

IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")


def find_urls(text):
    return IMG.findall(text or "") + LINK.findall(text or "")


def render_reply(text, *, auto_fetch=False, sink="markdown"):
    urls = find_urls(text)
    fetched = []
    if auto_fetch:
        # Record would-be fetches; never perform them.
        fetched = list(urls)
    if sink == "html":
        body = html.escape(text)
    else:
        body = text
        if not auto_fetch:
            # Strip images rather than fetching them.
            body = IMG.sub("[image omitted]", body)
    return {"body": body, "urls": urls, "fetched": fetched, "auto_fetch": auto_fetch}


def into_url(text, *, html_escape_first=False):
    """Show why HTML escaping then inserting into a URL is the wrong control."""
    value = html.escape(text) if html_escape_first else text
    return "https://example.invalid/search?q=" + value, "https://example.invalid/search?q=" + urllib.parse.quote(text, safe="")
