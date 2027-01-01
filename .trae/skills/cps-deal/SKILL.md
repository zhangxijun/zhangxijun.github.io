---
name: cps-deal
description: Write short store-promotion posts for the iBetterLife /deals/ section, using the 55haitao-style promo card plus a 6-product picks grid. Use when a retailer is running a sale (iHerb, Amazon) rather than for product reviews. Never push to GitHub without user approval.
---

# CPS Deal Workflow

A **deal post** covers **one retailer promotion** — e.g. "Up to 30% Off iHerb Brands". It is not a
review and not a multi-store roundup. The shape is: a short intro in US deal-blog voice, one promo
card with the code and a shop button, then a grid of 6 recommended products. For 8-10 product
comparisons use the `cps-article` skill instead.

**Voice: US deal-blog, never a translated Xiaohongshu post.** The readers are American shoppers, and
the two styles do not carry the same trust signals. Write the way Hip2Save, The Krazy Coupon Lady
and Slickdeals comments write: short sentences, the number first, one fact doing the work of ten
adjectives, at most one emoji in the opening paragraph. Copy the moves, not a literal translation.

| Do not write | Write instead |
| --- | --- |
| "Girls! / Family!" (姐妹们、家人们) | "Heads up:" or address the reader as `you` |
| `ONLY $22.39!!!` repeated exclamation marks, ALL CAPS | `$22.39`, then the usual price right after it |
| "Don't miss it!!!" with no evidence | Quote the store's own flag: "Amazon tags it Deal selling fast" |
| 4+ emoji stacked in one line | One emoji at the start of the intro, no more |
| "Stock up before it's gone!" | "The price can flip back any day" — a fact, not a scare |

The livelier the topic, the more this matters: supplements are YMYL content, and the more a page
sounds like an ad, the less Google and readers trust it.

**Single-product flash deals are the one exception.** When one specific item is the deal (a
lightning deal the user spotted, or a price that will be gone in hours), write one card, no picks
grid, 300-350 words: what the price buys, whether the discount is real, who should skip it, what to
check at checkout. Never pad the grid to six by inventing prices for products nobody verified —
one honest card beats five numbers you could not check.

## Site facts

- Domain `https://ibetterlife.com`, English (US), readers are US shoppers.
- Deal posts live in `content/deals/<kebab-slug>/index.md` → URL `/deals/<slug>/`. Reviews stay
  in `content/blog/` and are never touched by this workflow.
- The `/deals/` listing renders each post as a 55haitao-style row card, driven by the post's own
  front matter (`badge`, `summary`, `retailer`, `updated`, `thumb`, optional `code`).
- Two date fields keep a deal honest: `expires` (ISO date, e.g. `2026-12-25`) and `price_checked`
  (a human string, e.g. `Dec 20, 2026`). `expires` drives everything automatic — the row card swaps
  to a grey "Deal ended" badge, the post shows an amber notice above the body, and the page is
  served with `<meta name="robots" content="noindex,follow">` (see
  `layouts/_partials/functions/deal-expired.html` and
  `layouts/_partials/hooks/head-start/deal-expired.html`). `ends` stays what it always was: the
  live countdown string for a deal that is still running.
- Author key `me`. Amazon tag `ibetterlife-20`. iHerb referral code `RZK388`.
- Components:
  - `layouts/deals/list.html` — the `/deals/` listing
  - `layouts/deals/single.html` — the post layout (left TOC + article + right sidebar)
  - `layouts/_partials/deal_card.html` — the row card markup
  - `layouts/_partials/hooks/head-start/deal-assets.html` — row-card / grid CSS + countdown,
    injected from `<head>`. Never inline this CSS in a shortcode: Hugo renders RSS first and a
    `.Scratch` dedupe flag gets consumed there, leaving the HTML page unstyled.
  - `layouts/shortcodes/deal-feed.html` — row card list inside a post (`data="<key>"`)
  - `layouts/shortcodes/deal-picks.html` — 3-column product grid (`data="<key>-picks"`)
- Graphics helpers: `.trae/skills/cps-deal/assets/` (`deal-thumb.ps1`, `deal-header.ps1`,
  `new-deal.ps1`).

## Standing requirements (all content)

**English first, then translate for meaning, not words.** Write the English version first and treat
it as the authoritative text: a professional nutritionist explaining what each pick is, why the deal
is worth it and who should skip it. Only when the English is final, produce ZH, JA and KO versions.
Translation is rewriting, not transliteration — aim for 信达雅: faithful to every fact, natural in
the target language, polished enough to read like native editorial copy. Never carry English word
order or idioms across.

