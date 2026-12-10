// Test: Playwright to fetch image from Amazon product page
const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1920, height: 1080 },
  });
  const page = await context.newPage();

  // Test: Doctor's Best Magnesium ASIN B000BD0RT0
  const url = 'https://www.amazon.com/dp/B000BD0RT0';
  console.log('Loading:', url);
  
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForTimeout(3000);

    const title = await page.title();
    console.log('Title:', title.substring(0, 80));

    // Method 1: og:image
    const ogImg = await page.locator('meta[property="og:image"]').getAttribute('content').catch(() => null);
    console.log('og:image:', ogImg);

    // Method 2: landingImage / imgBlkFront
    const mainImg = await page.locator('#landingImage, #imgBlkFront, #main-image').first().getAttribute('src').catch(() => null);
    console.log('Main img src:', mainImg);

    // Method 3: Any media-amazon CDN image in page
    const html = await page.content();
    const matches = [...html.matchAll(/https:\/\/m\.media-amazon\.com\/images\/I\/[^"'']+\.jpg/g)];
    console.log('\nAll Amazon CDN images found:', matches.length);
    matches.slice(0, 5).forEach((m, i) => console.log(`  [${i}]`, m[0]));
  } catch (e) {
    console.error('Error:', e.message);
  }

  await browser.close();
})();
