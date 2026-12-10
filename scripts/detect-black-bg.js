// 检测品牌图片是否为大面积黑色背景
// 思路：分别采样图片四条边框上的多个点，统计"近黑"像素占比
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const dir = process.argv[2] || path.join(__dirname, '..', 'static', 'images', 'brands', 'schiff');
const files = fs.readdirSync(dir).filter(f => /\.(jpg|jpeg|png|webp)$/i.test(f)).sort();

// 用 ffmpeg 把图片裁成 1x1 缩略图分别取四边中点和四角，读平均亮度
function avgLuma(file, filter) {
  const out = path.join(process.env.TEMP, 'probe.png');
  execSync(`ffmpeg -y -loglevel error -i "${file}" -vf "${filter}" -f rawvideo -pix_fmt rgb24 -`, { stdio: ['ignore', 'pipe', 'ignore'] });
  return null;
}

// 更稳的做法：用 ffmpeg 输出整图缩到 8x8，读 8x8 的原始 RGB
function shrink8(file) {
  const buf = execSync(
    `ffmpeg -y -loglevel error -i "${file}" -vf "scale=8:8:flags=area" -f rawvideo -pix_fmt rgb24 -`,
    { maxBuffer: 10 * 1024 * 1024 }
  );
  return buf; // 8*8*3 = 192 bytes
}

const results = [];
for (const f of files) {
  const full = path.join(dir, f);
  let buf;
  try { buf = shrink8(full); } catch (e) { console.log(`跳过 ${f}`); continue; }
  if (buf.length < 192) { console.log(`跳过 ${f} (数据不足)`); continue; }

  // 取边框一圈的像素（8x8 网格的第一行/最后一行/第一列/最后一列）
  const idx = (x, y) => (y * 8 + x) * 3;
  const border = [];
  for (let x = 0; x < 8; x++) { border.push(idx(x, 0)); border.push(idx(x, 7)); }
  for (let y = 1; y < 7; y++) { border.push(idx(0, y)); border.push(idx(7, y)); }

  let dark = 0;
  for (const i of border) {
    const r = buf[i], g = buf[i + 1], b = buf[i + 2];
    const luma = 0.299 * r + 0.587 * g + 0.114 * b;
    if (luma < 50) dark++;
  }
  const pct = Math.round((dark / border.length) * 100);

  // 中心区域平均亮度，用于区分"黑底白瓶"和"整张全黑"
  const centerIdx = [idx(3,3), idx(4,3), idx(3,4), idx(4,4)];
  let centerLuma = 0;
  for (const i of centerIdx) centerLuma += 0.299*buf[i] + 0.587*buf[i+1] + 0.114*buf[i+2];
  centerLuma = Math.round(centerLuma / 4);

  results.push({ f, pct, centerLuma });
}

console.log('文件名'.padEnd(80) + '边框黑占比  中心亮度');
console.log('-'.repeat(105));
for (const r of results.sort((a,b) => b.pct - a.pct)) {
  const flag = r.pct >= 75 ? '  <== 黑底' : '';
  console.log(r.f.padEnd(80) + String(r.pct).padStart(6) + '%   ' + String(r.centerLuma).padStart(6) + flag);
}
