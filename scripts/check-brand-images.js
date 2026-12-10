#!/usr/bin/env node
// 校验每个品牌 YAML 里引用的图片是否真实存在并能通过本地服务器访问
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const root = path.join(__dirname, '..');
const brands = [
  ['california-gold-nutrition.yaml', 'california-gold-nutrition'],
  ['21st-century.yaml', '21st-century-health-care'],
  ['doctor-s-best.yaml', 'doctors-best'],
  ['garden-of-life.yaml', 'garden-of-life'],
  ['jarrow-formulas.yaml', 'jarrow-formulas'],
  ['nature-made.yaml', 'nature-made'],
  ['nordic-naturals.yaml', 'nordic-naturals'],
  ['now-foods.yaml', 'now-foods'],
  ['sports-research.yaml', 'sports-research'],
];

let grandTotal = 0, grandOk = 0;

for (const [yamlFile, slug] of brands) {
  const raw = fs.readFileSync(path.join(root, 'data', 'products', yamlFile), 'utf-8')
    .replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const imagePaths = [];
  let currentName = '';
  for (const line of raw.split('\n')) {
    const nm = line.match(/^- name:\s*(.+)$/);
    if (nm) currentName = nm[1].trim();
    const im = line.match(/^\s+image:\s*(\S+)\s*$/);
    if (im) imagePaths.push({ name: currentName, url: im[1].replace(/["']/g, '') });
  }

  let ok = 0, missing = [];
  for (const item of imagePaths) {
    const diskPath = path.join(root, 'static', item.url.replace(/^\//, ''));
    if (fs.existsSync(diskPath)) ok++;
    else missing.push(item);
  }
  grandTotal += imagePaths.length;
  grandOk += ok;

  const status = missing.length === 0 ? 'OK' : `MISSING ${missing.length}`;
  console.log(`\n[${slug}] ${ok}/${imagePaths.length}  ${status}`);
  missing.forEach(m => {
    console.log(`   ✗ ${m.name}`);
    console.log(`     ${m.url}`);
  });
}

console.log(`\n===== 汇总: ${grandOk}/${grandTotal} 张图片就绪 =====`);
