<#
.SYNOPSIS
  Collect daily deal candidates from public RSS feeds for the iBetterLife /deals/ section.

.DESCRIPTION
  Pulls the front-page feeds of the big deal sites (Slickdeals, DealNews), filters the items
  with a keyword whitelist, removes anything already reported in the last few days, and writes
  a CSV shortlist that a human then reviews in about five minutes.

  Why RSS and not Amazon: Amazon's Conditions of Use forbid scraping, and the Associate
  Program requires prices to be accurate and never cached for more than 24 hours. Reading a
  public RSS feed once a day and then verifying each pick by hand keeps us on the safe side.

  Supplements come first (that is what the site is about), with a second bucket of obvious
  everyday bestsellers (electronics, kitchen, home) so the deal list is not one long pill ad.

.PARAMETER Max
  Maximum number of rows to keep after filtering. Default 40.

.PARAMETER OutDir
  Folder for the daily CSV. Defaults to doc/deal-candidates under the repo root.

.PARAMETER SeenFile
  JSON file that remembers which deals were already reported. Defaults to
  doc/deal-candidates/seen.json next to the CSVs.

.PARAMETER SeenDays
  Skip anything first seen within this many days. Default 14.

.PARAMETER IncludeOther
  Also keep items that match no keyword at all (a raw feed dump). Off by default.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .trae/skills/cps-deal/assets/find-deals.ps1

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .trae/skills/cps-deal/assets/find-deals.ps1 -Max 60 -IncludeOther
#>
[CmdletBinding()]
param(
    [int]$Max = 40,
    [string]$OutDir = '',
    [string]$SeenFile = '',
    [int]$SeenDays = 14,
    [switch]$IncludeOther,
    # Ignore the history file for this run (useful when you just want to see the raw shortlist).
    [switch]$IgnoreHistory
)

# Feeds use TLS 1.2+; Windows PowerShell 5.1 still defaults to older protocols.
try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
} catch {
    # Older .NET builds may not expose Tls12; the request below will simply fail and be skipped.
}

# Repo root = three levels up from .trae/skills/cps-deal/assets
# Path chain: assets -> cps-deal -> skills -> .trae -> repo root
$repoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)))
if (-not $OutDir) { $OutDir = Join-Path $repoRoot 'doc\deal-candidates' }
if (-not $SeenFile) { $SeenFile = Join-Path $OutDir 'seen.json' }
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }

# ---------------------------------------------------------------- feeds ----
# Public RSS only, no store pages are scraped. Every URL below was verified to return real XML.
# Reddit's r/AmazonDeals feed now answers with a login wall, so it is out.
# The two coupon blogs are what actually surface single supplement products; the general deal
# sites below them mostly return retailer-wide sales.
$sources = @(
    @{ Name = 'MoneySavingMom'; Url = 'https://www.moneysavingmom.com/feed/' },
    @{ Name = 'Hip2Save';       Url = 'https://www.hip2save.com/feed/' },
    @{ Name = 'DealNews Picks'; Url = 'https://www.dealnews.com/f1682/Creator-Pick/?rss=1' },
    @{ Name = 'Slickdeals';     Url = 'https://feeds.feedburner.com/SlickdealsnetFP' },
    @{ Name = 'DealNews';       Url = 'https://www.dealnews.com/?rss=1&sort=hotness' }
)

# -------------------------------------------------------------- keywords ----
# Bucket 1: what the site is actually about, these win every tie.
$supplementKeywords = @(
    'vitamin', 'multivitamin', 'omega', 'fish oil', 'krill', 'probiotic', 'collagen', 'magnesium',
    'zinc', 'creatine', 'protein powder', 'whey', 'melatonin', 'coq10', 'ubiquinol', 'turmeric',
    'curcumin', 'glucosamine', 'chondroitin', 'electrolyte', 'supplement', 'vitamin d', 'd3',
    'b12', 'iron', 'folate', 'folic', 'ashwagandha', 'elderberry', 'biotin', 'l-theanine', 'nac',
    'psyllium', 'fiber', 'saw palmetto', 'maca', 'spirulina', 'lutein', 'probiotics', 'nmn',
    'nad', 'berberine', 'inositol', 'calcium', 'potassium', 'multivitamins'
)