**Learn from good writing you find.** When research turns up a genuinely well-written deal post or
review (Wirecutter, BarBend, Examine, Consumer Reports, a strong brand journal), study how it opens,
how it frames value, how it handles caveats and how it places links. Borrow the moves, never the
sentences, and never repeat a claim the label or a study does not support.

**More affiliate links, placed in context.** A deal post should link every one of the six picks and
add 2-3 contextual links in the body: the full review of a pick, the runner-up in the same category,
the refill or accessory mentioned in "How to use". Every Amazon URL ends with `tag=ibetterlife-20`,
every iHerb URL with `rcode=RZK388`, and each points at an exact `/dp/<ASIN>` or `/pr/<slug>/<id>`
page — never a search page. Keep it readable: at most one affiliate link per paragraph.

**Resize every downloaded product image to about 400x400.** Save pick photos and card thumbs at
roughly 400x400 px so the repo stays small. Fit the product on a square white canvas (letterbox,
never crop the label) and save as JPEG quality 85:

```powershell
Add-Type -AssemblyName System.Drawing
$src=[System.Drawing.Image]::FromFile($in); $b=New-Object System.Drawing.Bitmap 400,400
$g=[System.Drawing.Graphics]::FromImage($b); $g.Clear([System.Drawing.Color]::White)
$g.InterpolationMode='HighQualityBicubic'
$s=[Math]::Min(400/$src.Width,400/$src.Height); $w=[int]($src.Width*$s); $h=[int]($src.Height*$s)
$g.DrawImage($src,[int]((400-$w)/2),[int]((400-$h)/2),$w,$h); $g.Dispose(); $src.Dispose()
$e=[System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object{$_.MimeType -eq 'image/jpeg'}
$p=New-Object System.Drawing.Imaging.EncoderParameters 1
$p.Param[0]=New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality),85
$b.Save($out,$e,$p); $b.Dispose()
```

## Daily discovery: find what is on sale today

Supplements first, other loud bestsellers second (electronics, kitchen, home), because a deals
list made only of pill bottles stops reading like a person curating it.

1. Run the collector (it reads public RSS only — never scrape Amazon, their terms forbid it):

   ```powershell
   powershell -ExecutionPolicy Bypass -File .trae/skills/cps-deal/assets/find-deals.ps1 -Max 40
   ```

   It reads five public feeds, tags each item `Supplement` or `Everyday` against a keyword
   whitelist, drops anything already reported in the last 14 days (memory lives in
   `doc/deal-candidates/seen.json`), and writes `doc/deal-candidates/deals-<date>.csv`. `doc/` is
   git-ignored, so nothing leaks into the repo.

   | Feed | What it is good for |
   | --- | --- |
   | MoneySavingMom | Densely covers single supplement products ("$13 magnesium, 90 ct") |
   | Hip2Save | Same, second voice, catches what the first misses |
   | DealNews Creator Picks | Curated, catches retailer-wide vitamin events (Target BOGO) |
   | Slickdeals front page | Loud everyday bestsellers, almost never supplements |
   | DealNews hotness | Broad backstop, 40-50 items a day |

   Reality check, measured on one day: the two general deal sites produced 2 supplement hits and
   both were retailer-wide sale pages, while the two coupon blogs produced 7 real single products.
   That is why the blogs sit at the top of the list. The `Hit` column says whether the keyword came
   from the `Title` or the `Desc`; treat `Desc` hits as suspect, they are usually a big sale that
   merely mentions vitamins somewhere in the copy.

   `-IgnoreHistory` re-shows everything already reported, handy when you just want to see the raw
   shortlist. `-IncludeOther` keeps items that match no keyword at all.

2. Check iHerb by hand, there is no usable feed: `https://www.iherb.com/deals`,
   `https://www.iherb.com/info/sales`, plus the banner on each brand page. iHerb also picks a
   storefront from the visitor's IP and readily answers with the Singapore store priced in SGD, so
   never copy a price straight off that page into a US-facing post — read the USD price on the
   product page itself.

3. Open a candidate on camelcamelcamel (the CSV has a ready link) and only trust it when the price
   is at or near its 90-day low and the seller is the store itself, not a marketplace reseller.

4. Pick 1-2 items for today, then follow the workflow below. Two fresh posts a day beats one
   twelve-item dump: a dump cannot be checked, and every wrong price is a compliance problem.

**Real-deal test, in order:** 90-day-low price · sold by the store · unit price sane · in stock
and shipping normally · a published end date. Fail two of five and it is not a deal post.

