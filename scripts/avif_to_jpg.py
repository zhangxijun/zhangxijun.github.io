"""
把目录里的 .avif 商品图批量转成 .jpg。

处理要点（小白版）：
  1. AVIF 可能带透明通道。JPEG 不支持透明，如果直接丢给转换器，
     透明部分会变成黑色 —— 这就是之前出现"黑底图片"的原因。
     所以这里先把透明区域铺上一层白底，再存成 JPEG。
  2. 本来就是白底、不带透明的图，原样转格式即可。
  3. 转换成功后删除 .avif，避免 Hugo 把原文件也发布出去。

用法：python scripts/avif_to_jpg.py <目录>
"""

import os
import sys
from PIL import Image


def convert_one(path):
    """转换单张图片，返回 (尺寸, 是否有透明, 四角是否白)"""
    im = Image.open(path)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)

    if has_alpha:
        # 铺白底：先建一张白色画布，再把带透明的图贴上去
        im = im.convert("RGBA")
        canvas = Image.new("RGB", im.size, (255, 255, 255))
        canvas.paste(im, mask=im.getchannel("A"))
        rgb = canvas
    else:
        rgb = im.convert("RGB")

    w, h = rgb.size
    px = rgb.load()
    corners_white = all(
        px[x, y] == (255, 255, 255)
        for x, y in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2))
    )

    dst = os.path.splitext(path)[0] + ".jpg"
    rgb.save(dst, "JPEG", quality=92, optimize=True)
    os.remove(path)
    return (w, h), has_alpha, corners_white


def main():
    if len(sys.argv) < 2:
        print("用法: python scripts/avif_to_jpg.py <目录>")
        return

    target = sys.argv[1]
    files = sorted(f for f in os.listdir(target) if f.lower().endswith(".avif"))

    if not files:
        print("目录里没有 .avif 文件")
        return

    print(f"共 {len(files)} 个 avif 待转换\n")
    print(f"{'文件名':<62} {'尺寸':<12} {'透明':<6} {'白底'}")
    print("-" * 96)

    ok = 0
    for f in files:
        full = os.path.join(target, f)
        try:
            size, alpha, white = convert_one(full)
            ok += 1
            print(f"{f[:60]:<62} {str(size):<12} {'是' if alpha else '否':<6} {'是' if white else '否'}")
        except Exception as e:
            print(f"{f[:60]:<62} 转换失败: {e}")

    print(f"\n成功 {ok} / {len(files)}")


if __name__ == "__main__":
    main()
