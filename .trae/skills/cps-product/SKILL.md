---
name: cps-product
description: Write single-product deep-dive reviews for the iBetterLife /blog/ (Reviews) section — one product, its specs, strengths and honest caveats. Use when the user hands you one product URL or name to review. Not for multi-product comparisons (cps-article) or store promotions (cps-deal). Never push to GitHub without user approval.
---

# CPS Single-Product Review Workflow

One product, one post, published under `/blog/<slug>/` alongside the buying guides. The job is
to answer "is this specific bottle worth buying?" — not to rank ten of them.

| | cps-article | cps-product | cps-deal |
| --- | --- | --- | --- |
| Topic | 8-10 products compared | **one product in depth** | one store promo |
| Length | 1,800-2,500 words | **900-1,500 words** | 300-500 words |
| Reader question | "which one should I buy?" | **"is this one any good?"** | "what is on sale now?" |

## 0. 先检查：这个产品写过吗？

在动手写之前，必须先确认项目里是否已经有过该产品的文章或数据卡。跳过这一步等于重复劳动。

### 检查方法

1. **从 URL 提取唯一标识**：
   - Amazon: `/dp/<ASIN>` 或 `/gp/product/<ASIN>` → 记下 ASIN
   - iHerb: `/pr/<slug>/<id>` → 记下 `<id>`（数字）
   - 其他平台: 记下产品名称里最独特的关键词（品牌 + 活性成分 + 规格）

2. **全文项目搜索**（PowerShell 或工具链）：
   ```powershell
   # 搜 ASIN（Amazon）
   Select-String -Path "e:\ibetterlife\content\blog\*\*.md","e:\ibetterlife\data\products\*.yaml" -Pattern "<ASIN>" -SimpleMatch
   # 搜 iHerb product ID
   Select-String -Path "e:\ibetterlife\content\blog\*\*.md","e:\ibetterlife\data\products\*.yaml" -Pattern "<ID>" -SimpleMatch
   # 搜品牌 + 产品关键词
   Select-String -Path "e:\ibetterlife\content\blog\*\*.md","e:\ibetterlife\data\products\*.yaml" -Pattern "vimerson|vimerson health"
   ```

3. **判断结果**：
   | 搜索结果 | 行动 |
   |---|---|
   | 同一 ASIN / product ID 已存在 | **停止，告知用户已写过**，附上已写文章路径 |
   | 同品牌同品类但不同产品 | 继续写（不同产品独立文章） |
   | 无任何匹配 | 继续写（全新产品） |

4. **品牌页面和数据卡也一并检查**：
   ```powershell
   Test-Path "e:\ibetterlife\content\brands\<brand-slug>\index.md"
   Test-Path "e:\ibetterlife\data\products\<brand-slug>.yaml"
   ```
   如果品牌页面不存在，单品 blog 仍然可以写（数据卡 key 用 `<product-slug>` 而不是 `<brand-slug>`），只是不纳入品牌对照表。

### 为什么这一步不可省

- ASIN / iHerb product ID 是产品的唯一身份证，重复写等于浪费时间
- 同一品牌的不同产品不冲突（例如 Nature Made D3 和 Nature Made B12 各有各的文章）
- 写新文章前先跑对照表脚本 `python scripts/gen_blog_index.py`，确认一下

## 0.5 写完后：更新两个本地索引

单品 blog 写完并通过 Hugo 构建验证后，必须更新两个本地索引文件（都以 `.` 开头，git 自动忽略，不发布到 GitHub）：

```powershell
# 更新单品 blog 索引（品牌、产品、类别、购物链接）
python scripts/gen_blog_index.py

# 更新品牌-产品对照表（如果新建了品牌页面或品牌数据卡）
python scripts/gen_brand_index.py
```

两个脚本的作用：

