---
name: cps-brand
description: Write English brand profile pages for the iBetterLife /brands/ section, covering what the brand makes, how it differs from rivals, popular products and verifiable awards. Use when adding or editing a supplement brand page. Never push to GitHub without user approval.
---

# CPS Brand Page Workflow

Build one brand profile per page for the `/brands/` section. The job is not to repeat the
brand's About page. It is to answer four questions a shopper already has:

1. What does this company actually make, and on what process or sourcing does it stake its name?
2. How does it differ from the brands sitting next to it on the same shelf?
3. Which products are worth buying, and which are just catalog filler?
4. What has been independently certified or awarded, and what is only marketing?

## Site facts

- Domain `https://ibetterlife.com`, content language English (US).
- Brand pages live in `content/brands/<brand-slug>/index.md`.
- The brand index is `content/brands/_index.md`, rendered from `data/brands.yaml`.
- Templates: `layouts/brands/list.html` (index) and `layouts/brands/single.html` (profile).
- Amazon Associates tag `ibetterlife-20`, iHerb referral code `RZK388`.
- Brand palette: emerald `#059669`, deep green `#064e3b`, mint `#ecfdf5`.

## Standing requirements (all content)

**English first, then translate for meaning, not words.** Write the English version first and treat
it as the authoritative text: a professional nutritionist explaining what the brand makes, how it
differs and who it suits. Only when the English is final, produce ZH, JA and KO versions. Translation
is rewriting, not transliteration — aim for 信达雅: faithful to every fact, natural in the target
language, polished enough to read like native editorial copy. Never carry English word order or
idioms across.

**Learn from good writing you find.** When research turns up a genuinely well-written brand profile
or review (Wirecutter, BarBend, Examine, Consumer Reports, a strong brand journal), study how it
opens, how it frames the brand's real edge, how it handles caveats and how it places links. Borrow
the moves, never the sentences, and never repeat a claim the label or a study does not support.

**More affiliate links, placed in context.** Beyond the product grid and closing buttons, add
contextual links in the profile body: the hero product in "What they are known for", the rival in
"How it compares", the starter product in "Where to start". Every Amazon URL ends with
`tag=ibetterlife-20`, every iHerb URL with `rcode=RZK388`, and each points at an exact `/dp/<ASIN>`
or `/pr/<slug>/<id>` page — never a search page. Keep it readable: at most one affiliate link per
paragraph.

**Resize every downloaded product image to about 400x400.** Save brand-page photos at roughly
400x400 px so the repo stays small. Fit the product on a square white canvas (letterbox, never crop
the label) and save as JPEG quality 85:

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

## Step 1: research before writing

Never write from memory. Collect these first, and keep the source of each fact:

- **Corporate facts** — founding year, headquarters, parent company and acquisition year,
  manufacturing location. Use the brand's own history page plus one independent source.
- **Process and sourcing claims** — fermentation, plant-based calcium, organic certification,
  branded ingredients. These become the "what the brand actually is" section.
- **Awards** — name, year and issuing publication. Awards must come from the brand's product
  page or the awarding publication itself. A page that lists "multiple industry awards"
  without years is not a source.
- **Certifications** — Non-GMO Project, NSF, USP, OU Kosher, Certified Organic, TESTED by
  SuppCo. Note which ones cover the whole line and which cover selected SKUs.
- **Price position** — collect 2 or 3 comparable products and compare cost per serving
  against the closest rivals. Do not guess a "premium" tier without numbers.
- **Which products are actually popular** — iHerb rating and review count on the brand's top
  SKUs, plus Amazon review counts. Ignore a product that has no review base.
- **Internal coverage** — search `content/blog/` for anything already published on this brand,
  so the profile links to it instead of repeating it.

If a fact cannot be verified, leave it out. Do not fill the gap with a plausible sentence.

## Step 2: confirm the outline

Before writing, send the user a short outline: the four sections, **about 10 products** grouped
by category, and the awards you found with years. If the brand runs its own product finder or
quiz, include the How-to-choose section in the outline too (see Step 3d). Wait for approval. This
mirrors the propose-first rule used for buying guides. For a smaller brand whose verified catalog
cannot support about 10 products, explain the gap and get approval for a shorter list.

