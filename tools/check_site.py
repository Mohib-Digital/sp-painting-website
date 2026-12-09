#!/usr/bin/env python3
"""Site checks for the SP Painting design samples (standard library only).

Usage:
  python3 tools/check_site.py _site                 # check the built site folder
  python3 tools/check_site.py _site --remote        # also confirm every external image URL loads
  python3 tools/check_site.py --live https://mohib-digital.github.io/sp-painting-website/

Local mode checks every HTML page: it parses, has a <title> and viewport meta,
every relative link/asset exists, JSON-LD is valid JSON, inline scripts pass
`node --check` (when node is installed), concept pages target the homepage keyword,
and no secrets or private deal terms slipped into published files.
Copy rules: visible text (including alt/placeholder/aria-label, <title>, meta description and
JSON-LD strings) must not contain em dashes, en dashes, emoji or banned buzzwords. Concept pages
must use the exact homepage keyword in <title>, H1, meta description, the first 100 words after the
H1 and at least two H2s, and carry the noindex robots meta.
Design rules: no CSS background in the brand yellow #F2C31A (or a close shade) except on review stars,
and Google Fonts may only load Oswald, Outfit and Inter.
Live mode fetches each page (with retries while Pages finishes deploying) and
confirms HTTP 200 and the expected content.
"""
import colorsys, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from html.parser import HTMLParser
from urllib.parse import parse_qs, urljoin, urlparse

KEYWORD_H1 = re.compile(r"professional painting services in\s+melbourne", re.I)
DASHES = re.compile("[\u2013\u2014\u2015\u2012]")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D\u2190-\u21FF\u2300-\u23FF]")
BUZZWORDS = re.compile(r"\b(elevat\w*|transform\w*|seamless\w*|unleash\w*|unlock\w*|effortless\w*|your vision|look no further|in today'?s world)\b", re.I)
WORDS_MIN, WORDS_MAX = 1200, 2000
ALLOWED_FONTS = {"Oswald", "Outfit", "Inter"}
COLOR_TOKEN = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|\b(?:yellow|gold|goldenrod|khaki|lightyellow|lemonchiffon)\b", re.I)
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
        self.h2s, self.meta_desc, self.robots = [], "", ""
        self.visible, self.attr_text, self.images = [], [], []
        self._skip = 0          # depth inside <script>/<style>/<template>
        self._h2 = None
        self.body_from_h1 = []  # visible text after the H1 opens
        self._seen_h1 = False
        self.css, self.inline_styles, self.font_links = [], [], []
        self._css_buf = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "template"):
            self._skip += 1
        if tag == "style":
            self._css_buf = []
        if a.get("style"):
            self.inline_styles.append(a["style"])
        if tag == "link" and "fonts.googleapis.com" in (a.get("href") or ""):
            self.font_links.append(a["href"])
        for k in ("alt", "title", "placeholder", "aria-label"):
            if a.get(k):
                self.attr_text.append(a[k])
        if tag == "input" and a.get("type") in ("submit", "button") and a.get("value"):
            self.attr_text.append(a["value"])
        if tag == "meta" and a.get("name") == "description":
            self.meta_desc = a.get("content", "")
        if tag == "meta" and a.get("name") == "robots":
            self.robots = a.get("content", "")
        if tag in ("img", "source"):
            for k in ("src", "srcset", "data-src"):
                for part in (a.get(k) or "").split(","):
                    u = part.strip().split(" ")[0]
                    if u.startswith(("http:", "https:")):
                        self.images.append(u)
        for m in re.finditer(r"url\((['\"]?)(https?://[^)'\"]+)\1\)", a.get("style") or ""):
            self.images.append(m.group(2))
        if tag == "h1":
            self._seen_h1 = True
        if tag == "h2":
            self._h2 = []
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
        if self._css_buf is not None:
            self._css_buf.append(d)
        if self._in:
            self._buf.append(d)
        if not self._skip:
            self.visible.append(d)
            if self._seen_h1:
                self.body_from_h1.append(d)
            if self._h2 is not None:
                self._h2.append(d)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template") and self._skip:
            self._skip -= 1
        if tag == "style" and self._css_buf is not None:
            self.css.append("".join(self._css_buf))
            self._css_buf = None
        if tag == "h2" and self._h2 is not None:
            self.h2s.append(" ".join("".join(self._h2).split()))
            self._h2 = None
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
        if tag in ("script", "style", "template") and self._skip:
            self._skip -= 1


