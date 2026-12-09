# SP Painting & Remodeling: homepage design samples

Homepage design concepts for **Superior Plus Painting & Remodeling**, a painting company in Melbourne.
Built by Mohib Digital. Target keyword: **Professional painting services in Melbourne**.

**Live samples:** https://mohib-digital.github.io/sp-painting-website/

| Concept | Folder | Direction |
|---|---|---|
| 1 · Clean Light | `samples/concept-1-heritage/` | Light off-white hero, headline left, large rounded photo right with a floating info card, quote form in its own section below. |
| 2 · Local Pro | `samples/concept-2-bold/` | Dark photo hero with a white 2-step quote card and a credentials bar, trades-style layout built for calls and enquiries. |
| 3 · Premium Dark Hero | `samples/concept-3-fresh/` | Full-width dark green photo hero with a tall Home/Business quote card, then light sections and a try-a-colour wall. |

All three share one design system: Oswald headings, Outfit body, Inter buttons; white and `#FAF8F4` sections with at most three
dark `#13231A` bands; red `#8F2824` primary buttons, forest green `#284725` secondary; 16px rounded boxes with a 1px `#E8E6E0`
border and soft shadow. Yellow `#F2C31A` appears only on review stars.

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
- a CSS background in the brand yellow or a close shade on anything except review stars
- a Google Fonts link loading any family other than Oswald, Outfit or Inter
- broken internal links, invalid JSON-LD, inline script syntax errors, or anything that looks like a secret

Working rules for Claude Code sessions are in [`CLAUDE.md`](CLAUDE.md).