# Bucket 2: mainstream bestsellers that read well next to a supplement audience.
$otherKeywords = @(
    'airpods', 'earbuds', 'headphones', 'headset', 'ipad', 'iphone', 'macbook', 'kindle', 'echo',
    'fire tv', 'roku', 'monitor', 'keyboard', 'mouse', 'ssd', 'router', 'vacuum', 'air fryer',
    'instant pot', 'ninja', 'keurig', 'espresso', 'coffee maker', 'lego', 'nintendo',
    'playstation', 'xbox', 'fitbit', 'garmin', 'apple watch', 'dyson', 'soundbar', 'speaker',
    'tablet', 'laptop', 'printer', 'toothbrush', 'shaver', 'blender', 'cookware', 'mattress',
    'sheets', 'detergent', 'paper towels', 'water bottle', 'backpack', 'smart plug'
)

# Retailer names we can spot in the title or the description; used for the Retailer column.
$retailers = @('Amazon', 'iHerb', 'Walmart', 'Target', 'Best Buy', 'Costco', 'Walgreens',
    'CVS', 'Kroger', 'Home Depot', 'Lowe''s', 'Sam''s Club', 'Newegg', 'Chewy', 'Macy''s')

# --------------------------------------------------------------- helpers ----
function Get-NodeText {
    # Read the text of the first child element that matches one of the given local names.
    # Local names are used because RSS and Atom wrap the same data in different namespaces.
    param($Node, [string[]]$Names)
    foreach ($name in $Names) {
        $child = $Node.SelectSingleNode("*[local-name()='$name']")
        if ($child -and $child.InnerText -and $child.InnerText.Trim()) { return $child.InnerText.Trim() }
    }
    return ''
}

function Get-FeedItems {
    # Download one feed and flatten it into simple objects (title / link / description / date).
    param([string]$Url, [string]$SourceName)
    $items = @()
    try {
        $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 30 -Headers @{
            'User-Agent' = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) iBetterLife-deal-check/1.0'
            'Accept'     = 'application/rss+xml, application/xml, text/xml, */*'
        }
        # Feeds occasionally answer with an HTML block page instead of XML; say so in one line
        # rather than dumping the whole page into the console.
        if ($resp.Content -notmatch '^\s*<\?xml') {
            Write-Warning ("{0}: not an RSS feed (probably a block page), skipped" -f $SourceName)
            return $items
        }
        [xml]$xml = $resp.Content
    } catch {
        Write-Warning ("{0}: feed not reachable - {1}" -f $SourceName, $_.Exception.Message)
        return $items
    }

    # RSS 2.0 uses <item>, Atom uses <entry>. Try both.
    $nodes = $xml.SelectNodes("//*[local-name()='item']")
    if (-not $nodes -or $nodes.Count -eq 0) {
        $nodes = $xml.SelectNodes("//*[local-name()='entry']")
    }
    if (-not $nodes) { return $items }

    foreach ($node in $nodes) {
        $title = Get-NodeText $node @('title')
        $desc = Get-NodeText $node @('description', 'summary', 'content')
        $link = Get-NodeText $node @('link', 'id')
        if (-not $link) {
            $linkNode = $node.SelectSingleNode("*[local-name()='link']")
            if ($linkNode -and $linkNode.GetAttribute('href')) { $link = $linkNode.GetAttribute('href') }
        }
        if (-not $title -or -not $link) { continue }
        $items += [pscustomobject]@{
            Source = $SourceName
            Title  = $title
            Link   = $link
            Desc   = $desc
            Date   = Get-NodeText $node @('pubDate', 'published', 'updated')
        }
    }
    return $items
}

function Get-FirstPrice {
    # Pull the first dollar amount out of a title or description: "$24.99", "$1,299", "was $89".
    param([string]$Text)
    if (-not $Text) { return '' }
    $m = [regex]::Match($Text, '\$\s?\d[\d,]*(?:\.\d{2})?')
    # Trailing comma comes from copy like "$28, plus shipping"; drop it so the CSV stays clean.
    if ($m.Success) { return (($m.Value -replace '\s', '').TrimEnd(',', '.')) }
    return ''
}

