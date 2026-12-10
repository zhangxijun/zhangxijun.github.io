// 校验每个品牌 YAML 的 image 文件名是否与 name 的 slug 完全一致
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const brands = ['schiff', 'thorne', 'solgar', 'life-extension', 'vital-proteins', 'naturewise'];

function slugify(t) {
  return t.toLowerCase()
    .replace(/[^a-z0-9\s-]/g, '')
    .replace(/\s+/g, '-')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '');
}

let bad = 0;
for (const slug of brands) {
  const raw = fs.readFileSync(path.join(root, 'data', 'products', slug + '.yaml'), 'utf-8')
    .replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  let name = '', img = '';
  const rows = [];
  for (const line of raw.split('\n')) {
    const nm = line.match(/^- name:\s*(.+)$/);
    if (nm) { name = nm[1].trim(); continue; }
    const im = line.match(/^\s+image:\s*(\S+)\s*$/);
    if (im && name) {
      rows.push({ name, img: im[1] });
      name = '';
    }
  }
  const mismatches = rows.filter(r => {
    const expected = `/images/brands/${slug}/${slugify(r.name)}.jpg`;
    return r.img !== expected;
  });
  console.log(`[${slug}] ${rows.length} rows, mismatches: ${mismatches.length}`);
  mismatches.forEach(m => {
    console.log(`   name: ${m.name}`);
    console.log(`   yaml: ${m.img}`);
    console.log(`   want: /images/brands/${slug}/${slugify(m.name)}.jpg`);
  });
  bad += mismatches.length;
}
console.log(`\nTotal mismatches: ${bad}`);
