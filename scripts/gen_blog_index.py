"""
生成单品 blog 索引 MD 文件
输出到项目根目录 .blog-product-index.md（不发布到 GitHub）

每个单品 blog 一行：
  | 文章 | 品牌 | 产品 | 类别 | 链接 | 日期 |
"""
import os, re, yaml

ROOT = 'e:/ibetterlife'
BLOG_DIR = os.path.join(ROOT, 'content', 'blog')
DATA_DIR = os.path.join(ROOT, 'data', 'products')
OUT = os.path.join(ROOT, '.blog-product-index.md')

# 品类映射：sidebar_products slug → 中文大类
CATEGORY_MAP = {
    'multivitamins': '多种维生素',
    'omega-3': '鱼油 / Omega-3',
    'coq10': 'CoQ10',
    'bone-joint': '骨骼 / 关节',
    'sleep-stress': '睡眠 / 压力',
    'gut-health': '肠道健康',
    'probiotics': '益生菌',
    'collagen': '胶原蛋白',
    'vitamin-d': '维生素 D',
    'vitamin-b': 'B 族维生素',
    'prenatal': '孕期维生素',
    'vitamin-c': '维生素 C',
    'magnesium': '镁',
    'creatine': '肌酸',
    'turmeric': '姜黄',
    'elderberry': '接骨木莓',
}

# 品牌名字典（从 slug 推断品牌名）
BRAND_FROM_SLUG = {
    'one-a-day': 'One A Day',
    'bronson': 'Bronson',
    'centrum': 'Centrum',
    'drberg': 'Dr. Berg',
    'emergen-c': 'Emergen-C',
    'garden-of-life': 'Garden of Life',
    'magnesium-breakthrough': 'Magnesium Breakthrough',
    'maryruths': "MaryRuth's",
    'micro-ingredients': 'Micro Ingredients',
    'nature-made': 'Nature Made',
    'naturewise': 'NatureWise',
    'natures-bounty': "Nature's Bounty",
    'natures-way': "Nature's Way",
    'nutraharmony': 'NutraHarmony',
    'nutricost': 'Nutricost',
    'olly': 'OLLY',
    'physicians-choice': "Physician's Choice",
    'pure-encapsulations': 'Pure Encapsulations',
    'qunol': 'Qunol',
    'resilia': 'Resilia',
    'ritual': 'Ritual',
    'sports-research': 'Sports Research',
    'smartypants': 'SmartyPants',
    'thorne': 'Thorne',
    'triquetra': 'Triquetra Health',
    'vital-proteins': 'Vital Proteins',
    'weem': 'Weem',
    'wholesome-story': 'Wholesome Story',
}

# 榜单类（排除）
BEST_SLUGS = {
    'best-sleep-stress-supplements', 'best-gut-health-supplements',
    'best-bone-joint-supplements', 'best-multivitamins',
    'best-coq10-supplements', 'best-omega-3-supplements',
    'zyflamend-joint-review',
}

def parse_frontmatter(text):
    """解析 YAML frontmatter"""
    if not text.startswith('---'):
        return {}
    end = text.find('\n---', 3)
    if end < 0:
        return {}
    try:
        return yaml.safe_load(text[3:end]) or {}
    except:
        return {}

def extract_product_grid(text):
    """从正文提取 product-grid 数据卡 slug"""
    m = re.search(r'product-grid\s+data="([^"]+)"', text)
    if m:
        return m.group(1)
    return None

def get_product_info(data_slug):
    """从数据卡获取产品名和 URL"""
    # 尝试英文版本（不带 -zh/-ja/-ko 后缀）
    for suffix in ['', '-zh', '-ja', '-ko']:
        p = os.path.join(DATA_DIR, f'{data_slug}{suffix}.yaml')
        if os.path.isfile(p):
            try:
                data = yaml.safe_load(open(p, encoding='utf-8'))
                if isinstance(data, list) and data:
                    item = data[0]
                    return item.get('name', ''), item.get('url', '')
                elif isinstance(data, dict):
                    return data.get('name', ''), data.get('url', '')
            except:
                pass
    return '', ''