function Get-Asin {
    # Amazon product ids are 10 characters and show up as /dp/B0XXXXXXX or /gp/product/B0...
    param([string]$Text)
    if (-not $Text) { return '' }
    $m = [regex]::Match($Text, '/(?:dp|gp/product)/([A-Z0-9]{10})')
    if ($m.Success) { return $m.Groups[1].Value }
    return ''
}

function Get-Retailer {
    # First known retailer name found in the text; "Amazon" is the most common by far.
    param([string]$Text)
    foreach ($name in $retailers) {
        if ($Text -match [regex]::Escape($name)) { return $name }
    }
    return ''
}

function Get-Bucket {
    # 1 = supplement (highest priority), 2 = mainstream bestseller, 0 = no match.
    # The hit is also reported as Title or Desc, because a supplement word buried in a long
    # description is often a false positive (an "Amazon Winter Sale" that happens to mention
    # vitamins), while a hit in the title is almost always a real product.
    param([string]$Title, [string]$Desc)
    $titleLower = ''
    $descLower = ''
    if ($Title) { $titleLower = $Title.ToLower() }
    if ($Desc) { $descLower = $Desc.ToLower() }

    foreach ($k in $supplementKeywords) {
        if ($titleLower.Contains($k)) { return [pscustomobject]@{ Bucket = 1; Hit = 'Title' } }
    }
    foreach ($k in $supplementKeywords) {
        if ($descLower.Contains($k)) { return [pscustomobject]@{ Bucket = 1; Hit = 'Desc' } }
    }
    foreach ($k in $otherKeywords) {
        if ($titleLower.Contains($k) -or $descLower.Contains($k)) { return [pscustomobject]@{ Bucket = 2; Hit = 'Other' } }
    }
    return [pscustomobject]@{ Bucket = 0; Hit = '' }
}

function Get-SeenKey {
    # Identity of a deal: the ASIN when we have one, otherwise a squashed title.
    param([string]$Asin, [string]$Title)
    if ($Asin) { return $Asin }
    $squashed = ($Title.ToLower() -replace '[^a-z0-9]', '')
    if ($squashed.Length -gt 70) { $squashed = $squashed.Substring(0, 70) }
    return $squashed
}

# ------------------------------------------------------------ fetch loop ----
$today = (Get-Date).ToString('yyyy-MM-dd')
$raw = @()
foreach ($s in $sources) {
    Write-Host ("Reading {0} ..." -f $s.Name)
    $raw += Get-FeedItems -Url $s.Url -SourceName $s.Name
}
Write-Host ("Feed items: {0}" -f $raw.Count)

# --------------------------------------------------------------- history ----
$seen = @{}
if (Test-Path $SeenFile) {
    try {
        $json = Get-Content $SeenFile -Raw | ConvertFrom-Json
        foreach ($prop in $json.PSObject.Properties) { $seen[$prop.Name] = [string]$prop.Value }
    } catch {
        Write-Warning "seen.json is damaged, starting a fresh one."
    }
}
$cutoff = (Get-Date).AddDays(-$SeenDays)

