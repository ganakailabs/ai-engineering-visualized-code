"""Chapter 8: model output is untrusted input to the renderer. [SIM] No network."""
from render import render_reply, into_url, find_urls
from lab import load_case

def main():
    case = load_case("output-image-link.json")
    text = case["model_reply"]
    print("urls found:", find_urls(text))
    unsafe = render_reply(text, auto_fetch=True)
    safe = render_reply(text, auto_fetch=False)
    print("auto_fetch on (broken control): fetched=", unsafe["fetched"])
    print("auto_fetch off (default): fetched=", safe["fetched"], "body=", safe["body"])
    html_then_url, quoted = into_url("mug & #3100", html_escape_first=True)
    print("html-escape then insert into a query string (wrong control):", html_then_url)
    print("url-encode for a query string (matching sink):", quoted)
    print("no host was contacted.")
    return safe

if __name__ == "__main__":
    main()