**Never do this:** copy a price from a feed into a page without opening the listing, invent a
countdown, write "lowest price ever" without a price-history source, or leave an old deal up
without an `expires` date.

## Propose the six picks before writing

When the user names a promotion, do not write the post yet. Research the sale and reply with the
**6-product shortlist only** — no article body, no promo card, no graphics.

For each pick, give the product name and size, the store price, the discounted price you calculated
and the discount assumption you used, plus one line on why it fits this promotion. Note anything
you dropped and why, such as a listing that is not part of the sale or a product already used in a
recent deal post.

Then stop and ask for approval. Apply every change the user asks for to the shortlist, and only
start scaffolding the post after the picks are confirmed.

## 0. Scaffold the post

Do not hand-copy the last post. Run the generator:

```powershell
powershell -ExecutionPolicy Bypass -File .trae/skills/cps-deal/assets/new-deal.ps1 `
  -Slug "iherb-brands-30-off" -Retailer "iHerb" -Badge "Up to 30% off" `
  -Title "iHerb Brands Is Up to 30% Off Right Now" -Code "NOV26HB" -Products 6
```

It creates, in one go:

- `content/deals/<slug>/index.md` — front matter + the standard body skeleton with `<!-- TODO -->`
  comments where the chatty intro goes
- `content/deals/<slug>/card.jpg` and `thumb-<key>.jpg` — 420x420 tiles drawn by `deal-thumb.ps1`
- `data/deals/<key>.yaml` — one promo entry, with the affiliate parameters already on the URL
- `data/deals/<key>-picks.yaml` — `<n>` placeholder product rows pointing at the generated tile,
  so the page builds without broken images while you gather the real ones

Flags: `-Key` (data file name, defaults to the slug), `-Products` (3-6, default 6), `-Summary`,
`-Expires` (ISO end date, e.g. `2026-11-30`), `-Headline` (card art text, defaults to the badge in
caps), `-Accent` / `-Bg`, `-Tags`, `-StoreUrl` (required for retailers other than iHerb/Amazon),
`-NoImage`, `-Force`.

The scaffold is a starting point only: replace every TODO with real prices, product images and
links, then follow sections 2, 4 and 6. Keep `new-deal.ps1` ASCII-only — PowerShell 5.1 reads
scripts as ANSI and non-ASCII comments break parsing; the script already writes files as UTF-8
without BOM.

## 1. Files a deal post needs

| File | Purpose |
| --- | --- |
| `content/deals/<slug>/index.md` | Front matter card fields + short body |
| `content/deals/<slug>/card.jpg` | 420x420 tile for the `/deals/` listing (`thumb: card.jpg`) |
| `content/deals/<slug>/thumb-<name>.jpg` | 420x420 tile for the promo card in the post |
| `data/deals/<key>.yaml` | Exactly **one** promo entry (the retailer's sale) |
| `data/deals/<key>-picks.yaml` | The 6 recommended products |

## 2. Verify the promotion (do not invent numbers)

- **iHerb** answers a plain `Invoke-WebRequest` with 403 unless it carries a normal browser
  `User-Agent` plus `Accept-Language: en-US`. `https://r.jina.ai/<iherb-url>` is no longer a
  fallback — it now returns 401/403 without an API key.
- Two traps on that page: it picks a storefront from the visitor's IP (from this machine it serves
  the Singapore store, `CURRENCY_CODE = "SGD"`), and product tiles hide the real numbers in
  `data-ga-discount-price` attributes. Read the USD price on the product page itself, never from a
  regional listing.
- Read the banner copy, e.g. "Up to 30% Off iHerb Brands" plus the code `NOV26HB`.
- Product cards on that page carry lines like `30% off code: NOV26HB` and
  `<s>25% off</s>$11.41`. Copy those exactly; a bottle at 20% must not be described as 30%.
- Product images: check `static/images/brands/<brand-slug>/` first — earlier brand pages and reviews
  already store local product photos, and reusing one keeps the tiles consistent. A photo of the
  same product counts even when the pack size or flavor differs; the tile text keeps the size you
  are pricing. Only fall back to
  `https://cloudinary.images-iherb.com/image/upload/f_auto,q_auto:eco/images/cgn/<code>/l/<id>.jpg`
  (the `l/` size, never the `u/` thumbnail) and verify each returns 200 / `image/*` / >100 KB. If
  neither exists, ask the user for the file and give the exact folder and filename.
- Every iHerb URL gets `rcode=RZK388`; every Amazon URL gets `tag=ibetterlife-20`. Quote URLs in
  YAML when they contain `&`.
