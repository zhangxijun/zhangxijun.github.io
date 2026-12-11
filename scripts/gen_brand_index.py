"""
生成品牌-产品-单品文章对照表
输出到项目根目录 .brand-product-index.md（不发布到 GitHub）

用法: python scripts/gen_brand_index.py
更新品牌数据卡或写完单品文章后重新运行即可。
"""
import os, re, yaml

ROOT = 'e:/ibetterlife'
BLOG_DIR = os.path.join(ROOT, 'content', 'blog')
DATA_DIR = os.path.join(ROOT, 'data', 'products')
BRAND_DIR = os.path.join(ROOT, 'content', 'brands')
OUT = os.path.join(ROOT, '.brand-product-index.md')

# ========== 1. 收集所有单品 blog 文章 ==========
blogs = {}  # slug -> title
for slug in sorted(os.listdir(BLOG_DIR)):
    p = os.path.join(BLOG_DIR, slug, 'index.md')
    if not os.path.isfile(p):
        continue
    with open(p, 'r', encoding='utf-8') as f:
        text = f.read()
    m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', text, re.MULTILINE)
    if m:
        blogs[slug] = m.group(1).strip()

print(f'[1] 收集到 {len(blogs)} 个博客文章')

# ========== 2. 收集品牌数据卡（英文，不带 -zh/-ja/-ko 后缀） ==========
brand_files = {}  # brand_slug -> yaml_path
for f in sorted(os.listdir(DATA_DIR)):
    if not f.endswith('.yaml'):
        continue
    base = f[:-5]
    if any(base.endswith(suf) for suf in ['-zh', '-ja', '-ko']):
        continue
    brand_slug = base
    brand_md = os.path.join(BRAND_DIR, brand_slug, 'index.md')
    if os.path.isfile(brand_md):
        brand_files[brand_slug] = os.path.join(DATA_DIR, f)

print(f'[2] 找到 {len(brand_files)} 个品牌数据卡')

# ========== 3. 判断 blog 属于哪个品牌 ==========
def blog_belongs_to_brand(bslug, brand_slug):
    """判断一篇 blog 是否属于某品牌"""
    if bslug.startswith('best-'):
        return False
    if bslug == 'zyflamend-joint-review':
        return False
    return brand_slug in bslug

# ========== 4. 精确匹配：每个产品对应唯一一篇 blog（一对一） ==========
def match_products_to_blogs(brand_slug, products, all_blogs):
    """
    对每个产品，在同品牌 blog 里找最匹配的。
    分数 = 产品特征词（排除品牌名）在 blog slug 里出现的数量。
    同一 blog 只能配一个产品（贪心，高分优先）。
    """
    # 筛选出本品牌的 blog
    candidate_blogs = {}
    for bslug, btitle in all_blogs.items():
        if blog_belongs_to_brand(bslug, brand_slug):
            candidate_blogs[bslug] = btitle
    
    if not candidate_blogs:
        return [None] * len(products)
    
    # 品牌名的 token（用于从产品特征词里排除）
    brand_tokens = set(t for t in re.split(r'[\s\-]+', brand_slug) if len(t) > 2)
    
    # 对每个产品计算候选 blog 的匹配分数
    scored = []  # [(product_idx, score, bslug, btitle)]
    for i, item in enumerate(products):
        name = item.get('name', '').lower()
        # 提取特征词：产品名里的 token，排除品牌名 token 和纯数字
        all_tokens = set(t for t in re.split(r'[\s\-(),.]+', name) if len(t) > 1 and not t.isdigit())
        feature_tokens = all_tokens - brand_tokens
        
        for bslug, btitle in candidate_blogs.items():
            score = sum(1 for t in feature_tokens if t in bslug)
            if score >= 2:  # 至少 2 个特征词匹配才算（避免误配）
                scored.append((i, score, bslug, btitle, sorted(feature_tokens)))
    
    # 按分数降序
    scored.sort(key=lambda x: x[1], reverse=True)
    
    # 贪心分配
    result = [None] * len(products)
    used_blogs = set()
    for entry in scored:
        i, score, bslug, btitle, _ = entry
        if result[i] is not None:
            continue
        if bslug in used_blogs:
            continue
        result[i] = (bslug, btitle)
        used_blogs.add(bslug)
    
    return result

