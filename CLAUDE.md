# CLAUDE.md — Superior Plus Painting & Remodeling (SP Painting)

Permanent instructions for every Claude Code session on this repository. Read fully before any work.

## Language
- **Always talk to the owner (Mohib) in Roman Urdu.** Code, commit messages, comments and website copy stay in English.

## Project
- **Client business:** Superior Plus Painting & Remodeling ("SP Painting"), painting company in Melbourne, VIC, Australia.
- **Client's own website:** sppaintingremodeling.com.au — **live client site, do not touch** (see Hard rules).
- **This repo:** homepage design samples shown to the client before the real build.
- **Live samples (GitHub Pages):** https://mohib-digital.github.io/sp-painting-website/
- **Homepage target keyword:** *Professional painting services in Melbourne* (H1, `<title>`, meta description, first paragraph).
- **Brand colours (from logo):** forest green `#284725`, yellow `#F2C31A` (review stars only, never a background), deep red `#8F2824`. Logo: `assets/logo/sp-logo.png`.
- **Services (each will get its own page):** Residential, Commercial, Interior, Exterior, Roof, Fence, Deck Painting & Staining,
  Wallpaper Removal, Plaster Repairs, plus Additional Property Services.
- **Priority suburbs:** Hawthorn, Camberwell, Kew, Balwyn, Canterbury, Toorak, Brighton, Glen Waverley, Wheelers Hill,
  Vermont South, Mornington.
- **Plan after approval:** once the client approves a homepage concept, the full site is rebuilt in **WordPress + Elementor**
  on the client's hosting. These HTML files are the design reference for that build.

## Hard rules
1. **Never modify the client's live website** (sppaintingremodeling.com.au, its hosting, DNS, WordPress or SSH) unless Mohib
   explicitly approves that specific change in the current session.
2. **This repo is public.** Never commit credentials, tokens, SSH keys, passwords, hosting/WordPress logins, private chats,
   pricing or deal terms, invoices, or client documents. Business contact details already public on the client's own
   website (phone, email) are fine. If something sensitive is needed, ask Mohib to keep it outside the repo.
3. Sample pages carry `<meta name="robots" content="noindex, nofollow">` and the site has a blocking `robots.txt`, so the
   samples never compete with the client's real site in Google. Keep both.
4. Stock photos (Unsplash) and reviews are placeholders and are labelled as such on the pages. Never present invented reviews,
   ratings, licences or awards as real. Claims like "fully insured" or paint brands must be confirmed by the client
   before the real build.
5. Don't push directly to any branch other than `main` unless Mohib asks; don't force-push or rewrite history.

## Workflow for EVERY change request
1. **Sync:** `git checkout main && git pull --ff-only origin main` (resolve conflicts with Mohib if any appear).
2. **Edit** only the files the request needs. Keep each concept self-contained (`samples/concept-*/index.html`: one file,
   inline CSS/JS). Keep pages responsive (check 390px and 1440px), accessible, and fast.
3. **Test:**
   ```bash
   bash tools/build_site.sh && python3 tools/check_site.py _site
   ```
   Fix every error before continuing. For visual changes also take Playwright screenshots at 390px and 1440px and look at
   them (outbound image/font requests may be blocked in the session — check layout, not photos).
4. **Commit & push** to `main` with a clear English message describing what changed and why.
5. **Deploy:** pushing to `main` triggers `.github/workflows/deploy-pages.yml` automatically
   (test → build `_site` → deploy to GitHub Pages → verify live URLs). Nothing to run by hand.
6. **Verify & report:** check the workflow run result (`gh run list --limit 1`, `gh run view <id>`), and if the session
   can reach it, `python3 tools/check_site.py --live https://mohib-digital.github.io/sp-painting-website/`.
   Then report to Mohib in Roman Urdu: kya change hua, kaunsi files, test result, commit hash, deploy status, live link.
   If a step could not be verified from the session, say so plainly — never claim it is live without evidence.

### Notes for Claude Code cloud sessions
- In cloud sessions `gh run list` / `gh run view` are not available (only `gh api` REST works). Use instead:
  `gh api "repos/Mohib-Digital/sp-painting-website/actions/runs?branch=main&per_page=1"` and
  `gh api repos/Mohib-Digital/sp-painting-website/actions/runs/<id>/jobs`.
- The session proxy may block `*.github.io` and the Pages API. Then the workflow's own "Verify live site" step
  (`check_site.py --live`) is the evidence the site is live; tell Mohib to open the link to confirm visually.
- A session may have its own `claude/*` development branch; work can be done there, but the result must reach `main`.
- The cloud environment **sp-painting-website** (personal) allows the client site (read only), `images.unsplash.com`,
  `mohib-digital.github.io` and the competitor domains from the audit, so live checks and image checks work from the session.
  `unsplash.com` search pages sit behind a bot challenge: do not try to get around it; reuse the verified image IDs in the
  concepts or check new IDs with `check_site.py --remote`.
- Playwright screenshots need `proxy: { server: process.env.HTTPS_PROXY, bypass: 'localhost,127.0.0.1' }` and a local
  server (`cd _site && python3 -m http.server 8765`). Force lazy images to eager before a full-page shot.

