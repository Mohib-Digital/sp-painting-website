# SP Painting & Remodeling: homepage design samples

Homepage design concepts for **Superior Plus Painting & Remodeling**, a painting company in Melbourne.
Built by Mohib Digital. Target keyword: **Professional painting services in Melbourne**.

**Live samples:** https://mohib-digital.github.io/sp-painting-website/

| Concept | Folder | Direction |
|---|---|---|
| 1 · Editorial Craft | `samples/concept-1-heritage/` | Warm paper tones, serif headings, forest green. Calm and premium, for period homes in the inner east. |
| 2 · Local Pro | `samples/concept-2-bold/` | Dark photo hero with a 2-step quote form, yellow actions, trades-style layout built for calls and enquiries. |
| 3 · Colour Studio | `samples/concept-3-fresh/` | Bright white pages, yellow blocks, bento photo tiles, free colour advice and a try-a-colour wall. |

The competitor research behind the redesign is in `docs/competitor-homepage-audit.md`.

Photos are Unsplash stock and reviews, stats and credentials are placeholders labelled "sample". The real site will use the client's own photos and Google reviews.
After approval the chosen concept is rebuilt in WordPress + Elementor.

## Deployment
Every push to `main` runs `.github/workflows/deploy-pages.yml`: checks → build `_site/` → GitHub Pages → live verification.

Run the checks locally:
```bash
bash tools/build_site.sh && python3 tools/check_site.py _site
```
Add `--remote` to also confirm every external image URL loads (CI does this).

`check_site.py` fails the build when a page has:
- an em or en dash, emoji or arrow symbol in visible copy, alt text, meta or JSON-LD
- a banned buzzword (elevate, transform, seamless, unleash, unlock, effortless, "your vision", "look no further", "in today's world")
- the keyword missing from a concept's title, H1, meta description, first 100 words, or fewer than 2 H2s
- a concept under 1,200 or over 2,000 words, a missing `noindex`, or a `robots.txt` that doesn't block crawling
- broken internal links, invalid JSON-LD, inline script syntax errors, or anything that looks like a secret

Working rules for Claude Code sessions are in [`CLAUDE.md`](CLAUDE.md).
