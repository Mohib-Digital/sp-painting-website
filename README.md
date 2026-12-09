# SP Painting & Remodeling — homepage design samples

Homepage design concepts for **Superior Plus Painting & Remodeling**, a painting company in Melbourne.
Built by Mohib Digital. Target keyword: **Professional painting services in Melbourne**.

**Live samples:** https://mohib-digital.github.io/sp-painting-website/

| Concept | Folder | Direction |
|---|---|---|
| 1 · Heritage Craft | `samples/concept-1-heritage/` | Premium, editorial, serif. Heritage homes in the inner east. |
| 2 · Bold Local Pro | `samples/concept-2-bold/` | Lead-gen: quote form in hero, phone everywhere, before/after slider. |
| 3 · Fresh Colour Studio | `samples/concept-3-fresh/` | Bright, modern, swatch theme, interactive colour room. |

Photos are Unsplash stock and reviews are placeholders — the real site will use the client's own photos and Google reviews.
After approval the chosen concept is rebuilt in WordPress + Elementor.

## Deployment
Every push to `main` runs `.github/workflows/deploy-pages.yml`: checks → build `_site/` → GitHub Pages → live verification.

Run the checks locally:
```bash
bash tools/build_site.sh && python3 tools/check_site.py _site
```

Working rules for Claude Code sessions are in [`CLAUDE.md`](CLAUDE.md).