**Ten is the default, not fifteen.** A 15-product page turns into a catalog dump: the reader
cannot hold that many bottles in their head, the comparison table stops fitting on screen, and
half the entries end up being near-duplicate size variants of the same formula. Ten forces a
real choice. Go above ten only when the brand genuinely sells distinct categories that a shopper
would not otherwise know existed.

**Pick the ten from the brand store, not from a keyword search.** The Amazon brand store page
(`https://www.amazon.com/stores/page/<STORE_ID>`) is ordered by what the brand itself wants to
sell, which tracks bestsellers far more closely than a raw `?k=` search that mixes in sponsored
rivals. The store page is JavaScript-rendered, so `Invoke-WebRequest` returns a shell without the
product list. Work around it in this order:

1. Open a single hero product page and scrape the **A+ comparison module** — the "Compare with
   similar items" block near the bottom of the page. It is the brand's own shortlist and usually
   names 4–6 of its top SKUs.
2. Fetch the category search page (`https://www.amazon.com/s?k=<brand>+vitamins&i=hpc`) and sort
   the results by **review count**. Review count is the closest public proxy for units sold.
   Ignore sponsored rows, competitor ads (`ONE A DAY`, `MegaFood` appear inside a SmartyPants
   search) and look-alike subscription bundles.
3. Keep every product with a real review base, then cut down to ten while preserving coverage of
   each life stage or category the brand actually sells.

Retailer verification follows the usual rule: an Amazon button needs an opened `/dp/` page whose
formula, size and count match the card.

## Step 3: page structure

Front matter:

```yaml
---
title: New Chapter
description: One sentence, 140-160 characters, states what the brand is known for.
show_date: false
reading_time: false
brand_slug: new-chapter
tagline: Ten words or fewer.
monogram: NC
accent: "#7c2d12"
founded: 1982
hq: Brattleboro, Vermont
parent: Procter & Gamble (since 2012)
price_tier: Premium
best_for: Bone health, turmeric blends, fermented multivitamins
amazon: https://www.amazon.com/s?k=new+chapter&i=hpc&tag=ibetterlife-20
iherb: https://www.iherb.com/c/new-chapter?rcode=RZK388
---
```

`amazon` and `iherb` must also exist in `data/brands.yaml` for that slug, with the same URLs.

Use visible hierarchical numbering on section headings. Number each H2 as `1.`, `2.`, and so
on in body order, leaving the opening unnumbered. Number H3 category headings with two-level
numbers that match their parent, such as `3.1` and `3.2`. Individual product names may remain
unnumbered H4 headings.

Body sections, in this order:

1. **Opening (2 paragraphs)** — what the company is and the one claim it rests on. No
   throat-clearing, no "in today's crowded market".
2. **What the brand actually is** — three short labeled pillars (process, ingredient form,
   sourcing). Each pillar explains the mechanism, not the marketing adjective.
3. **How it compares with other brands** — a markdown table with 3 rival brands and rows for
   focus, price tier, distinct claim and best fit, followed by one paragraph saying who
   should pick this brand over each rival. Any table that names specific products closes with a
   `Where to buy` row of plain store-name links (`[Amazon](...)`, `[iHerb](...)`) carrying the
   affiliate parameters, so a reader can act on the comparison without scrolling.
   **If the brand runs its own product finder or quiz** (Centrum's "Choose Your Centrum", Ritual's
   quiz, a "find your formula" wizard), insert a **How to choose** section between *How it
   compares* and *Popular products* — see Step 3d. It is optional: skip it when no such tool
   exists, and keep the numbering contiguous either way (on Centrum the quiz section is `3.` and
   *Popular products* becomes `4.`).