def infer_category(sidebar_prods, tags):
    """推断产品类别"""
    # 优先用 sidebar_products
    if sidebar_prods and sidebar_prods != '':
        cat = CATEGORY_MAP.get(sidebar_prods, sidebar_prods.replace('-', ' ').title())
        return cat
    
    # 从 tags 推断
    tag_text = ' '.join(tags).lower() if tags else ''
    category_keywords = [
        ('coq10', 'CoQ10'),
        ('omega', '鱼油 / Omega-3'),
        ('fish oil', '鱼油 / Omega-3'),
        ('probiotic', '益生菌'),
        ('collagen', '胶原蛋白'),
        ('multivitamin', '多种维生素'),
        ('vitamin d', '维生素 D'),
        ('vitamin k', '维生素 K'),
        ('vitamin b', 'B 族维生素'),
        ('vitamin c', '维生素 C'),
        ('magnesium', '镁'),
        ('creatine', '肌酸'),
        ('prenatal', '孕期维生素'),
        ('turmeric', '姜黄'),
        ('elderberry', '接骨木莓'),
        ('skin', '美容 / 皮肤'),
        ('hair', '美容 / 皮肤'),
        ('joint', '关节'),
        ('bone', '骨骼'),
    ]
    for kw, cat in category_keywords:
        if kw in tag_text:
            return cat
    return '其他'

def infer_brand_from_slug(slug):
    """从 blog slug 推断品牌名"""
    # 尝试匹配字典
    for brand_slug, brand_name in BRAND_FROM_SLUG.items():
        if brand_slug in slug:
            return brand_name
    
    # 找不到，用 slug 前半部分猜测
    parts = slug.split('-')
    # 把品牌 slug 部分转成标题
    brand_candidate = []
    for p in parts:
        if len(p) > 2 and not p.isdigit():
            brand_candidate.append(p.capitalize())
    return ' '.join(brand_candidate[:2]) if brand_candidate else slug

# ========== 主流程 ==========
rows = []  # [(title, brand, product, category, blog_url, product_url, date)]

for slug in sorted(os.listdir(BLOG_DIR)):
    if slug in BEST_SLUGS:
        continue
    
    index_md = os.path.join(BLOG_DIR, slug, 'index.md')
    if not os.path.isfile(index_md):
        continue
    
    with open(index_md, 'r', encoding='utf-8') as f:
        text = f.read()
    
    fm = parse_frontmatter(text)
    title = fm.get('title', slug)
    tags = fm.get('tags', []) or []
    sidebar = fm.get('sidebar_products', '')
    date = fm.get('date', '')
    
    # 推断品牌：优先用 slug 字典匹配，tags 作为后备
    brand = infer_brand_from_slug(slug)
    
    # 只有当 slug 推断失败或不准时才从 tags 找
    # 如果 brand 是 fallback 猜测（长度太短），尝试从 tags 找更好的
    if not brand or brand in slug.replace('-', ' ').title():
        brand_exclude = {
            'vitamin d', 'vitamin k', 'vitamin b', 'vitamin c', 'vitamin e',
            'multivitamin', 'multi vitamin', 'omega', 'omega-3', 'fish oil',
            'coq10', 'ubiquinol', 'probiotic', 'collagen', 'magnesium',
            'creatine', 'prenatal', 'folate', 'folic acid', 'biotin', 'keratin',
            'turmeric', 'curcumin', 'garlic', 'elderberry', 'sambucus',
            'inositol', 'myo-inositol', 'd-chiro', 'nattokinase',
            'gummies', 'softgels', 'capsules', 'tablets', 'liquid', 'powder',
            'hair', 'skin', 'nails', 'joint', 'bone', 'heart', 'brain',
            'immune', 'immune support', 'antioxidant', 'hair health',
            'men', 'women', 'men\'s', 'women\'s', 'kids', 'children',
            'sleep', 'stress', 'mood', 'energy',
            'statin', 'pcos', 'lymphatic', 'thyroid', 'hormonal health',
            'health', 'support', 'formula', 'complex', 'blend', 'organic',
            'vegan', 'non-gmo', 'gluten free', 'third-party',
            'hair skin nails', 'hair, skin & nails', 'hair skin and nails',
            'methylation', 'b vitamins', 'herbal supplements',
            'gummy vitamins', 'vitamins', 'supplements', 'formulas',
        }
        brand_tags = []
        for t in tags:
            tl = t.lower().strip()
            if tl in brand_exclude: continue
            if any(ex in tl for ex in ['vitamin', 'mineral', 'omega', 'coq10',
                                        'probiotic', 'collagen', 'magnesium',
                                        'creatine', 'folate', 'biotin', 'keratin',
                                        'turmeric', 'curcumin', 'garlic', 'elderberry',
                                        'inositol', 'nattokinase', 'folic',
                                        'support', 'health', 'formula', 'complex']):
                continue
            brand_tags.append(t)
        if brand_tags:
            brand = brand_tags[0]
    
    # 推断品类
    category = infer_category(sidebar, tags)
    
    # 提取产品信息
    data_slug = extract_product_grid(text)
    product_name = ''
    product_url = ''
    if data_slug:
        product_name, product_url = get_product_info(data_slug)
    
    blog_url = f'/blog/{slug}/'
    
    rows.append({
        'slug': slug,
        'title': title,
        'brand': brand,
        'product': product_name or title.split(':')[0],
        'category': category,
        'blog_url': blog_url,
        'product_url': product_url,
        'date': str(date),
    })