# --------------------------------------------------------------- filter ----
$picked = @()
$skippedSeen = 0
foreach ($item in $raw) {
    $text = ('{0} {1}' -f $item.Title, $item.Desc)
    $cls = Get-Bucket -Title $item.Title -Desc $item.Desc
    $bucket = $cls.Bucket
    if ($bucket -eq 0 -and -not $IncludeOther) { continue }

    $asin = Get-Asin $text
    $key = Get-SeenKey -Asin $asin -Title $item.Title
    if (-not $key) { continue }

    # Already reported recently? Then it is not news any more.
    if (-not $IgnoreHistory -and $seen.ContainsKey($key)) {
        $first = $null
        try { $first = [datetime]::Parse($seen[$key]) } catch { $first = $null }
        if ($first -and $first -gt $cutoff) { $skippedSeen++; continue }
    }

    $price = Get-FirstPrice $text
    $retailer = Get-Retailer $text
    $searchTerm = ($item.Title -replace '[^\w\s\-]', ' ' -replace '\s+', ' ').Trim()

    $picked += [pscustomobject]@{
        Priority  = if ($bucket -eq 1) { 'Supplement' } else { 'Everyday' }
        Hit       = $cls.Hit
        Source    = $item.Source
        Title     = $item.Title
        Price     = $price
        Retailer  = $retailer
        ASIN      = $asin
        Link      = $item.Link
        # Price history is the only honest way to tell a real deal from a fake one.
        CamelLink = 'https://camelcamelcamel.com/search?sq=' + [uri]::EscapeDataString($searchTerm)
        KeepaLink = if ($asin) { 'https://keepa.com/#!product/1-' + $asin } else { '' }
        Key       = $key
        FirstSeen = $today
    }
}

# Supplements first, then everyday items; newest feed order is kept inside each bucket.
$picked = $picked | Sort-Object -Property @{ Expression = { if ($_.Priority -eq 'Supplement') { 0 } else { 1 } } }
if ($picked.Count -gt $Max) { $picked = $picked[0..($Max - 1)] }

# ----------------------------------------------------------------- write ----
$csvPath = Join-Path $OutDir ('deals-{0}.csv' -f $today)
$rows = $picked | Select-Object Priority, Hit, Source, Title, Price, Retailer, ASIN, Link, CamelLink, KeepaLink, FirstSeen
$csvLines = @($rows | ConvertTo-Csv -NoTypeInformation)
# UTF-8 without BOM: Excel still opens it, and Hugo never chokes on it.
[System.IO.File]::WriteAllLines($csvPath, $csvLines, (New-Object System.Text.UTF8Encoding($false)))

# Remember what we just reported so tomorrow's run does not repeat it.
foreach ($p in $picked) { if (-not $seen.ContainsKey($p.Key)) { $seen[$p.Key] = $today } }
$seenOut = @{}
foreach ($k in $seen.Keys) {
    $d = $null
    try { $d = [datetime]::Parse($seen[$k]) } catch { $d = $null }
    # Keep the history file small: drop entries older than 120 days.
    if (-not $d -or $d -gt (Get-Date).AddDays(-120)) { $seenOut[$k] = $seen[$k] }
}
$seenJson = $seenOut | ConvertTo-Json -Depth 3
[System.IO.File]::WriteAllText($SeenFile, $seenJson, (New-Object System.Text.UTF8Encoding($false)))

# --------------------------------------------------------------- report ----
Write-Host ''
Write-Host ("Supplements : {0}" -f (@($picked | Where-Object { $_.Priority -eq 'Supplement' }).Count))
Write-Host ("Everyday    : {0}" -f (@($picked | Where-Object { $_.Priority -eq 'Everyday' }).Count))
Write-Host ("Skipped     : {0} (already reported in the last {1} days)" -f $skippedSeen, $SeenDays)
Write-Host ("CSV         : {0}" -f $csvPath)
Write-Host ''
Write-Host 'Shortlist (check each price at the store before writing):'
$picked | Select-Object -First 20 Priority, Hit, Retailer, Price, Title | Format-Table -AutoSize -Wrap

# iHerb has no feed, and its storefront picks a region from the visitor's IP: from this machine it
# answers with the Singapore store priced in SGD. Never copy those numbers into a US-facing page,
# so iHerb stays a manual check.
Write-Host ''
Write-Host 'Manual checks (no feed available):'
Write-Host '  iHerb deals   https://www.iherb.com/deals   (check the currency flag, prices may be SGD)'
Write-Host '  iHerb sales   https://www.iherb.com/info/sales'
Write-Host '  Amazon deals  https://www.amazon.com/deals'
Write-Host ''
Write-Host 'Reminder: Amazon prices must be verified the same day. The Associates agreement forbids'
Write-Host 'caching them for more than 24 hours, and every page needs the read date next to it.'