4. **Popular products** — cover **about 10 products**, grouped into H3 categories, each with its
   own unnumbered H4 subsection, a product card and 2-4 sentences covering what it is, the dose
   that decides the pick, who it suits and the caveat. Open the section with a **product
   comparison table** (see below) before the first category. A category may carry its own smaller
   comparison table when it clarifies doses or size variants. The card comes from
   `{{< product-grid data="<brand>" item="N" >}}` backed by `data/products/<brand>.yaml`.
   
   Research both Amazon and iHerb for every selected product; an iHerb-only card is not
   complete until an exact Amazon listing has also been searched for. Add both retailer
   buttons whenever both listings are verified. An Amazon button requires an opened product
   page whose ASIN, formula, size, count and pack quantity match the card; a search-results
   page or a look-alike bottle is not verification. If only one retailer has an exact verified
   listing, keep that retailer's button and omit the other. If neither listing is verified,
   write the product in prose without a card rather than shipping a dead or look-alike link.

   **Product card `image:` field — always use local static images, never CDN URLs.**
   iHerb's Cloudinary CDN paths drift over time and Amazon CDN images require per-ASIN scraping
   that triggers bot protection. Instead, the image field in every brand YAML must point to a
   local Hugo static file using this convention:

   ```yaml
   image: /images/brands/<brand-slug>/<slugified-product-name>.jpg
   ```

   Where `<slugified-product-name>` is the full product name lowercased, stripped of punctuation,
   and spaces replaced with hyphens. Examples:
   - `California Gold Nutrition Omega 800, High Potency, 90 Softgels`
     → `california-gold-nutrition-omega-800-high-potency-90-softgels.jpg`
   - `Doctor's Best High Absorption Magnesium Lysinate Glycinate Chelated, 240 Tablets`
     → `doctors-best-high-absorption-magnesium-lysinate-glycinate-chelated-240-tablets.jpg`

   The directory `static/images/brands/<brand-slug>/` must be created before build and left empty
   (or with placeholder files) for the user to populate manually — see Step 5 for the handoff.
5. **Awards and certifications** — certifications as a bullet list; awards as
   `Year + award name + issuing publication`. Put the brand's own "#1" style claims in a
   separate sentence and label them as the company's claim.
6. **Where the brand is weaker** — 2-3 real drawbacks with numbers: cost per serving versus
   named rivals, tablet burden, thin clinical evidence, SKU gaps.
7. **Buying notes** — size variants, which retailer tends to be cheaper, what to check
   before comparing prices.

## Step 3b: brand imagery from Amazon A+ content

A brand page with only product cards looks like a spreadsheet. Amazon product pages already carry
the brand's own **A+ content** — banners, ingredient diagrams, certification panels — and it is
legitimate to reuse it as section illustration. A page with four images placed at the right
sections reads as editorial instead of as a list.

**Where to find them.** The A+ modules sit in the product HTML you already downloaded for
verification. Extract with:

```python
aplus = set(re.findall(
    r'https://m\.media-amazon\.com/images/S/aplus-media-library-service-media/[a-f0-9\-]+\.__[^"\']+?\.(?:jpg|png)',
    html))
```

Ignore the `__AC_SR150,300___` and `__AC_SR166,182___` variants — those are 150–180 px thumbnail
crops from the comparison strip. Keep the `__CR...,..._PT0_SX970_V1___` and
`__CR...,..._PT0_SX1464_V1___` entries; those are the full-width modules.

**Request a larger render than the page shows.** Amazon's image service honours the `SX` width in
the URL. Take the `..._SX970_...` path from the page and rewrite it to `SX1464` before downloading;
you get roughly 50% more pixels from the same asset. Then downscale to 1200 px wide and save as
JPEG quality 86 into `static/images/brands/<brand-slug>/`:

- `smartypants-hero.jpg` — the lifestyle banner (family, product, headline). Place at the very top
  of the body, above the opening paragraphs.
- `smartypants-<pillar>.jpg` — the three-pillar "why us" panel (nutrient count / nutrient form /
  testing). Place inside **What the brand actually is**, directly after the third pillar.
- `smartypants-<certifications>.jpg` — the certificate logo panel. Place inside **Awards and
  certifications**.
- `smartypants-<formula>.jpg` — a product-specific ingredient or benefit panel. Place in the
  matching product category.

**Sizing rules.** Product card photos stay at 400×400 with a white canvas (Step 5). A+ banners are
wide, not square: keep their aspect ratio and cap width at 1200 px. Never letterbox a banner onto a
square canvas — it produces a 1200×1200 file that is 70% white space.

**Template CSS.** `layouts/brands/single.html` renders `.Content` with no image styling by default.
It already contains:

```css
.bs-body img{display:block;width:100%;height:auto;border-radius:14px;margin:1.25rem 0;border:1px solid #e2e8f0;background:#f8fafc}
```