print(f'收集到 {len(rows)} 个单品 blog')

# ========== 生成 MD ==========
lines = []
lines.append('# 单品 Blog 索引（产品信息版）')
lines.append('')
lines.append('> 本地维护，**不发布到 GitHub**。每次写完新单品文章后，更新：')
lines.append('> ```python scripts/gen_brand_index.py   # 更新品牌对照表```')
lines.append('> ```python scripts/gen_blog_index.py    # 更新单品索引（本文件）```')
lines.append('')

# 按类别分组
from collections import defaultdict
by_cat = defaultdict(list)
for r in rows:
    by_cat[r['category']].append(r)

lines.append('## 按类别分组')
lines.append('')

for cat in sorted(by_cat.keys()):
    items = sorted(by_cat[cat], key=lambda x: x['brand'].lower())
    lines.append(f'### {cat}（{len(items)} 篇）')
    lines.append('')
    lines.append('| 文章 | 品牌 | 产品 | 产品链接 | 发布日期 |')
    lines.append('|---|---|---|---|---|')
    for r in items:
        blog_cell = f'[{r["title"]}]({r["blog_url"]})'
        product_cell = r['product']
        if r['product_url']:
            link_cell = f'[购买]({r["product_url"]})'
        else:
            link_cell = '—'
        date_cell = r['date'][:10] if r['date'] and len(r['date']) >= 10 else ''
        lines.append(f'| {blog_cell} | {r["brand"]} | {product_cell} | {link_cell} | {date_cell} |')
    lines.append('')

# 按品牌分组
by_brand = defaultdict(list)
for r in rows:
    by_brand[r['brand']].append(r)

lines.append('---')
lines.append('')
lines.append('## 按品牌分组')
lines.append('')

for brand in sorted(by_brand.keys(), key=lambda x: x.lower()):
    items = sorted(by_brand[brand], key=lambda x: x['title'])
    lines.append(f'### {brand}（{len(items)} 篇）')
    lines.append('')
    lines.append('| 文章 | 类别 | 产品 | 产品链接 |')
    lines.append('|---|---|---|---|')
    for r in items:
        blog_cell = f'[{r["title"]}]({r["blog_url"]})'
        if r['product_url']:
            link_cell = f'[购买]({r["product_url"]})'
        else:
            link_cell = '—'
        lines.append(f'| {blog_cell} | {r["category"]} | {r["product"]} | {link_cell} |')
    lines.append('')

# 汇总
lines.append('---')
lines.append('')
lines.append(f'**总计**: {len(rows)} 篇单品 blog · {len(by_brand)} 个品牌 · {len(by_cat)} 个类别')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f'✅ 已生成: {OUT}')
print(f'   单品 blog: {len(rows)}')
print(f'   品牌: {len(by_brand)} · 类别: {len(by_cat)}')
for cat in sorted(by_cat.keys()):
    print(f'   {cat}: {len(by_cat[cat])}')