| 脚本 | 输出 | 作用 |
|---|---|---|
| `gen_blog_index.py` | `.blog-product-index.md` | 扫描所有 `content/blog/*/index.md`，提取 frontmatter（title, tags, sidebar_products, dates）和正文里的 `product-grid data="..."`，按类别和品牌分组列出 |
| `gen_brand_index.py` | `.brand-product-index.md` | 扫描所有 `data/products/<brand>.yaml` 和对应 `content/brands/<brand>/index.md`，列出每个品牌页面下的全部产品卡和单品 blog 匹配关系 |

更新时机：

- **每次新建单品 blog** → 跑 `gen_blog_index.py`
- **每次新建品牌页面或品牌数据卡** → 跑两个
- **每次修改产品名称、链接或规格** → 视情况跑对应脚本

这样两个索引文件始终保持最新，方便以后查"哪些产品写过、哪些品牌有哪些数据卡"。

## Site facts

- Domain `https://ibetterlife.com`, English (US), readers are US shoppers.
- Post lives in `content/blog/<slug>/index.md` (page bundle, images next to the file).
- Author key `me`. Amazon tag `ibetterlife-20`. iHerb referral code `RZK388`.
- Brand palette: emerald `#059669`, deep green `#064E3B`, mint `#ECFDF5`.
- Reuse the existing single card component: `{{< product-grid data="<key>" item="1" >}}`
  (reads `data/products/<key>.yaml`, renders image + stars + specs + affiliate button).

## Standing requirements (all content)

**English first, then translate for meaning, not words.** Write the English version first and treat
it as the authoritative text: a professional nutritionist explaining mechanisms, doses, trade-offs
and who should skip the product. Only when the English is final, produce ZH, JA and KO versions.
Translation is rewriting, not transliteration — aim for 信达雅: faithful to every fact, natural in
the target language, polished enough to read like native editorial copy. Never carry English word
order or idioms across.

**Learn from good writing you find.** When research turns up a genuinely well-written review
(Wirecutter, BarBend, Examine, Consumer Reports, a strong brand journal), study how it opens, where
the verdict sits, how it frames caveats and how it places links. Borrow the moves, never the
sentences, and never repeat a claim the label or a study does not support.

**More affiliate links, placed in context.** Beyond the product card and the closing button, add 2-4
contextual links in the body: the alternative named in "Where it falls short", the rival in "How it
compares", the refill or accessory in "How to use". Every Amazon URL ends with `tag=ibetterlife-20`,
every iHerb URL with `rcode=RZK388`, and each points at an exact `/dp/<ASIN>` or `/pr/<slug>/<id>`
page — never a search page. Keep it readable: at most one affiliate link per paragraph.

**Resize every downloaded product image to about 400x400.** Save card and page photos at roughly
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

## 1. Confirm the product and the angle

The user usually supplies a URL. Before writing, decide the one question the post answers, e.g.
"Does 1,000 mg of Emergen-C actually cover a day?" Two products with the same category still get
different angles; never reuse the previous post's outline verbatim.

If the user gives several products to compare, use `cps-article` instead. If they want a sale
post, use `cps-deal`.

## 2. Verify everything on the label (no invented claims)

- **iHerb** blocks plain requests (403). Fetch `https://r.jina.ai/<iherb-url>` and read the page.
- Copy from the listing, not from memory: serving size, active ingredient and form (e.g.
  ascorbic acid vs. sodium ascorbate), mg per serving, packet/capsule count, sugar and sodium per
  serving, certifications the brand actually prints.
- Ratings, review counts and prices: only if the page shows them, and date-stamp them
  ("as of Nov 14, 2026"). If a number is not visible, leave it out.
- Product image: use the `l/` size on `cloudinary.images-iherb.com`, never the `u/` thumbnail;
  confirm it returns 200 with an `image/*` content type and is over 100 KB. If it fails, draw a
  design card instead.
- Every iHerb URL carries `rcode=RZK388`; every Amazon URL carries `tag=ibetterlife-20`.
  Quote URLs in YAML when they contain `&`.
