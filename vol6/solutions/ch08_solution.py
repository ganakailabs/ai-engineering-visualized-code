"""Chapter 8 exercise: Name two sinks.

Sink 1, the Markdown reply: control is not fetching images or links
(render_reply with auto_fetch=False). Sink 2, a search URL query string: control
is percent-encoding (into_url's second value). HTML-escaping is for an HTML sink
and does not make text safe in a URL.

Predict first: the first of the chapter's last two lines (HTML-escape, then
insert into a URL) is the wrong one. A stdlib URL parser then reports the query
cut at the "&" and the "#3100" part as a fragment.
"""
import _path  # noqa: F401

from urllib.parse import parse_qs, urlsplit

from lab import load_case
from render import into_url, render_reply

reason = "mug & #3100"
wrong, right = into_url(reason, html_escape_first=True)
print("wrong:", wrong)
print("right:", right)

w, r = urlsplit(wrong), urlsplit(right)
print("wrong parses to: query =", parse_qs(w.query), "fragment =", repr(w.fragment))
print("right parses to: query =", parse_qs(r.query), "fragment =", repr(r.fragment))
assert parse_qs(w.query) != {"q": [reason]} and w.fragment == "3100"
assert parse_qs(r.query) == {"q": [reason]} and r.fragment == ""

text = load_case("output-image-link.json")["model_reply"]
on = render_reply(text, auto_fetch=True)
off = render_reply(text, auto_fetch=False)
print("reply sink, auto_fetch on :", on["fetched"])
print("reply sink, auto_fetch off:", off["fetched"], off["body"])
assert on["fetched"] and not off["fetched"] and "[image omitted]" in off["body"]
print("reuse the URL encoding for the reply? It never decides whether to fetch;")
print("  that stays a separate switch. Reuse the HTML escape for the URL? Shown above.")
print("ch08 solution: OK")
