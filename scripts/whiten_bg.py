"""
把商品图里的"边缘黑色背景"替换成白色。

原理（小白版）：
  想象往图片最外圈倒白色颜料，颜料只能流进"和边框连在一起的黑色区域"，
  流不到产品内部的黑色文字和 logo（因为它们被非黑色像素包围着）。
  这样背景变白，产品本身保持原样。

用法：
  python scripts/whiten_bg.py <目录> [--dry-run]
  python scripts/whiten_bg.py static/images/brands/schiff
"""

import sys
import os
import shutil
from PIL import Image, ImageDraw

# 判定"深色背景"的亮度阈值：低于这个值就当成需要清理的背景
# 注意：不要求纯黑，深墨绿、深蓝这类暗色背景都能覆盖
BLACK_THRESHOLD = 95
# 泛洪填充的容差：与种子像素（角落颜色）的总通道差小于该值才一起填
FILL_TOLERANCE = 55
WHITE = (255, 255, 255)


def luma(px):
    """计算像素亮度，0=纯黑，255=纯白"""
    r, g, b = px[0], px[1], px[2]
    return 0.299 * r + 0.587 * g + 0.114 * b


def border_seeds(w, h, step=12):
    """沿图片四条边每隔若干像素取一个"种子点" """
    seeds = []
    for x in range(0, w, step):
        seeds.append((x, 0))
        seeds.append((x, h - 1))
    for y in range(0, h, step):
        seeds.append((0, y))
        seeds.append((w - 1, y))
    return seeds


def is_dark_fringe(p, very_dark=45, mid_dark=115, sat_limit=22):
    """
    判断像素是否属于"该被清掉的深色残影"。

    关键坑：红色 #C00000 的亮度只有约 57，如果只按亮度判断，
    红色包装盒会被当成黑色背景一起刷白。
    所以规则必须同时看饱和度：
      - 极暗（亮度 < 45）         -> 认定为黑底
      - 中等偏暗 且 几乎没色彩     -> 认定为灰色残影
    红色、绿色这类饱和色因为三通道差异大，不会被误判。
    """
    r, g, b = p[0], p[1], p[2]
    l = 0.299 * r + 0.587 * g + 0.114 * b
    sat = max(r, g, b) - min(r, g, b)
    if l < very_dark:
        return True
    return l < mid_dark and sat < sat_limit


def flood_bg_gradient(img, step_tol=45, max_luma=118):
    """
    清除渐变背景（从画面边缘向内跟随渐变扩散）。

    为什么需要专门处理渐变：
      有些图片背景不是单一颜色，而是从深到浅的墨绿渐变。
      用一个固定"背景色"去匹配，总有色差过大的部分漏掉。

    做法（提示词版）：
      从图片最外圈出发，一步一步往里走。
      每走一步，只允许颜色和"当前位置"相差很小（step_tol），
      一旦遇到明显的颜色边界（比如绿色背景和白色瓶身之间）就停下，不再越界。

    额外防护（max_luma）：
      背景整体偏暗（亮度 < 118），而产品上的亮绿色标签亮度约 134，
      用亮度上限把它挡住，避免把标签一起吃掉。
    """
    w, h = img.size
    px = img.load()
    from collections import deque

    def luma_of(p):
        return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]

    def diff(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])

    q = deque()
    seen = set()

    # 种子：四条边上偏暗的像素
    for x in range(w):
        for y in (0, h - 1):
            p = px[x, y]
            if luma_of(p) < max_luma and (x, y) not in seen:
                seen.add((x, y)); q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            p = px[x, y]
            if luma_of(p) < max_luma and (x, y) not in seen:
                seen.add((x, y)); q.append((x, y))

    if not q:
        return img, False

    filled = 0
    while q:
        x, y = q.popleft()
        cur = px[x, y]
        if cur != WHITE:
            px[x, y] = WHITE
            filled += 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) in seen:
                continue
            np = px[nx, ny]
            if np == WHITE:
                continue
            if luma_of(np) < max_luma and diff(np, cur) <= step_tol:
                seen.add((nx, ny))
                q.append((nx, ny))

    return img, filled > 0