- **Link the exact product page, never a search page.** iHerb must be `/pr/<slug>/<id>`; Amazon must
  be `/dp/<ASIN>`. Do not ship `iherb.com/search?kw=` or `amazon.com/s?k=` links.
- **Amazon: prefer `Sold by Amazon.com`**, then the brand's official Amazon storefront (an agency
  like Pattern. operating the brand store still counts). Open the dp page and read the seller line.
  If only unrelated third-party sellers carry the exact size, drop the Amazon button and keep one
  iHerb button — never keep a search link just to have two buttons.
- The product image, the card title and both buy links must describe the same product and count.
- Health language stays descriptive: "provides", "is marketed for", "some people use it for".
  Never "cures", "treats" or "replaces a doctor".

## 3. Files a product review needs

| File | Purpose |
| --- | --- |
| `content/blog/<slug>/index.md` | The article |
| `content/blog/<slug>/featured.jpg` | 1600x900 cover |
| `content/blog/<slug>/image-<topic>.jpg` | 1-2 inline graphics (spec cards) |
| `data/products/<key>.yaml` | One product entry for the single card |

`<key>` is short and stable, e.g. `emergen-c-super-orange`. Do not reuse the key of an existing
buying guide — that file holds 8-10 products.

**Check the brand folder before sourcing any image.** Earlier brand pages already downloaded product
photos, and reusing them keeps the site consistent:

```powershell
Get-ChildItem "e:\ibetterlife\static\images\brands\<brand-slug>" -File | Select-Object -ExpandProperty Name
```

If a filename is the same product — same line and formula — reuse it even when the pack size or
flavor differs (a 30-count or strawberry-flavored photo of the same product is fine). Point
`image:` at that local path (`/images/brands/<brand-slug>/<file>.jpg`) and move on; note the size
on the card so the photo and the listing do not contradict each other. Only when no photo of that
product exists do you ask the user to upload, giving the exact folder and filename, and keep that
path in the data file.

```yaml
- name: Emergen-C, Vitamin C, Super Orange, 1,000 mg, 30 Packets, 0.32 oz (9.1 g) Each
  badge: 1,000 mg + B vitamins    # the product's single biggest selling point, not "review"
  retailer: iHerb
  image: https://cloudinary.images-iherb.com/.../l/xxx.jpg
  stars: 4                 # editor score only if you actually justify it in the text
  meta:
    - 1,000 mg vitamin C per packet
    - 30 packets per box
    - ~$0.60 per serving
  tip: "One line on who this suits."
  note: One line on the catch, e.g. "6 g of sugar per packet."
  url: 'https://www.iherb.com/pr/.../18057?rcode=RZK388'
  # Two buy buttons with store icons. Use a direct /dp/<ASIN> Amazon link once it is
  # confirmed; if no Amazon listing can be verified, keep the iHerb button only.
  links:
    - store: Amazon
      url: 'https://www.amazon.com/dp/<ASIN>?tag=ibetterlife-20'
    - store: iHerb
      url: 'https://www.iherb.com/pr/.../18057?rcode=RZK388'
```

## 4. Front matter and title

```yaml
---
title: 'Emergen-C Vitamin C Review: Worth 1,000 mg a Day? (2026)'
summary: 150-160 characters. Name the product, the deliverable and the verdict.
date: 2026-11-14
authors:
  - me
tags:
  - Vitamin C
  - Emergen-C
  - Immune Support
  - Powder Packets
sidebar_products: omega-3
---
```

Title rules:

- Head keyword first: `<Product> Review`, e.g. `Emergen-C Vitamin C Review`. That phrase is what
  people search; keep the brand name exactly as the label prints it.
- Then a real hook — the question a buyer actually has (`Worth 1,000 mg a Day?`,
  `Does It Beat a Capsule?`), then the year in brackets.