So markdown images fill the column correctly. Do not add `<figure>` markup —
plain `![alt](/path.jpg)` plus the alt text is enough.

**Attribution.** A+ imagery is the brand's marketing asset, not photography you commissioned. Keep
the page honest by placing it where it illustrates a claim already made in the text, and never let
it stand in for evidence. Alt text should describe what the image shows, not repeat the headline.

## Step 3c: the product comparison table

The reader's hardest job on a brand page is choosing between ten bottles that all look the same.
Give them one table, near the top of **Popular products**, laid out like the comparison strip on an
Amazon detail page but rotated so products are rows — a ten-column table does not fit an 860 px
column and forces horizontal scrolling on a phone.

**Columns, in this order:**

```markdown
| Product | For | Size | Rating | Gummies a day | Price | Per day |
|---|---|---|---|---|---|---|
| [Prenatal Plus](https://www.amazon.com/dp/B0F5HVX21F?tag=ibetterlife-20) | Pregnancy | 120 ct | ★ 4.5 | 3 | $23.99 | $0.60 |
```

- **Product** — the product name, bold-free and **linked to the Amazon `/dp/` buy page** with
  `tag=ibetterlife-20`. No thumbnail, no pack size, no star glyph in this cell. One click from the
  table is the whole point.
- **For** — the life stage or audience, two or three words (`Pregnancy`, `Adult women`, `Ages 2–3`).
- **Size** — the count as it appears on the bottle (`120 ct`, `90 ct`, `80 ct`).
- **Rating** — the star glyph plus the decimal, `★ 4.5`. This is the Amazon average, not a score you
  assigned, and it belongs in its own column so two sizes of the same formula show the same number.
- **Gummies a day / dose** — how many units make one serving.
- **Price** — the shelf price you read, with a `$`.
- **Per day** — `price ÷ (count ÷ dose)`, to the cent.

Rules that keep it readable:

- **One line per cell.** No paragraphs and no `<br>`. A two-line cell breaks the row rhythm and
  makes the table impossible to scan.
- **Do not add a nutrient count column.** It reads as a quality score, it varies by formula for
  reasons the reader cannot judge from a number, and it eats a column that the size and rating
  deserve more. Nutrient counts belong in the prose of each product card.
- **Do not repeat the product name.** If the same formula appears in two sizes, the Size column is
  what distinguishes the rows — the name stays identical.
- **One link per row, on the name.** Resist linking every cell; a table where every value is blue
  becomes a link farm.
- **Cost per day, always.** Price alone hides the fact that the larger box is often cheaper per
  serving.
- **Order by life stage**, matching the H3 categories below, not by price. The table is a map of the
  section that follows.
- **Say the prices are a snapshot** in the sentence introducing the table, with the date you read
  them. Mention size, rating, dose and cost per day in that same sentence so it matches the columns.

## Step 3d: the brand's own product finder

When the brand's site has a product recommendation tool — Centrum's "Choose Your Centrum" quiz,
Ritual's build-your-plan quiz, a "find your formula" wizard — that tool is a ready-made decision
tree written by the brand's own product team. Turn it into a **How to choose** section between
*How it compares* and *Popular products*. It is optional: skip it when no such tool exists, and
keep the H2 numbering contiguous either way (on Centrum the section is `3.` and *Popular products*
becomes `4.`).

**Extract the questions, not the results.** The quiz results step is JavaScript and will not come
back through a fetch. The questions and their option lists do. Fetch the quiz page with WebFetch
and record, for each step, the heading and every option verbatim:

- Centrum, for example: primary health goal (18 options: General Wellness, Growth & Development,
  Bone Health, Brain Function, Energy, Eye Health, Hair Skin Nails, Heart Health, Immune Health,
  Metabolism, Muscle Function, Mental Focus, Maternal Health, Physical Stress Support, Hot Flash
  Support, Sleep Quality Support, Occasional Stress & Anxiety Support, Menopause Support), age
  (5–17, 18–29, 30–39, 40–49, 50–59, 60+), gender (Female, Male, Non-Binary), format (Tablet,
  Gummy, Liquid).

**Write the section in three parts:**

