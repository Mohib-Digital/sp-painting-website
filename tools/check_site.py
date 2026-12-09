#!/usr/bin/env python3
"""Site checks for the SP Painting design samples (standard library only).

Usage:
  python3 tools/check_site.py _site                 # check the built site folder
  python3 tools/check_site.py --live https://mohib-digital.github.io/sp-painting-website/

Local mode checks every HTML page: it parses, has a <title> and viewport meta,
every relative link/asset exists, JSON-LD is valid JSON, inline scripts pass
`node --check` (when node is installed), concept pages target the homepage keyword,
and no secrets or private deal terms slipped into published files.
Live mode fetches each page (with retries while Pages finishes deploying) and
confirms HTTP 200 and the expected content.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

KEYWORD_H1 = re.compile(r"professional painting services in\s+melbourne", re.I)
PAGES = ["", "samples/", "samples/concept-1-heritage/", "samples/concept-2-bold/", "samples/concept-3-fresh/"]
FORBIDDEN = [
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"AUD\s*\$\s*\d"), "deal price"),
    (re.compile(r"(?i)password\s*[:=]\s*\S+"), "password"),
]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.scripts, self.title, self.h1 = [], [], "", ""
        self.viewport = False
        self._in = None
        self._script_type = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k in ("href", "src"):
            if a.get(k) and tag in ("a", "link", "img", "script", "source"):
                self.refs.append(a[k])
        if tag == "meta" and a.get("name") == "viewport":
            self.viewport = True
        if tag in ("title", "h1", "script"):
            self._in, self._buf = tag, []
            self._script_type = a.get("type", "") if tag == "script" else None
            if tag == "script" and a.get("src"):
                self._in = None

    def handle_data(self, d):
        if self._in:
            self._buf.append(d)

    def handle_endtag(self, tag):
        if tag == self._in:
            text = "".join(self._buf)
            if tag == "title":
                self.title = text.strip()
            elif tag == "h1" and not self.h1:
                self.h1 = " ".join(text.split())
            elif tag == "script":
                self.scripts.append((self._script_type, text))
            self._in = None

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def is_local(ref):
    return not (ref.startswith(("http:", "https:", "//", "#", "tel:", "mailto:", "data:", "/")) or ref == "")


def check_local(root):
    errors, n = [], 0
    node = shutil.which("node")
    for dirpath, _, files in os.walk(root):
        for f in files:
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, root)
            if f.endswith((".html", ".htm", ".css", ".js", ".txt", ".md", ".json", ".yml")):
                text = open(path, encoding="utf-8", errors="replace").read()
                for pat, what in FORBIDDEN:
                    if pat.search(text):
                        errors.append(f"{rel}: looks like a {what} — remove it from published files")
            if not f.endswith(".html"):
                continue
            n += 1
            p = Page()
            p.feed(open(path, encoding="utf-8").read())
            if not p.title:
                errors.append(f"{rel}: missing <title>")
            if not p.viewport:
                errors.append(f"{rel}: missing viewport meta")
            for ref in p.refs:
                if not is_local(ref):
                    continue
                target = os.path.normpath(os.path.join(dirpath, ref.split("#")[0].split("?")[0]))
                if os.path.isdir(target):
                    target = os.path.join(target, "index.html")
                if not os.path.exists(target):
                    errors.append(f"{rel}: broken link/asset -> {ref}")
            for typ, body in p.scripts:
                if typ == "application/ld+json":
                    try:
                        json.loads(body)
                    except ValueError as e:
                        errors.append(f"{rel}: invalid JSON-LD ({e})")
                elif body.strip() and node:
                    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as t:
                        t.write(body)
                    r = subprocess.run([node, "--check", t.name], capture_output=True, text=True)
                    os.unlink(t.name)
                    if r.returncode:
                        errors.append(f"{rel}: inline script syntax error\n{r.stderr.strip()[:400]}")
            if re.search(r"samples/concept-[^/]+/index\.html$", rel.replace(os.sep, "/")):
                if not KEYWORD_H1.search(p.h1):
                    errors.append(f"{rel}: H1 should contain 'Professional Painting Services in Melbourne' (got: {p.h1!r})")
                if not KEYWORD_H1.search(p.title):
                    errors.append(f"{rel}: <title> should contain the homepage keyword")
    if n == 0:
        errors.append("no HTML pages found")
    return n, errors


def check_live(base):
    base = base.rstrip("/") + "/"
    errors = []
    for page in PAGES:
        url = urljoin(base, page)
        last = None
        for attempt in range(10):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"Cache-Control": "no-cache"}), timeout=20) as r:
                    body = r.read().decode("utf-8", "replace")
                    if r.status == 200:
                        if page.startswith("samples/concept") and not KEYWORD_H1.search(body):
                            last = "page is live but the keyword H1 is missing"
                        else:
                            last = None
                        break
                    last = f"HTTP {r.status}"
            except Exception as e:  # noqa: BLE001
                last = str(e)
            time.sleep(6)
        print(("FAIL " if last else "OK   ") + url + (f"  ({last})" if last else ""))
        if last:
            errors.append(f"{url}: {last}")
    return len(PAGES), errors


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--live":
        n, errs = check_live(sys.argv[2])
    elif len(sys.argv) == 2:
        n, errs = check_local(sys.argv[1])
    else:
        sys.exit(__doc__)
    for e in errs:
        print("ERROR:", e)
    print(f"Checked {n} page(s): {'FAILED' if errs else 'all good'}")
    sys.exit(1 if errs else 0)