# ========== 5. 读取每个品牌的数据卡 ==========
brand_data = {}  # brand_slug -> {title, products, matches}
for brand_slug in sorted(brand_files):
    yaml_path = brand_files[brand_slug]
    with open(yaml_path, 'r', encoding='utf-8') as f:
        try:
            products = yaml.safe_load(f) or []
        except Exception as e:
            print(f'  ⚠ YAML 解析失败 {brand_slug}: {e}')
            products = []
    
    brand_md = os.path.join(BRAND_DIR, brand_slug, 'index.md')
    title = brand_slug.replace('-', ' ').title()
    if os.path.isfile(brand_md):
        with open(brand_md, 'r', encoding='utf-8') as f:
            m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', f.read(), re.MULTILINE)
            if m:
                title = m.group(1).strip()
    
    matches = match_products_to_blogs(brand_slug, products, blogs)
    brand_data[brand_slug] = {
        'title': title,
        'products': products,
        'matches': matches
    }
    
    with_art = sum(1 for m in matches if m is not None)
    if with_art > 0:
        print(f'  {brand_slug}: {with_art}/{len(products)} 有文章')

# ========== 6. 生成 MD ==========
lines = []
lines.append('# 品牌-产品-单品文章对照表')
lines.append('')
lines.append('> 本地维护，**不发布到 GitHub**。')
lines.append('> 每次更新品牌数据卡或写完单品文章后，重新运行：')
lines.append('> ```python scripts/gen_brand_index.py```')
lines.append('')

# ---- 总览 ----
lines.append('## 品牌总览')
lines.append('')
lines.append('| 品牌 Slug | 品牌名称 | 数据卡产品数 | 已配单品文章 | 未配 |')
lines.append('|---|---|---:|---:|---:|')

for brand_slug in sorted(brand_data):
    bd = brand_data[brand_slug]
    total = len(bd['products'])
    with_art = sum(1 for m in bd['matches'] if m is not None)
    without_art = total - with_art
    lines.append(f'| `{brand_slug}` | {bd["title"]} | {total} | {with_art} | {without_art} |')

lines.append('')
lines.append('---')
lines.append('')

# ---- 明细 ----
lines.append('## 品牌产品明细')
lines.append('')

for brand_slug in sorted(brand_data):
    bd = brand_data[brand_slug]
    title = bd['title']
    products = bd['products']
    matches = bd['matches']
    
    lines.append(f'### {title} (`{brand_slug}`)')
    lines.append('')
    lines.append('| # | 产品名称 | 单品文章 |')
    lines.append('|---:|---|---|')
    
    for i, item in enumerate(products):
        name = item.get('name', '').strip()
        url = item.get('url', '')
        product_cell = f'[{name}]({url})' if url else name
        
        match = matches[i]
        if match:
            bslug, btitle = match
            article_cell = f'[{btitle}](/blog/{bslug}/)'
        else:
            article_cell = '否'
        
        lines.append(f'| {i+1} | {product_cell} | {article_cell} |')
    
    lines.append('')

# ---- 总结 ----
lines.append('---')
lines.append('')
total_products = sum(len(b['products']) for b in brand_data.values())
total_with = sum(sum(1 for m in b['matches'] if m is not None) for b in brand_data.values())
total_without = total_products - total_with

lines.append(f'**总计**: {len(brand_data)} 个品牌 · {total_products} 个产品卡 · {total_with} 个已配单品文章 · **{total_without} 个待写**')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f'\n✅ 已生成: {OUT}')
print(f'   品牌: {len(brand_data)} · 产品卡: {total_products}')
print(f'   已配文章: {total_with} · 待写: {total_without}')