1. **The questions, numbered** — the goal question first (it is the one that changes the
   recommendation most), then age, gender, format. Quote the option lists; do not paraphrase them.
2. **A mapping table** — `| Your answer | What it points to | Bottle on this page |`. Every row
   links to the matching H4 product heading below. Cover the age bands and goals that the products
   on the page can actually answer, and say plainly when a quiz answer points to a product that is
   not on Amazon (Centrum's Liquid format, for example) instead of forcing a match.
3. **What the quiz cannot tell you** — one short paragraph. These tools never ask about
   medications, iron status, pregnancy, or supplements the reader already takes. Tell the reader
   to treat the result as a shortlist and check the label for the dose they are already getting.

**Anchor links need explicit IDs.** Hugo's default heading IDs will not match short labels like
`#kids`, so append an attribute to each H4:

```markdown
#### Centrum Kids MultiGummies, Tropical Punch, 150 count {#kids}
```

Goldmark parses the attribute and the heading keeps its normal text. `hugo --minify` writes the id
without quotes (`<h4 id=kids>`), so verify with a regex that accepts both `id="kids"` and `id=kids`.

**Keep the mapping honest.** The quiz is marketing, not clinical triage. Do not present it as a
recommendation engine that accounts for the reader's health — present it as the brand's own
shortcut, and pair every mapping with the caveat paragraph.

## Award and claim rules

- Never write "award-winning" without the year and the publication.
- A brand's own press page counts as a source for "Vogue.com named it X in 2026" only when
  you attribute it to the brand page, not to Vogue.
- "#1 selling" or "#1 natural calcium brand" are self-reported. State that plainly once.
- Do not convert awards into a quality score. An award is evidence of retail popularity,
  not of efficacy.

## Writing rules

- Lead with a number, a year or a concrete product. No scene-setting.
- Do not write hype adjectives: revolutionary, game-changing, cutting-edge, best-in-class.
- Do not write AI filler: "In today's world", "when it comes to", "it's important to note",
  "delve into", "unlock", "elevate".
- Do not prove your own honesty. Banned: "we verified each claim", "rather than copying the
  brand page", "our research shows". State the fact; skip the process narration.
- Do not fake hands-on testing. No "we took this for 90 days" or invented taste, smell or
  body feel. Buyer impressions must be quoted from iHerb or Amazon reviews with attribution.
- Keep claims inside what the label and certificate say. "905 mg plant calcium per 3 tablets"
  is a label fact; "builds bone density" is a claim that needs a citation or a hedge.

## Links

- Amazon brand button: brand-filtered search
  `https://www.amazon.com/s?k=<brand>&i=hpc&tag=ibetterlife-20`.
- Amazon product button: canonical `https://www.amazon.com/dp/<ASIN>?tag=ibetterlife-20`
  only after opening the page and matching the exact formula, size, count and pack quantity.
  Never substitute a different bottle size or a multipack merely to add an Amazon button.
- Amazon fallback button: when Amazon does not sell the exact bottle shown on the card (for
  example New Chapter's 72-count tablets, where Amazon lists 48-count or 96-count multipacks),
  link to an exact-name search such as
  `https://www.amazon.com/s?k=new+chapter+every+womans+one+daily+40+multivitamin&i=hpc&tag=ibetterlife-20`
  instead of a look-alike `/dp/` page. Keep the query specific to brand, formula and version.
- Every product card should carry an Amazon button; an iHerb-only card is an unfinished card,
  not a deliberate choice.
- iHerb product button: the exact verified `/pr/` URL with `?rcode=RZK388`.
- iHerb brand button: verified brand page `https://www.iherb.com/c/<slug>?rcode=RZK388`. The slug is not
  always the obvious one (`nature-s-bounty`, `nature-s-way`, `21st-century-health-care`,
  `carlson-labs`). Verify the page title before shipping; if no brand page exists, omit the
  iHerb button and keep Amazon only.
- Internal links go to the matching review or buying guide. Do not link a product to a guide
  that does not mention it.

## Language

English only for now. Other languages come later as `index.zh.md`, `index.ja.md`,
`index.ko.md`; the nav item exists only in the English menu, so do not create localized
brand pages without updating `config/_default/languages.yaml` and the index links.

## Step 4: build and hand off

**4a. Strip UTF-8 BOM before building.** This is not optional. GitHub Actions pins Hugo
`0.162.0` (see `hugoblox.yaml`), and that version refuses to parse a YAML file that starts
with a BOM:

```
failed to load data: "data/products/<brand>.yaml:5:1": value is not allowed in this context
```

The local Hugo (0.168+) accepts the same file, so the build passes locally and fails only in
CI, after the commit is already pushed. Files written by tools that emit a BOM (PowerShell 5
`Out-File -Encoding utf8`, some editors) will trigger this. Run the check after creating or
rewriting any YAML or markdown file:

```powershell
cd e:\ibetterlife
foreach ($dir in "data","content") {
  Get-ChildItem $dir -Recurse -File -Include *.yaml,*.yml,*.md | ForEach-Object {
    $b = [System.IO.File]::ReadAllBytes($_.FullName)
    if ($b.Length -ge 3 -and $b[0] -eq 0xEF -and $b[1] -eq 0xBB -and $b[2] -eq 0xBF) {
      $text = [System.IO.File]::ReadAllText($_.FullName).TrimStart([char]0xFEFF)
      [System.IO.File]::WriteAllText($_.FullName, $text, (New-Object System.Text.UTF8Encoding($false)))
      Write-Host "已去除 BOM: $($_.FullName)"
    }
  }
}
```

When writing files programmatically on PowerShell 5, never use `Out-File -Encoding utf8` or
`Set-Content -Encoding utf8` for anything under `data/` or `content/` — both add a BOM. Use
`[System.IO.File]::WriteAllText($path, $text, (New-Object System.Text.UTF8Encoding($false)))`.

Then run `hugo --noBuildLock --gc --minify`. Do not start a preview server or check page layout;
the user reviews pages manually. Confirm only that:

- `/brands/<slug>/index.html` was generated
- visible H2/H3 numbering is present and the product-card count matches the approved list,
  normally about 10
- every image referenced in the body exists under `static/images/brands/<slug>/`, and every card
  `image:` path resolves to a local file
- the hero has 1 Amazon and 1 iHerb affiliate link when both exist, and each product card has
  buttons only for exact verified retailer listings
- the brand index still renders the full card count

Never commit or push without explicit approval.

## Step 5: images — automated download first, manual checklist as fallback

**Amazon product images can be scraped, and they should be.** Do not skip this step and hand the
user a checklist before trying. The recipe that works on PowerShell 5 against Amazon US:

```powershell
# 1. Warm a session, pin currency and locale, then set a US delivery zip.
$s = New-Object Microsoft.PowerShell.Commands.WebRequestSession
foreach ($c in @(@{n='i18n-prefs';v='USD'},@{n='lc-main';v='en_US'},@{n='sp-cdn';v='L5Z9:US'})) {
  $s.Cookies.Add((New-Object System.Net.Cookie($c.n,$c.v,'/','.amazon.com')))
}
Invoke-WebRequest -Uri "https://www.amazon.com/" -UseBasicParsing -WebSession $s -TimeoutSec 60 | Out-Null
Invoke-WebRequest -Uri "https://www.amazon.com/gp/delivery/ajax/address-change.html" -Method POST `
  -Body "locationType=LOCATION_INPUT&zipCode=10001&storeContext=generic&deviceType=web&pageType=Detail&actionSource=glow" `
  -WebSession $s -UseBasicParsing -Headers @{ "Content-Type"="application/x-www-form-urlencoded;charset=UTF-8" } | Out-Null

# 2. Fetch each /dp/<ASIN> page with the SAME session, 4-10s apart.
$r = Invoke-WebRequest -Uri "https://www.amazon.com/dp/$asin" -UseBasicParsing -WebSession $s -TimeoutSec 90
```

Rules that make it reliable:

- **No `User-Agent` header.** Setting one gets you a captcha. `-UseBasicParsing` plus no UA returns
  the real product page at 2–2.5 MB.
- **One session, cookies persisted.** A fresh session per request triggers bot protection.
- **Random 4–10 s between requests.** Twelve ASINs fetch cleanly this way; parallel fetches do not.
- **Verify each response** with `$r.Content -match 'Enter the characters you see'` before parsing.
- **Reuse the downloaded HTML.** The same files that give you title, price and bullets also contain
  the main image (`"hiRes":"https://m.media-amazon.com/..."`) and the A+ modules, so one fetch
  per product covers cards, images and facts.
- **Strip the size suffix for a bigger frame.** `._AC_SL1500_.jpg` is the large render; downloading
  it and downscaling to 400×400 on a white canvas beats requesting a 400 px asset.

Then resize to 400×400 exactly as specified above and save into
`static/images/brands/<brand-slug>/`.

Use the manual checklist below only when automated download genuinely fails — a lenticular or
regional-only listing, a brand that hides A+ content, or an iHerb-only product. For iHerb, Cloudinary
paths still drift and there is no equivalent session trick, so hand those to the user.

**Check what already exists first.** The directory may already hold photos from an earlier article
or brand pass. List it before generating a checklist:

```powershell
Get-ChildItem "e:\ibetterlife\static\images\brands\<brand-slug>" -File -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty Name
```

Match those files to products by name — same line and formula is enough, the pack size or flavor in
the photo may differ (a 30-count or strawberry-flavored bottle of the same product is fine) — and
point the YAML at them. Only the products with no photo of any size belong in the checklist you hand
over, and the card title keeps the size you are actually selling.

**5a. Create the images directory**

Before handing off, create `static/images/brands/<brand-slug>/` (PowerShell):

```powershell
New-Item -ItemType Directory -Force -Path "e:\ibetterlife\static\images\brands\<brand-slug>"
```

**5b. Generate the image checklist file**

Produce a plain-text checklist at `doc/image-checklist-<brand-slug>.txt`. The `doc/` directory
is gitignored, so it is safe to leave locally without committing. Use PowerShell to generate
it from the YAML product list:

```powershell
$dataDir  = "e:\ibetterlife\data\products"
$slug     = "<brand-slug>"          # e.g. "california-gold-nutrition"
$yamlFile = "<brand-yaml>"           # e.g. "california-gold-nutrition.yaml"
$docDir   = "e:\ibetterlife\doc"
New-Item -ItemType Directory -Force -Path $docDir | Out-Null

function Convert-ToSlug([string]$t) {
  $s = $t.ToLower() -replace '[^a-z0-9\s-]','' -replace '\s+','-' -replace '-+','-'
  return $s.Trim('-')
}

$raw = Get-Content "$dataDir\$yamlFile" -Raw
$raw = $raw -replace "`r`n", "`n"
$products = @()
foreach ($line in ($raw -split "`n")) {
  if ($line -match '^- name:\s*(.+)$') { $products += $Matches[1].Trim() }
}

$out = @()
$out += "Image checklist for $slug"
$out += "Place each file in: static/images/brands/$slug/"
$out += "Recommended size: 800x800 JPG"
$out += "---------------------------------------------------"
for ($i = 0; $i -lt $products.Count; $i++) {
  $fn = "$(Convert-ToSlug $products[$i]).jpg"
  $out += ("{0,2}. {1}" -f ($i+1), $products[$i])
  $out += ("     -> {0}" -f $fn)
}
$out += "---------------------------------------------------"
$out += "Total: $($products.Count) images needed"
$out | Out-File -Encoding utf8 "$docDir\image-checklist-$slug.txt"
```

This script parses the brand YAML `name:` lines, slugifies each, and produces a numbered
list of product name → expected filename pairs. Run it once per brand.

`Out-File -Encoding utf8` writes a BOM, which is harmless here because `doc/` is gitignored
and never parsed by Hugo — but do not reuse that pattern for files under `data/` or `content/`
(see 4a).

**5c. Tell the user, do not wait**

In the final handoff message, include all of these:
1. **The directory path** where images go (clickable absolute path, e.g.
   `E:\ibetterlife\static\images\brands\california-gold-nutrition\`)
2. **The checklist file path** (clickable, e.g. `doc/image-checklist-california-gold-nutrition.txt`)
3. **Total count** of images needed
4. **Source hint**: "Right-click → Save image from the iHerb or Amazon product page is fine"
5. **Recommended size**: "800x800 JPG works well, any similar square product photo is fine"

Do **not** start a preview server and do **not** commit the placeholder images directory to git.
Wait for the user to place images and confirm before build, preview, and push.