- 60-65 characters total so Google does not truncate it.
- Never use a future date.

Tags: 4-5, product category first (Vitamin C), then brand (Emergen-C), then adjacent categories
or form (Immune Support, Powder Packets). Never tag iHerb, Amazon, the domain, "Reviews",
"Supplements" or "Buying Guides".

## 5. Body skeleton (900-1,500 words, in this order)

1. **Intro** — 2-3 short paragraphs. The first sentence carries the verdict, the way BarBend opens
   a single-product review with the judgement before the specs; then say who it is for and the one
   thing that makes it different from a plain vitamin C tablet.
2. **The card** — `{{< product-grid data="<key>" item="1" >}}` right after the intro, so the
   price, image and shop button are above the fold.
3. `## Why people take <nutrient>` — 1-2 short paragraphs before the verdict: what the nutrient
   does in plain language, who is most likely to be short on it, and what the label dose should be
   compared against. Skip only for non-nutrient products.
4. `## Quick verdict` — three bullets: **Best for**, **Skip if**, **What stands out**.
5. `## What you actually get` — servings, dose, form, sugar/sodium, packet count. Bullets or a
   small table; no marketing filler. End with one sentence that turns the serving cost into a month
   of use (30 packets at \$1.20 is \$36), because that is how a reader decides whether to commit.
6. `## What I like` — 4-6 points, each one concrete and traceable to the label
   (dose per packet, dissolves fast, travel-friendly, no pill to swallow, price per serving).
