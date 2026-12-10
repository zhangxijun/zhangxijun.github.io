// Test with CRLF handling fix
const fs = require('fs');
const path = require('path');
const fp = path.join(__dirname, '..', 'data', 'products', 'california-gold-nutrition.yaml');
let raw = fs.readFileSync(fp, 'utf-8').replace(/^\uFEFF/, '');
raw = raw.replace(/\r\n/g, '\n').replace(/\r/g, '\n'); // Normalize line endings
const items = [];
let current = null;
for (const line of raw.split('\n')) {
  const nameMatch = line.match(/^- name:\s*(.+)$/);
  if (nameMatch) {
    if (current) items.push(current);
    current = { name: nameMatch[1].trim(), image: '', iherbUrl: '' };
    continue;
  }
  if (!current) continue;
  const imgMatch = line.match(/^\s+image:\s*(https?:\/\/\S+)/);
  if (imgMatch) { current.image = imgMatch[1].trim().replace(/["']/g, ''); continue; }
  const urlMatch = line.match(/^\s+url:\s*(https?:\/\/www\.iherb\.com\/pr\/\S+)/);
  if (urlMatch && !current.iherbUrl) { current.iherbUrl = urlMatch[1].trim().replace(/["']/g, ''); continue; }
}
if (current) items.push(current);
console.log('Total items:', items.length);
console.log('With cloudinary:', items.filter(i => i.image.includes('cloudinary')).length);
console.log('With iherbUrl:', items.filter(i => i.iherbUrl).length);
items.slice(0, 2).forEach((it, i) => {
  console.log(i, '|', it.name.substring(0, 45));
  console.log('  img:', it.image.substring(0, 70));
  console.log('  url:', it.iherbUrl.substring(0, 80));
});