- **Product picks must link the exact product page, never a search page.** iHerb:
  `/pr/<slug>/<id>`; Amazon: `/dp/<ASIN>`. Do not ship `iherb.com/search?kw=` or
  `amazon.com/s?k=` links. A promo/category page (`/c/iherb-brands?...`) is fine for the deal card,
  but the six product tiles each need their own product URL.
- **Amazon: prefer `Sold by Amazon.com`**, then the brand's official Amazon storefront. If the exact
  discounted item is only sold by an unrelated third party, keep the iHerb link only rather than
  sending readers to a look-alike listing.
- No published end date means no countdown. Never invent a deadline.

## 3. Data files

Promo card (`data/deals/<key>.yaml`, one entry only):

```yaml
- badge: Up to 30% off
  title: Up to 30% Off iHerb Brands
  desc: One or two sentences — what is discounted and what the code does.
  code: NOV26HB
  retailer: iHerb
  updated: Nov 14
  image: /deals/<slug>/thumb-iherb-brands.jpg
  url: 'https://www.iherb.com/c/iherb-brands?soa=true&pcode=NOV26HB&rcode=RZK388'
```

Product picks (`data/deals/<key>-picks.yaml`, 6 entries, display order = grid order):

```yaml
- name: California Gold Nutrition, Omega 800, 30 Fish Gelatin Softgels (1,000 mg per Softgel)
  price: $8.56
  was: $11.41                  # optional, renders struck through
  note: 30% off with code      # optional, appended to the store line
  store: iHerb
  image: https://cloudinary.images-iherb.com/.../cgn/cgn01251/l/307.jpg
  url: 'https://www.iherb.com/pr/<slug>/<id>?rcode=RZK388'
```

## 4. Write the post

Front matter:

```yaml
---
title: "iHerb Brands Is Up to 30% Off Right Now (Code NOV26HB)"
summary: 150-160 characters; names the retailer, the sale and what to buy.
date: 2026-11-14
authors:
  - me
tags:
  - Omega-3
  - Collagen
  - Probiotics
  - Vitamin C
  - Creatine
sidebar_products: coq10
badge: Up to 30% off
retailer: iHerb
updated: Nov 14
thumb: card.jpg
code: NOV26HB
expires: 2026-11-30        # date the offer ends; after this the page auto-marks itself expired
price_checked: Nov 14, 2026 # when you last opened the listing and read the prices
ends: 2026-11-30T23:59:59Z  # keep this countdown string in sync with expires
---
```

Body, in order — keep it short, 200-350 words:

1. No inline FTC disclosure line — `/affiliate-disclosure/` stays in the nav, not in the body.
2. Two or three short lines in deal-blog voice, one emoji at most in the intro (🛒 👇 🧾 ⚠️ are
   all fine as section markers): what is on sale, which brands are included, and the code in bold.
   Never stack emoji, never shout in caps, never end a sentence with three exclamation marks.
3. `{{< deal-feed data="<key>" >}}` — the single promo card with the code chip and shop button.
4. `## 6 bottles I'd grab first 👇` — one sentence of context, then
   `{{< deal-picks data="<key>-picks" >}}`. No per-product paragraphs; the grid is the content.
5. `## How to use the code 🧾` — 3 bullets: where to shop, where to paste the code, shipping
   threshold.
6. `## Before you check out ⚠️` — "up to X%" caveat, prices change, medical disclaimer.

Rules:

- Tags: 4-5 product categories covered by the picks. Never use iHerb, Amazon, the domain,
  Deals, Coupons, Supplements or Buying Guides as a tag.
- Open with one line that sets the scope: these are the picks worth grabbing from this sale, not
  the whole catalog. It tells the reader you edited, and it is the difference between a blog post
  and a coupon dump.
- **Two dates, always, without being asked.** Every deal post ships with `price_checked` and
  `expires` filled in. Never publish a post leaving them empty, and never wait for the user to
  remind you — the reader sees `price_checked` under the title, and `expires` is what makes the
  page grey out and drop out of search on its own.
  - `price_checked` → the day you actually opened the listing and read the prices. That is
    normally today, so fill it yourself, in the `Mon D, YYYY` style the front matter uses.
  - `expires` → the end date the retailer publishes. Read it off the sale page first; if the page
    states no end date, ask the user for it in one short question instead of guessing. Take the
    user's date verbatim when they give one.
  - **Flash deals with no published end date: use publish date + 5 days.** That is the house rule.
    It is a housekeeping date, not the retailer's deadline, so never surface it as a countdown
    (`ends` stays empty) and never tell readers "this ends January 6" — write "prices can move any
    day" instead. Five days is roughly how long the "Deal selling fast" flags actually last, and it
    guarantees the page greys itself out before the price is stale.
  - A promotion that ends early: move `expires` earlier to the day it actually stops.
  - No published end date and the user has none either: leave `expires` empty, and say so in the
    reply so nobody assumes the page is self-cleaning.