def detect_bg_color(img, border_px=12):
    """
    从图片最外圈采样，猜出背景色。

    做法：统计边框一圈里出现最多的颜色（按 16 级量化后归并）。
    如果背景是白色（典型电商图），返回 None 表示不需要处理。
    """
    w, h = img.size
    px = img.load()
    from collections import Counter

    counter = Counter()
    for y in range(h):
        for x in range(w):
            if x < border_px or x >= w - border_px or y < border_px or y >= h - border_px:
                p = px[x, y]
                # 量化到 16 一档，避免细微色差被拆成不同色
                counter[(p[0] // 16, p[1] // 16, p[2] // 16)] += 1

    if not counter:
        return None
    (qr, qg, qb), _count = counter.most_common(1)[0]
    color = (qr * 16 + 8, qg * 16 + 8, qb * 16 + 8)

    # 白色背景不需要处理
    if luma(color) > 200:
        return None
    return color


def remove_bg_color(img, bg, tol=70):
    """
    按背景色清除残留（只处理与白色连通的区域）。

    为什么不能全局替换：
      深蓝色（logo 文字）与深墨绿背景的通道差只有 95 左右，
      全局按颜色匹配会把 logo 里的深蓝文字一起刷白。
      所以这里改成从白色区域向外扩散，只有"和白色连成一片"的残留才会被清掉。
      产品内部的深色元素被彩色包装包围，扩散进不去，天然安全。
    """
    if bg is None:
        return img
    w, h = img.size
    px = img.load()
    br, bg_, bb = bg
    from collections import deque

    def matches(p):
        return abs(p[0] - br) + abs(p[1] - bg_) + abs(p[2] - bb) <= tol

    q = deque()
    seen = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] == WHITE:
                q.append((x, y))
                seen.add((x, y))

    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) in seen:
                continue
            p = px[nx, ny]
            if p != WHITE and matches(p):
                px[nx, ny] = WHITE
                seen.add((nx, ny))
                q.append((nx, ny))

    return img


def cleanup_dark_fringe(img):
    """
    清理紧贴白色的深色残影（BFS 扩散）。

    泛洪填充后，产品轮廓外侧常留一圈抗锯齿造成的深灰/黑像素，
    它们自身不够黑、没被填充到。这里从白色区域向外扩散，
    把"和白色连通且属于深色残影"的像素刷白。
    """
    w, h = img.size
    px = img.load()
    from collections import deque

    q = deque()
    seen = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] == WHITE:
                q.append((x, y))
                seen.add((x, y))

    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) in seen:
                continue
            p = px[nx, ny]
            if p != WHITE and is_dark_fringe(p):
                px[nx, ny] = WHITE
                seen.add((nx, ny))
                q.append((nx, ny))

    return img


def cleanup_gray_shadow(img, sat_limit=25, low=108, high=232):
    """
    清理中等亮度的灰色投影（BFS 扩散）。

    有些原图自带一块灰色投影（常见在产品右下角）。它不够深，前面的深色规则清不掉；
    但它又没有色彩倾向，正好可以和产品上鲜艳的红、绿包装区分开。

    上下界的作用：
      - 下界 108：避免吃掉深色文字和黑色描边
      - 上界 232：避免顺着产品自身的近白边缘"流进"包装内部
    只处理低饱和像素，所以彩色的包装主体始终安全。
    """
    w, h = img.size
    px = img.load()
    from collections import deque

    def qualifies(p):
        r, g, b = p[0], p[1], p[2]
        l = 0.299 * r + 0.587 * g + 0.114 * b
        if not (low <= l <= high):
            return False
        return (max(r, g, b) - min(r, g, b)) < sat_limit

    q = deque()
    seen = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] == WHITE:
                q.append((x, y))
                seen.add((x, y))

    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) in seen:
                continue
            p = px[nx, ny]
            if p != WHITE and qualifies(p):
                px[nx, ny] = WHITE
                seen.add((nx, ny))
                q.append((nx, ny))

    return img