def json_strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from json_strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from json_strings(v)
    elif isinstance(x, str):
        yield x


def parse_color(tok):
    """Return (r, g, b, alpha) for a CSS colour token, or None."""
    t = tok.strip().lower()
    named = {"yellow": (255, 255, 0), "gold": (255, 215, 0), "goldenrod": (218, 165, 32), "khaki": (240, 230, 140),
             "lightyellow": (255, 255, 224), "lemonchiffon": (255, 250, 205)}
    if t in named:
        return named[t] + (1.0,)
    if t.startswith("#"):
        h = t[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        alpha = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha
    nums = re.findall(r"[\d.]+%?", t)
    if len(nums) < 3:
        return None
    vals = [float(n[:-1]) * 2.55 if n.endswith("%") else float(n) for n in nums[:3]]
    alpha = 1.0
    if len(nums) > 3:
        alpha = float(nums[3][:-1]) / 100 if nums[3].endswith("%") else float(nums[3])
    return int(vals[0]), int(vals[1]), int(vals[2]), alpha


def is_yellow(tok):
    """True for the brand yellow #F2C31A and close shades (golds, warm yellows, pale yellow tints)."""
    c = parse_color(tok)
    if not c or c[3] <= 0.02:
        return False
    h, l, s = colorsys.rgb_to_hls(c[0] / 255, c[1] / 255, c[2] / 255)
    return 38 <= h * 360 <= 62 and s >= 0.5 and 0.3 <= l <= 0.92


def style_errors(rel, css_blocks, inline_styles, font_links):
    """Design rules: yellow only on review stars, and only Oswald, Outfit and Inter from Google Fonts."""
    errors = []
    css = re.sub(r"/\*.*?\*/", "", "\n".join(css_blocks), flags=re.S)
    variables = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", css))

    def resolve(value, depth=0):
        if depth > 5:
            return value
        return re.sub(r"var\((--[\w-]+)(?:\s*,\s*([^)]*))?\)",
                      lambda m: resolve(variables.get(m.group(1), m.group(2) or ""), depth + 1), value)

    def check_decls(selector, body):
        for decl in body.split(";"):
            if ":" not in decl:
                continue
            prop, value = (x.strip() for x in decl.split(":", 1))
            if prop.lower() not in ("background", "background-color", "background-image"):
                continue
            for tok in COLOR_TOKEN.findall(resolve(value)):
                if is_yellow(tok) and "star" not in selector.lower():
                    errors.append(f"{rel}: yellow background '{tok}' on '{selector.strip()[:60]}' (yellow is only for review stars)")

    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        check_decls(selector, body)
    for style in inline_styles:
        check_decls("[style attribute]", style)
    for href in font_links:
        for fam in parse_qs(urlparse(href.replace("&amp;", "&")).query).get("family", []):
            name = fam.split(":")[0].replace("+", " ").strip()
            if name not in ALLOWED_FONTS:
                errors.append(f"{rel}: Google Fonts loads '{name}' (only {', '.join(sorted(ALLOWED_FONTS))} are allowed)")
    for imp in re.findall(r"@import[^;]*fonts\.googleapis\.com[^;]*", css):
        errors.append(f"{rel}: load Google Fonts with a <link>, not @import ({imp[:60]})")
    return errors


def copy_errors(rel, texts):
    """Dash, emoji and buzzword rules for text a visitor (or Google) can see."""
    errors = []
    for label, text in texts:
        for pat, what in ((DASHES, "em/en dash"), (EMOJI, "emoji or symbol"), (BUZZWORDS, "buzzword")):
            for m in pat.finditer(text):
                ctx = " ".join(text[max(0, m.start() - 40):m.end() + 40].split())
                errors.append(f"{rel}: {what} {m.group(0)!r} in {label}: ...{ctx}...")
    return errors


def is_local(ref):
    return not (ref.startswith(("http:", "https:", "//", "#", "tel:", "mailto:", "data:", "/")) or ref == "")


def check_local(root, remote=False):
    errors, n = [], 0
    images = {}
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
            ld_text = []
            for typ, body in p.scripts:
                if typ == "application/ld+json":
                    try:
                        ld_text += list(json_strings(json.loads(body)))
                    except ValueError as e:
                        errors.append(f"{rel}: invalid JSON-LD ({e})")
                elif body.strip() and node:
                    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as t:
                        t.write(body)
                    r = subprocess.run([node, "--check", t.name], capture_output=True, text=True)
                    os.unlink(t.name)
                    if r.returncode:
                        errors.append(f"{rel}: inline script syntax error\n{r.stderr.strip()[:400]}")
            visible = " ".join(" ".join(p.visible).split())
            errors += copy_errors(rel, [("visible text", visible), ("alt/placeholder/label text", " | ".join(p.attr_text)),
                                        ("<title>", p.title), ("meta description", p.meta_desc),
                                        ("JSON-LD", " | ".join(ld_text))])
            errors += style_errors(rel, p.css, p.inline_styles, p.font_links)
            for u in p.images:
                images.setdefault(u, rel)
            if re.search(r"samples/concept-[^/]+/index\.html$", rel.replace(os.sep, "/")):
                if not KEYWORD_H1.search(p.h1):
                    errors.append(f"{rel}: H1 should contain 'Professional Painting Services in Melbourne' (got: {p.h1!r})")
                if not KEYWORD_H1.search(p.title):
                    errors.append(f"{rel}: <title> should contain the homepage keyword")
                if not KEYWORD_H1.search(p.meta_desc):
                    errors.append(f"{rel}: meta description should contain the homepage keyword")
                after_h1 = " ".join("".join(p.body_from_h1).split())
                after_h1 = after_h1[after_h1.find(p.h1) + len(p.h1):] if p.h1 and p.h1 in after_h1 else after_h1
                if not KEYWORD_H1.search(" ".join(after_h1.split()[:100])):
                    errors.append(f"{rel}: keyword missing from the first 100 words after the H1")
                if sum(bool(KEYWORD_H1.search(h)) for h in p.h2s) < 2:
                    errors.append(f"{rel}: keyword should appear in at least 2 H2s (found {sum(bool(KEYWORD_H1.search(h)) for h in p.h2s)})")
                if "noindex" not in p.robots:
                    errors.append(f"{rel}: missing <meta name=robots content=noindex> (design samples stay out of Google)")
                words = len(visible.split())
                if not WORDS_MIN <= words <= WORDS_MAX:
                    errors.append(f"{rel}: {words} visible words, aim for {WORDS_MIN} to {WORDS_MAX}")
                print(f"  {rel}: {words} words, {len(p.h2s)} H2s, {len(set(p.images))} external images")
    if n == 0:
        errors.append("no HTML pages found")
    if os.path.exists(os.path.join(root, "robots.txt")):
        if "Disallow: /" not in open(os.path.join(root, "robots.txt")).read():
            errors.append("robots.txt must keep 'Disallow: /' while these are design samples")
    if remote:
        errors += check_images(images)
    return n, errors


def check_images(images):
    """Every external image must answer 200 with an image content type."""
    errors = []
    for url, rel in sorted(images.items()):
        last = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 site-check", "Range": "bytes=0-2047"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    ctype = r.headers.get("Content-Type", "")
                    last = None if r.status in (200, 206) and ctype.startswith("image/") else f"HTTP {r.status} {ctype}"
                    break
            except Exception as e:  # noqa: BLE001
                last = str(e)
                time.sleep(2)
        if last:
            errors.append(f"{rel}: image does not load: {url} ({last})")
    print(f"  checked {len(images)} external image URL(s)")
    return errors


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
    elif len(sys.argv) in (2, 3) and not sys.argv[1].startswith("-"):
        n, errs = check_local(sys.argv[1], remote="--remote" in sys.argv[2:])
    else:
        sys.exit(__doc__)
    for e in errs:
        print("ERROR:", e)
    print(f"Checked {n} page(s): {'FAILED' if errs else 'all good'}")
    sys.exit(1 if errs else 0)