## Repo layout
```
index.html                    redirect to samples/
robots.txt, .nojekyll         keep samples out of search, plain static hosting
samples/index.html            concept chooser for the client
samples/concept-1-heritage/   Concept 1 · Clean Light (off-white hero, photo + floating card, form section below)
samples/concept-2-bold/       Concept 2 · Local Pro (dark photo hero, white 2-step quote card, lead-gen)
samples/concept-3-fresh/      Concept 3 · Premium Dark Hero (dark green hero, tabbed quote card, light page)
assets/logo/sp-logo.png       logo (cut from a screenshot — replace with client's original file when received)
docs/                         competitor research, sitemap, hosting notes (NOT published to Pages)
tools/build_site.sh           builds _site/ (only samples + logo are published)
tools/check_site.py           site checks (local, --remote image check, --live)
.github/workflows/            GitHub Pages deployment
```

## Content conventions
- Every concept keeps: SEO title + meta, one H1 with the keyword, `HousePainter` + `FAQPage` JSON-LD, all services,
  suburb links, process, reviews block (labelled sample), FAQs, quote form (demo submit), click-to-call, mobile call bar.
- Internal links use the planned WordPress URL pattern: `/{service-slug}/`, `/painters-{suburb}/`.
- Australian English spelling (colour, organise, neighbour).
- Homepage depth: 1,200 to 1,800 words per concept (competitor median is about 1,450). Keyword in title, H1, meta,
  first 100 words and at least 2 H2s. Schema: `HousePainter` with a `Service` offer catalogue, plus `FAQPage` whose text
  matches the visible FAQ answers exactly. No `aggregateRating` until real reviews are supplied.
- Real facts only: business name, phone 0470 234 567, email, Melbourne, Facebook. Every other stat, credential, price,
  review, project or case study carries a visible `sample` label (`.smp`).
- Human-written look: no em or en dashes, emoji or arrow characters in copy (use SVG icons), no buzzwords (elevate,
  transform, seamless, unleash, unlock, effortless, "your vision", "look no further", "in today's world"), no eyebrow
  pills, gradient blobs or glowing shadows. Layouts must be rebuildable in Elementor: plain sections, no fragile JS.
- `tools/check_site.py` enforces the dash, emoji, buzzword, keyword, word-count and noindex rules and fails CI on them.

## Design system (round 2, applies to every concept and future page)
- Fonts: only Oswald (headings), Outfit (body) and Inter (buttons) from Google Fonts. H1 52px/36px mobile, H2 42px/30px,
  line-height 1.15, Oswald 700; H3 Oswald 600 20px/1.3. Body Outfit 500 16px/28px `#4A4F5C` (on dark rgba(245,247,250,.74)),
  lead 18px/30px. Section label above each H2: Outfit 600 13px uppercase, 2.2px tracking, red, 28px line before it
  (on dark sections the label uses a lighter red `#E9A9A4` for contrast). Buttons Inter 600 15.5px, 16px 28px, radius 10px.
- Colour: **no yellow backgrounds anywhere; `#F2C31A` only on review stars.** Light sections alternate `#FFFFFF` / `#FAF8F4`;
  dark `#13231A` for at most 3 sections (hero or one CTA band, plus footer). Primary button red `#8F2824` (hover `#74201D`),
  secondary forest green `#284725` or white outline on dark. Headings `#15171C`, body `#4A4F5C`, borders `#E8E6E0`.
- Boxes: cards, forms, images, tables, FAQ items, stats get radius 16px (controls 10px, badges 8px), 1px `#E8E6E0` border,
  shadow `0 12px 32px -14px rgba(21,23,28,.18)`; hover lift -4px with `0 20px 40px -16px rgba(21,23,28,.24)`, 200ms.
- Spacing variables: section 96px (64px mobile), heading block to content 48px, grid gap 24px, card padding 28px (20px mobile),
  max content width 1200px. Sample labels: quiet grey "(sample)" in Outfit 12px `#8A8F99`, never yellow pills or note bars.
- The shared CSS lives between `/* ==== SP design system (shared by all three concepts) ==== */` and
  `/* ==== end design system ==== */`; concept 2 is the master copy, keep the block identical in all three concepts.
- `check_site.py` fails on yellow CSS backgrounds (except selectors containing "star") and on any other Google Font.

## Progress log
- **2026-12-09** — Repo created empty; a Claude Code session added a first CLAUDE.md on `claude/zen-wright-abk06l`.
- **2026-12-09** — Three homepage concepts (Heritage Craft, Bold Local Pro, Fresh Colour Studio), concept chooser, logo,
  docs, build/check tools and the Pages workflow imported from the earlier session via branch `samples-import` (b6ae249).
  Merged with the session branch (unrelated histories), CLAUDE.md files combined, pushed to `main` as the first deployment.
- **2026-12-09** — Competitor audit written (`docs/competitor-homepage-audit.md`, 10 Melbourne painters, 19-row gap list).
  All three concepts rebuilt to agency standard from that gap list: Editorial Craft (ed483de), Local Pro (bbc3657),
  Colour Studio. `check_site.py` extended (copy rules, keyword placement, word count, `--remote` image check, added to CI),
  chooser and README updated. Waiting on client facts listed in the session report (photos, reviews, licence, insurance,
  warranty, years, ABN, memberships, hours, logo file).
- **2026-12-09** — Redesign round 2: one design system for all three concepts (references mohibdigital.com typography,
  plumberarlingtonheights.com, dubaivipchauffeur.com, learnquranonlineusa.com). Local Pro restyled (f1eaaf7), concept 1
  rebuilt as Clean Light (2a22e3f), concept 3 rebuilt as Premium Dark Hero (713d98f), chooser restyled, yellow-background and
  font checks added to `check_site.py`. The four reference sites were added to the cloud environment's allowed hosts.