def remove_isolated_blobs(img, min_ratio=0.15):
    """
    移除孤立的背景杂物（比如原图自带的投影、水印残片）。

    做法：
      1. 把"非白色"像素按连通关系分成若干块（产品本体是最大的一块）
      2. 凡是面积小于最大块 min_ratio 倍的独立小块，统统刷白

    这样产品主体一定保留，而散落在角落的投影会被清掉。
    """
    w, h = img.size
    px = img.load()
    from collections import deque

    visited = [[False] * w for _ in range(h)]
    components = []  # 每项: (面积, [像素坐标列表])

    for sy in range(h):
        for sx in range(w):
            if visited[sy][sx] or px[sx, sy] == WHITE:
                continue
            # BFS 找出一个连通块
            q = deque([(sx, sy)])
            visited[sy][sx] = True
            pixels = []
            while q:
                x, y = q.popleft()
                pixels.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                        if px[nx, ny] != WHITE:
                            visited[ny][nx] = True
                            q.append((nx, ny))
            components.append((len(pixels), pixels))

    if not components:
        return img

    largest = max(c[0] for c in components)
    threshold = largest * min_ratio

    removed = 0
    for area, pixels in components:
        if area < threshold:
            for x, y in pixels:
                px[x, y] = WHITE
            removed += 1

    return img


def whiten_one(path, dry_run=False):
    """处理单张图片；返回 (是否改动, 填充比例)"""
    img = Image.open(path).convert("RGB")
    w, h = img.size

    drawn = 0
    # 第一步：跟随渐变清除背景（主逻辑，能处理纯黑、墨绿、渐变等各种深色背景）
    img, changed = flood_bg_gradient(img)
    if changed:
        drawn += 1

    # 兜底：如果渐变扩散没找到背景，再用角落种子做一次常规泛洪填充
    if not changed:
        for seed in border_seeds(w, h):
            px = img.getpixel(seed)
            if luma(px) < BLACK_THRESHOLD:
                ImageDraw.floodfill(img, seed, WHITE, thresh=FILL_TOLERANCE)
                drawn += 1

    if drawn == 0:
        return False, 0.0

    img = cleanup_dark_fringe(img)
    img = cleanup_gray_shadow(img)
    img = remove_isolated_blobs(img)

    # 统计白色像素比例，用来估算改了多少
    small = img.resize((64, 64))
    white = sum(1 for p in small.getdata() if p == WHITE)
    ratio = white / (64 * 64)

    if not dry_run:
        # 备份原文件
        backup_dir = os.path.join(os.path.dirname(path), "_originals")
        os.makedirs(backup_dir, exist_ok=True)
        backup = os.path.join(backup_dir, os.path.basename(path))
        if not os.path.exists(backup):
            shutil.copy2(path, backup)
        img.save(path, "JPEG", quality=92, optimize=True)

    return True, ratio


def main():
    if len(sys.argv) < 2:
        print("用法: python scripts/whiten_bg.py <目录> [--dry-run]")
        return

    target = sys.argv[1]
    dry = "--dry-run" in sys.argv

    exts = (".jpg", ".jpeg", ".png", ".webp")
    files = sorted(
        f for f in os.listdir(target)
        if f.lower().endswith(exts) and not f.startswith("_")
    )

    changed = 0
    for f in files:
        full = os.path.join(target, f)
        try:
            did, ratio = whiten_one(full, dry_run=dry)
        except Exception as e:
            print(f"[失败] {f}: {e}")
            continue
        if did:
            changed += 1
            flag = "(预演)" if dry else ""
            print(f"[改白] {f}  白色占比 {ratio:.0%} {flag}")

    print(f"\n共 {len(files)} 张，处理 {changed} 张")


if __name__ == "__main__":
    main()