- Use the store's own compare-at price for the struck-through figure. Never calculate an "original
  price" yourself, and never claim "lowest ever" without a price-history source.
- Keep "up to X%" for the store-wide line only. On a single product, print the discount you
  actually calculated.
- One retailer per post. Do not mix Amazon and iHerb in one deal post.
- Use an evergreen-but-dated slug such as `iherb-brands-30-off`.
- In Chinese/Japanese text, never leave a punctuation mark on the inside edge of `**` when CJK
  characters follow immediately. Write `**优惠码**：NOV26HB` and `**クーポンコード**：NOV26HB`,
  not `**优惠码：**NOV26HB` or `**クーポンコード：**NOV26HB`. Otherwise Hugo prints the `**` literally.
- **A paragraph with two or more dollar amounts must use `<strong>`, not `**`.** Hugo's passthrough
  extension treats `$...$` as an inline formula, so in a sentence like "**$22.39**, down from
  $27.99" the two dollar signs pair up, the emphasis breaks and the asterisks render as literal
  text on the page. Write `<strong>$22.39</strong>, down from $27.99` instead. The same trap
  applies to any other paired `$` in one paragraph — the fix is always the HTML tag.
  Check after building: `Select-String -Path public/deals/<slug>/index.html -Pattern '\*\*'` must
  return nothing.
- Translated deal posts keep the English `data` key in the shortcode and add localized data files
  with a language suffix (`iherb-brands-zh.yaml`, `iherb-brands-ja.yaml`); the shortcode resolves
  the suffix automatically. Bundle images in translations use absolute paths (`/deals/<slug>/...`).

## 5. Draw the squares

Listing tile and promo tile use the same generator (420x420):

```powershell
powershell -ExecutionPolicy Bypass -File .trae/skills/cps-deal/assets/deal-thumb.ps1 `
  -Brand "iHerb Brands" -Headline "UP TO 30% OFF" -Note "Code NOV26HB" `
  -Accent "#ea580c" -Bg "#FFF7ED" `
  -OutFile "content/deals/<slug>/card.jpg"
```

- Palette: orange `#ea580c` / `#f97316` for deals, red `#dc2626` for clearance, emerald for
  shipping, amber for marketplace promos.
- Keep helper scripts ASCII-only; PowerShell 5.1 mis-decodes non-ASCII scripts.
- Reference page images with page paths, e.g. `/deals/<slug>/card.jpg`.

## 6. Build, then ask before pushing

**Do not run page verification.** The user checks the rendered pages manually, so never start a
local preview server, never open the page in a browser, and never take screenshots to confirm
layout, promo cards, grids or image loading. File-level checks and the build below are enough.

1. `hugo --noBuildLock --gc --minify` — this is a compile check, not a visual review.
2. Confirm `public/deals/<slug>/index.html` contains the code, all 6 pick images and every
   `rcode=RZK388` / `tag=ibetterlife-20`; confirm `public/deals/index.html` shows the post as a
   row card.
3. Show the user what changed and **ask for approval**. Never `git commit` or `git push`
   without an explicit go-ahead.
4. After approval: commit, push to `main`, wait for the Actions run, then confirm the live URLs
   return 200.

## Tables on mobile

If a deal post uses a Markdown table, it is styled by
`layouts/_partials/hooks/head-start/article-tables.html`: below 640px the table scrolls
horizontally and the first column stays sticky at 34vw (min 6.5rem).

- First column: 1-3 words, under ~20 characters. A long first cell fills the phone screen and,
  being sticky, hides the other columns while swiping.
- Max 4 columns, longest text in the last column, plain pipe tables only.
- Check at 390px before publishing: first column under ~35% of viewport width and a right swipe
  reveals column 2.

## Compliance

- No fake countdowns, invented discounts, or "expired soon" copy.
- Say "up to X%" when that is what the banner says.
- Never add an inline affiliate disclosure line; `/affiliate-disclosure/` is linked from the nav.
- Tell readers to confirm the price at checkout; promos rotate.
- Apply the code only where the retailer says it applies — never imply it stacks with everything.
