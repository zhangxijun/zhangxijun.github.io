# 生成品牌商品图片清单脚本
# 读取 9 个品牌 YAML → 提取商品名 → 生成 filename → 输出 Markdown 清单

$brandConfigs = @(
    @{ yaml = "california-gold-nutrition.yaml";      slug = "california-gold-nutrition";      title = "California Gold Nutrition" },
    @{ yaml = "21st-century.yaml";                    slug = "21st-century-health-care";        title = "21st Century Health Care" },
    @{ yaml = "doctor-s-best.yaml";                   slug = "doctors-best";                    title = "Doctor's Best" },
    @{ yaml = "garden-of-life.yaml";                  slug = "garden-of-life";                  title = "Garden of Life" },
    @{ yaml = "jarrow-formulas.yaml";                 slug = "jarrow-formulas";                 title = "Jarrow Formulas" },
    @{ yaml = "nature-made.yaml";                     slug = "nature-made";                     title = "Nature Made" },
    @{ yaml = "nordic-naturals.yaml";                 slug = "nordic-naturals";                 title = "Nordic Naturals" },
    @{ yaml = "now-foods.yaml";                       slug = "now-foods";                       title = "NOW Foods" },
    @{ yaml = "sports-research.yaml";                 slug = "sports-research";                 title = "Sports Research" }
)

$dataDir = "e:\ibetterlife\data\products"
$staticDir = "e:\ibetterlife\static\images\brands"

function Convert-ToSlug {
    param([string]$Text)
    # 转小写 → 去掉特殊字符 → 空格转 - → 合并多 - → 去掉首尾 -
    $slug = $Text.ToLower()
    $slug = $slug -replace '[^a-z0-9\s-]', ''      # 去掉非字母数字空格连字符
    $slug = $slug -replace '\s+', '-'              # 空格 → -
    $slug = $slug -replace '-+', '-'               # 多个连字符合并
    $slug = $slug.Trim('-')
    return $slug
}

$total = 0
$allLines = @()

foreach ($brand in $brandConfigs) {
    $yamlPath = Join-Path $dataDir $brand.yaml
    $raw = Get-Content $yamlPath -Raw
    $raw = $raw -replace "`r`n", "`n"

    # 解析商品：- name: 开头
    $products = @()
    foreach ($line in ($raw -split "`n")) {
        if ($line -match '^- name:\s*(.+)$') {
            $products += $Matches[1].Trim()
        }
    }

    # 创建目录
    $dir = Join-Path $staticDir $brand.slug
    New-Item -ItemType Directory -Path $dir -Force | Out-Null

    Write-Host "`n========================================================"
    Write-Host "  $($brand.title) ($($brand.slug)) — $($products.Count) 个商品"
    Write-Host "  目录: $dir"
    Write-Host "========================================================"

    for ($i = 0; $i -lt $products.Count; $i++) {
        $pname = $products[$i]
        $filename = "$(Convert-ToSlug $pname).jpg"
        $total++
        Write-Host ("  {0,2}. {1}" -f ($i + 1), $pname)
        Write-Host ("       → {0}" -f $filename)
    }
}

Write-Host "`n========================================================"
Write-Host "  总计 $total 张图片"
Write-Host "  所有图片放到: $staticDir\<brand-slug>\"
Write-Host "  推荐尺寸: 800×800 px (正方形, JPG)"
Write-Host "========================================================"
