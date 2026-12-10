// Playwright script: batch-fetch correct Cloudinary image URLs from iHerb product pages
// Strategy: load page -> extract first Cloudinary /l/ URL from HTML -> verify -> replace
// Run with: node scripts/fix-images.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

// 9 brand YAML files to process
const brandFiles = [
  'california-gold-nutrition.yaml',
  '21st-century.yaml',
  'doctor-s-best.yaml',
  'garden-of-life.yaml',
  'jarrow-formulas.yaml',
  'nature-made.yaml',
  'nordic-naturals.yaml',
  'now-foods.yaml',
  'sports-research.yaml',
];

const dataDir = path.join(__dirname, '..', 'data', 'products');
const progressFile = path.join(__dirname, '..', 'image-fixes.json');

/**
 * 解析 brand YAML：提取每个商品的 name / image / iherbUrl
 * 只处理几个关键字段，足够我们用了
 */
function parseBrandYaml(filePath) {
  let raw = fs.readFileSync(filePath, 'utf-8').replace(/^\uFEFF/, '');
  raw = raw.replace(/\r\n/g, '\n').replace(/\r/g, '\n'); // 规范化 CRLF → LF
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
    if (imgMatch) {
      current.image = imgMatch[1].trim().replace(/["']/g, '');
      continue;
    }
    // 主 url 字段（优先 iherb）
    const urlMatch = line.match(/^\s+url:\s*(https?:\/\/www\.iherb\.com\/pr\/\S+)/);
    if (urlMatch && !current.iherbUrl) {
      current.iherbUrl = urlMatch[1].trim().replace(/["']/g, '');
      continue;
    }
  }
  if (current) items.push(current);
  return items;
}

/** curl 验证图片 URL 是否 200 */
function checkImageOk(url) {
  return new Promise((resolve) => {
    exec(
      `curl.exe -s -o NUL -w "%{http_code}" -L --max-time 8 "${url}"`,
      (err, stdout) => resolve(stdout.trim() === '200')
    );
  });
}

/** 从 iHerb 页面 HTML 中提取第一个 Cloudinary 大图 URL */
function extractFirstLargeImage(html) {
  // 找 /l/ 路径的大图（排除 /s/ /v/ /g/ 等）
  const re = /https:\/\/cloudinary\.images-iherb\.com\/image\/upload\/f_auto,q_auto:[^"'']+\/l\/\d+\.jpg/;
  const m = html.match(re);
  return m ? m[0] : null;
}

async function main() {
  console.log('=== iHerb Image Batch Fixer ===\n');

  // 1. 收集所有需要修复的商品
  const needFix = [];
  for (const file of brandFiles) {
    const fp = path.join(dataDir, file);
    const items = parseBrandYaml(fp);
    for (const item of items) {
      if (item.image.includes('cloudinary') && item.iherbUrl) {
        needFix.push({ ...item, sourceFile: file });
      }
    }
    console.log(`${file}: ${items.length} products, queued: ${needFix.length}`);
  }
  console.log(`\n共 ${needFix.length} 个商品需要检查\n`);

  // 2. 启动浏览器
  const browser = await chromium.launch({
    headless: true,
    args: ['--disable-blink-features=AutomationControlled'],
  });
  const context = await browser.newContext({
    userAgent:
      'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1920, height: 1080 },
    locale: 'en-US',
  });
  await context.addInitScript(() => {
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
  });
  const page = await context.newPage();

  // 3. 逐个处理
  const fixes = [];
  let ok = 0, fail = 0;

  for (let i = 0; i < needFix.length; i++) {
    const item = needFix[i];
    const pct = ((i + 1) / needFix.length * 100).toFixed(1);
    const shortName = item.name.length > 55 ? item.name.substring(0, 55) + '...' : item.name;
    process.stdout.write(`[${pct}% ${i+1}/${needFix.length}] ${item.sourceFile}: ${shortName} ... `);

    try {
      await page.goto(item.iherbUrl, { waitUntil: 'domcontentloaded', timeout: 25000 });
      await page.waitForTimeout(1500 + Math.random() * 1500); // 随机等待

      const html = await page.content();
      const newImage = extractFirstLargeImage(html);

      if (!newImage) {
        console.log('FAIL (no image found)');
        fail++;
        continue;
      }

      // 如果新旧一样（但 curl 说旧的 404，那可能 iHerb 这个 ID 本身还没变？不管了）
      if (newImage === item.image) {
        // 验证一下是不是真的 200
        const isOk = await checkImageOk(newImage);
        if (isOk) {
          console.log('OK (already correct)');
          ok++;
        } else {
          console.log('FAIL (same URL still broken)');
          fail++;
        }
        continue;
      }

      // 验证新 URL
      const isOk = await checkImageOk(newImage);
      if (isOk) {
        console.log(`FIXED ✨`);
        console.log(`    OLD: ${item.image}`);
        console.log(`    NEW: ${newImage}`);
        fixes.push({
          sourceFile: item.sourceFile,
          name: item.name,
          oldImage: item.image,
          newImage: newImage,
        });
        ok++;
      } else {
        console.log('FAIL (new URL also 404)');
        fail++;
      }
    } catch (e) {
      console.log(`ERROR: ${e.message.substring(0, 50)}`);
      fail++;
    }

    // 每 15 个保存进度
    if ((i + 1) % 15 === 0) {
      fs.writeFileSync(progressFile, JSON.stringify(fixes, null, 2));
      console.log(`\n  ⏳ 进度已保存: ${fixes.length} fixed so far...\n`);
    }
  }

  await browser.close();
  fs.writeFileSync(progressFile, JSON.stringify(fixes, null, 2));

  console.log(`\n=== DONE ===`);
  console.log(`Fixed: ${ok} | Failed: ${fail}`);
  console.log(`Results -> ${progressFile}`);

  // 4. 应用修复到 YAML 文件
  console.log(`\n=== 应用修复到 YAML 文件 ===`);
  applyFixes(fixes);
}

/** 把收集到的修复应用回 YAML 文件 */
function applyFixes(fixes) {
  const byFile = {};
  for (const f of fixes) {
    (byFile[f.sourceFile] ||= []).push(f);
  }

  for (const [fileName, fileFixes] of Object.entries(byFile)) {
    const fp = path.join(dataDir, fileName);
    let content = fs.readFileSync(fp, 'utf-8');
    let count = 0;
    for (const fix of fileFixes) {
      if (content.includes(fix.oldImage)) {
        content = content.replace(fix.oldImage, fix.newImage);
        count++;
      }
    }
    fs.writeFileSync(fp, content, 'utf-8');
    console.log(`${fileName}: applied ${count} fixes`);
  }
}

main().catch(console.error);