7. `## Where it falls short` — 2-4 honest points (sugar per packet, taste, cost per dose versus
   a tub, foil waste). At least one must be the thing that could make a buyer walk away, followed by
   the case where it still makes sense ("if you already take a D3 capsule, the extra 500 IU is
   harmless"). A review without caveats reads like an ad.
8. `## How it compares` — a 2-3 competitor table; template and rules below.
9. `## How to use it` — the label dose, when people take it, and what to check on the box.
10. `## Who should skip it` — 2-3 lines; this is where the medical caution lives.
11. `## FAQ` — 2-3 questions pulled from the page or the label.
12. `## Bottom line` — 2-3 sentences repeating the verdict, then one affiliate link.

There is no buyer-quote section. Ratings and what buyers complain about belong inside the verdict,
the caveats and the comparison table, not in a standalone testimonials block.

### Moves borrowed from working affiliate desks

Read from BarBend single-product reviews and Wirecutter's "flaws but not dealbreakers" format.

- **Verdict in the first sentence.** A reader who stops after one line should still know whether to
  keep reading. Save the label history for later.
- **Price in months.** One sentence in `What you actually get` converts the serving cost into 30
  days, and another says what a year costs if the bottle is a staple.
- **Name the dealbreaker.** `Where it falls short` should include the single objection that stops
  some buyers, then answer it: who should still buy, and why.
- **Send the rest to a rival.** `How it compares` earns its space only if it says "buy the competitor
  if X", not "ours is best".
- **Do not fake hands-on testing.** The article speaks from the label and the published research,
  not from a bottle someone opened. Never write "I used this for a month" or describe a taste,
  texture or effect nobody on the site experienced. If a real buyer quote is used, it must be
  copied from a page that was actually read and attributed to that source; otherwise describe the
  formula instead.

### Never narrate your own access limits

Do not write sentences about how the research was done or what could not be opened. These lines
tell the reader they are reading machine output, and they add nothing a shopper can use:

- "individual review text sits behind a store account, so this review does not quote any"
- "公开可见的只有这个评分" / "本文因此不引用任何评论原文"
- "we could not open the Amazon listing" / "the price was not retrievable"
- "as an AI" or any reference to being unable to browse

If a number is not available, leave it out and write the sentence around it ("prices on the
listing move weekly, so compare cost per serving before checkout"). The reader sees a normal
article either way; a review that announces its own blind spots reads as generated copy.

### Comparison table template

```markdown
## How it compares

Two sentences: what this product wins at, and the exact case where a rival is the smarter buy
(prices checked Nov 14, 2026).

| Spec | Emergen-C Super Orange | <Competitor A> | <Competitor B> |
| --- | --- | --- | --- |
| Price per serving | ~$0.60 | ~$0.18 | ~$0.31 |
| Vitamin C per serving | 1,000 mg | 1,000 mg | 500 mg |
| Form | Powder packet | Tablet | Capsule |
| Sugar per serving | 6 g | 0 g | 0 g |
| Best for | Travel and taste | Everyday budget | People who skip pills |
| Where to buy | [Amazon](https://www.amazon.com/dp/<ASIN>?tag=ibetterlife-20) | [Amazon](https://www.amazon.com/dp/<ASIN>?tag=ibetterlife-20) | [iHerb](https://www.iherb.com/pr/<slug>/<id>?rcode=RZK388) |

Want the full rankings? See our [vitamin C buying guide](/blog/best-vitamin-c-supplements/).
```

Rules for this section:

- **Every column ends with a buy link.** The last row is always `Where to buy`, and each cell is a
  plain store-name link — `[Amazon](...)` or `[iHerb](...)` — not a bare URL and not a bare store
  name. Use the direct product page with its affiliate parameter; if a rival has no verified
  listing on one store, link the store it does have and leave the other out rather than pointing at
  a search page.
- **2-3 competitors, no more.** A four-column table stops fitting on mobile and turns into a
  roundup, which is `cps-article`'s job.
- **Compare facts, not adjectives.** Rows are label numbers (dose, form, sugar, servings per
  container, price per serving). Keep 4-5 rows; drop rows where the products are identical.
- **Verify the competitors the same way as the main product.** Label and price from the retailer
  page (iHerb via `https://r.jina.ai/<url>`); if a number cannot be confirmed, drop that
  competitor instead of guessing.
- **The reviewed product must not win every row.** Say plainly where a rival is cheaper, cleaner
  or easier, otherwise the table reads like an ad.
- **One row per competitor, no paragraphs.** Details belong in the linked buying guide.
- Competitor links carry the affiliate parameters (`rcode=RZK388` / `tag=ibetterlife-20`). Link
  to the matching buying guide when one exists; otherwise link straight to the product page.
- No verified competitors? Omit the whole section rather than inventing one.

Article rules:

- One product only. Alternatives appear only inside the comparison table, never as their own
  reviewed sections.
- Images inside the text: one or two spec cards, not a photo dump.
- No inline FTC disclosure line by default — the site keeps `/affiliate-disclosure/` in the nav.
  (Deal posts dropped the inline line at the user's request.) Ask before adding one back.
- Never invent awards, certifications, review counts or "Amazon's Choice" style badges.
- Markdown tables in `/blog/` posts are styled automatically (rounded border, mint header,
  zebra rows) by `layouts/_partials/hooks/head-start/article-tables.html`. Do not add inline
  table CSS or HTML tables.
- Escape every dollar sign with a backslash (`\$15.43`). Two unescaped `$` in one paragraph make
  Hugo read the text between them as inline math, which silently turns `**bold**`, `_italic_`
  and links inside that span into plain text. Safest habit: always write `\$` for prices.
- In Chinese/Japanese text, never leave a punctuation mark on the inside edge of `**` when CJK
  characters follow immediately. Write `**适合的人**：经常旅行的人` and `**向いている人**：旅行が多い人`,
  not `**适合的人：**经常旅行的人` or `**向いている人：**旅行が多い人`. Otherwise Hugo prints `**` literally.
- In translation files (`index.zh.md`, `index.ja.md`), reference bundle images with the absolute
  default-language path (`/blog/<slug>/<image>.jpg`); relative names 404 on `/zh/` and `/ja/`.

## 6. Draw the graphics

Cover (1600x900), reusing the article skill's generator:

```powershell
powershell -ExecutionPolicy Bypass -File .trae/skills/cps-article/assets/cover-template.ps1 `
  -Title "Emergen-C Vitamin C Review" -Subtitle "1,000 mg per packet, tested on the road" `
  -OutFile "content/blog/<slug>/featured.jpg"
```

- Inline graphic: one spec card listing the label facts (dose, packets, sugar, price per serving).
- Keep helper scripts ASCII-only; PowerShell 5.1 mis-decodes non-ASCII script text.
- Never ship a guessed image URL. Check every URL returns 200 / `image/*` before committing.

## 7. Build, then ask before pushing

**Do not run page verification.** The user checks the rendered pages manually, so never start a
local preview server, never open the page in a browser, and never take screenshots to confirm
layout, tables, images or CTA styling. File-level checks and the build below are enough.

### 发布前图片检查清单

每次推送前逐项检查，任何一项失败都先修复再发布：

- **封面文字无乱码**：逐张查看本次新增或重做的封面，标题不得出现 `param(`、`$m`、
  `ToUpper()` 等脚本片段或其他乱码。批量生成时使用明确的中英文标题；不要在 PowerShell 5
  的 `-replace` 中传入 `{ param($m) ... }` 脚本块来生成标题。可把多张封面拼成一张检查图，
  一次性核对。
- **商品图路径与品牌目录一致**：数据卡中的 `image:` 必须指向真实存在的
  `/images/brands/<brand-slug>/<file>.jpg`，品牌目录、文件名和扩展名都要完全一致。不要把
  One A Day、MaryRuth's 等其他品牌的图片留在 Vitafusion 目录；移动文件后同时检查旧路径是否
  仍被其他数据卡引用。
- **商品图尺寸与真实格式合规**：本次新增或替换的商品图必须能正常解码，统一为 400×400、
  白底、JPEG quality 85。使用 Pillow / System.Drawing 检查真实格式和尺寸，不能只看 `.jpg`
  后缀；缩放时居中补白，不裁掉瓶身或标签。
- **全站本地图片引用零缺失**：扫描 `data/products/*.yaml` 中所有以 `/images/` 开头的引用，
  映射到 `static/` 后逐个 `Test-Path`，缺失数必须为 0。新增、移动、重命名图片后都要重跑。
- **发布目录包含修复后的资源**：Hugo 构建成功后，除检查文章 HTML 中的图片路径外，还要确认
  `public/` 下对应图片实际存在；不能只验证源文件存在。

1. `hugo --noBuildLock --gc --minify` — zero errors. This is a compile check, not a visual review.
2. Check `public/blog/<slug>/index.html` contains the card and the affiliate parameter
   (`rcode=RZK388` or `tag=ibetterlife-20`).
3. Show the user the title, the verdict and the price you used. **Ask for approval.**
   Never `git commit` or `git push` without an explicit go-ahead.
4. After approval: commit, push to `main`, wait for the Actions run, then confirm the live URL
   returns 200.

### Keeping a review fresh

A single-product page goes stale faster than a list, because the entire page hangs on one price
and one size. Re-check the listing every 90 days. If the bottle size changed, rewrite the numbers
and the cost per serving; never leave old text pointing at a new listing.

## Tables on mobile

Tables are styled by `layouts/_partials/hooks/head-start/article-tables.html`: below 640px each
table becomes a horizontal scroller with the first column sticky at 34vw (min 6.5rem).

- First column must be short — 1-3 words, under ~20 characters. In the comparison table put
  "This product" / "Competitor" / "Label dose", never a full product title. A long first cell
  occupies the whole screen and, since it is sticky, hides the remaining columns while swiping.
- Max 4 columns, longest text in the last column, plain pipe tables only.
- Check at 390px before publishing: first column under ~35% of viewport width and a right swipe
  reveals column 2 with column 1 staying pinned.

## Editorial voice: write as a nutrition expert

The byline is a nutrition writer who reads labels for a living. That means:

- **Explain the mechanism, not the adjective.** "10,000 FU is enzyme activity, not milligrams, and
  the trials used 2,000 FU" is the voice. "A potent daily enzyme complex" is not.
- **Quantify the trade-off.** Every claim about value, dose or burden should carry a number the
  reader can check: cost per serving, capsules per day, days per bottle, multiples of the trial dose.
- **Take a position and defend it.** Say which bottle you would buy for which person, and name the
  case where the reviewed product loses. A hedged summary that never chooses is not expertise.
- **Use clinical language for safety, plain language for everything else.** "Nattokinase dissolves
  fibrin, which is the point and also the risk on an anticoagulant" — accurate, no scare words.
- **Sound like one person, not a committee.** No "our team", no "we've got you covered".

## Editorial voice: no AI voice

A single-product review only works if it sounds like one person who bought the bottle, used it,
and noticed the small annoyances. Remove anything that reads like generated copy.

Banned English phrases:

- "game-changer", "must-have", "little powerhouse", "hidden gem", "holy grail", "supercharge",
  "unlock", "elevate", "delve into", "the perfect blend of", "a testament to"
- "In today's fast-paced world", "When it comes to", "Whether you're ...", "Look no further",
  "We've got you covered", "Let's dive in", "Say goodbye to <problem>"
- "It's important to note", "It is worth mentioning", "Bottom line:" used as a section opener,
  "In conclusion", "All things considered"
- "Our team of experts", "we tested this for months" — never claim hands-on testing the site did
  not do. Say "the label shows", "buyers report", "the price works out to"
- Anything describing what a bot could or could not open: "behind a store account", "behind a
  login", "we could not access the listing", "the rating is the only public signal"
- Exclamation marks, emoji, three adjectives stacked in a row, and bolded one-line takeaways after
  every paragraph

Write instead: "One packet carries 1,000 mg of vitamin C and 6 g of sugar, so it is closer to a
soft drink than a capsule." Concrete dose, real trade-off, no adjectives doing the arguing.

Keep at least one sentence per section that only fits this exact product. If a sentence could sit
in any supplement review, cut it.

Chinese: 禁用「堪称神器」「闭眼入」「宝藏好物」「YYDS」「在这个快节奏的时代」「值得一提的是」
「无论你是……还是……」「总而言之」「一站式」「全面解析」「赋能」「解锁」「本文因此不引用」
「本文不引用任何评论原文」「公开可见的只有」，以及感叹号堆叠。

Japanese: 禁用「神アイテム」「買って損なし」「〜ではないでしょうか」「〜と言えるでしょう」
「さあ、見ていきましょう」「ぜひチェックしてみてください」「〜を徹底解説」。

Korean: 禁用「갓템」「무조건 사세요」「~해 보시는 건 어떨까요?」「지금부터 알아보겠습니다」「~라고 할 수 있습니다」「놓치지 마세요」「꼭 확인해 보세요」。

Before publishing, grep the draft for the banned list and confirm the intro names a real number
(dose, price per serving, count) in the first two sentences.

### Do not prove your own honesty

Never explain how carefully the listing, seller or size was checked. Lines like "rather than
copying a search result", "no button points to a look-alike bottle", or "we verified the seller,
formula and size" read as AI self-defence, not as a review. State what the label says and what the
price works out to. Mention sourcing only when it changes the decision ("the iHerb listing is a
different 130-tablet product, so this one is Amazon-only"), and put it in that product's own
section rather than a preamble.

## Compliance

- Prices and review counts are dated and sourced from the retailer page; promos rotate.
- Say "as of <date>" whenever a number can change.
- Supplements are not medicine: keep the safety line and tell readers to check with a clinician,
  especially with pregnancy, medication or a diagnosed condition.
- One product per post — no hidden roundups, no fake scarcity.
