# ConvertHive

Free, privacy-first online file converter: **74 tools** (images, PDF, documents, data, audio/video, utilities).
Every conversion runs **in the visitor's browser**; files are never uploaded. It is a static site, so GitHub Pages hosts it for free.

## Settings: Analytics, AdSense and the feedback form

Open `site_config.py` and fill in the three values, then commit and push (the GitHub Action rebuilds the site):

| Setting | Where to get it | Effect |
|---|---|---|
| `GA_ID` | Google Analytics > Admin > Data streams > Measurement ID (`G-XXXXXXXXXX`) | Loads Google Analytics, only after the visitor accepts analytics cookies |
| `ADSENSE_ID` | AdSense > Account > Settings (`ca-pub-…`) | Adds the AdSense verification tag, `ads.txt`, and loads ads only after the visitor accepts advertising cookies |
| `FEEDBACK_KEY` | web3forms.com: enter your email, the access key is emailed to you | Feedback form emails you; your address is never in the website |

Leave a value empty to switch that feature off. `ENABLE_APPLY` (default `False`) switches the separate "Application photos & documents" section on or off.

## Deploy on GitHub Pages

1. Create a GitHub repo (e.g. `converthive`) and push this folder to the `main` branch.
2. Repo → **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. The included workflow (`.github/workflows/pages.yml`) builds the site and works out the correct canonical URL by itself
   (`https://USER.github.io/REPO`, or your custom domain if a `CNAME` file exists).

Manual build instead: `python3 build.py https://USER.github.io/REPO` then publish the `dist/` folder.

### Strongly recommended: a custom domain
Ranking for competitive terms is much easier on a real domain (e.g. `converthive.app`) than on `user.github.io/repo`.
Put the domain in a file named `CNAME` (just the domain, e.g. `converthive.app`) in the repo root, set it under Settings → Pages, and push.
Rename the brand? Change `SITE` at the top of `build.py` (and the logo text in the same file).

## What is built in for SEO / AEO / GEO

| Area | What was done |
|---|---|
| **SEO** | One fast, static, crawlable page per tool at a short URL (`/heic-to-jpg/`), unique title and meta description, canonical URLs, Open Graph/Twitter cards, `sitemap.xml`, `robots.txt`, category hub pages, breadcrumbs, heavy internal linking, 5 long-tail guides, 404 page, no render-blocking third-party scripts |
| **Keywords** | Pages are built around phrases people really type: *heic to jpg*, *compress image to 100kb*, *merge pdf no watermark*, *mp4 to mp3*, *csv to json*, *compress pdf to 2mb*, plus "problem" entry points on the home page |
| **AEO** (answer engines / featured snippets / voice) | A direct 1–2 sentence answer at the top of each page, numbered how-to steps, question-style FAQs with direct answers, comparison tables, `speakable` markup |
| **GEO** (AI search / LLMs) | `llms.txt`, explicit allow rules for GPTBot, ClaudeBot, PerplexityBot, Google-Extended etc., clear factual statements ("files never leave your device"), honest limitations, an honest CloudConvert comparison page, consistent entity data (Organization, WebSite, WebApplication, FAQPage, HowTo, Article, BreadcrumbList JSON-LD) |
| **Core Web Vitals** | No frameworks, ~15 KB CSS, deferred JS, conversion libraries loaded only when a tool needs them |

## Honest launch checklist (this is what actually moves rankings)

No site can be *guaranteed* a top-3 Google position. New domains typically take weeks to months. Do these:

1. Add the site to **Google Search Console** and **Bing Webmaster Tools**, submit `/sitemap.xml`, and request indexing of the home page and top tools.
2. Get genuine backlinks: post on Product Hunt, Hacker News (Show HN), Reddit (r/InternetIsBeautiful, r/webdev, r/SideProject), Indie Hackers, dev.to, and "alternatives" directories (AlternativeTo, etc.).
3. Pick 10 winnable long-tail pages first (e.g. *compress image to 100kb*, *heic to jpg*, *jfif to jpg*, *compress pdf to 1mb*, *base64 to image*) and add more guides about them over time.
4. Add real traffic data: once you have a domain, add privacy-friendly analytics and update `privacy` copy in `build.py`.
5. Keep adding useful tools: each new tool is a new page that can rank (see below).

## Add a tool
Open `content.py`, call `add(...)` (or `imgconv(...)` for an image format pair), and, if it needs new logic, add a handler to `H` in `assets/app.js`. Rebuild. The page, schema, FAQ, sitemap entry and `llms.txt` line are generated automatically.

## Files
- `build.py` generates every page, sitemap, robots, llms.txt
- `content.py` tool catalogue and copy · `guides.py` articles
- `assets/app.js` conversion engine and UI · `assets/style.css` design
- `vendor/` open-source libraries (pdf.js, pdf-lib, SheetJS, JSZip, lamejs, heic2any, marked, Turndown, mammoth, js-yaml, qrcode), bundled so nothing is fetched from a CDN
