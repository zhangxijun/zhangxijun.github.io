// Quick test: fetch 1 iHerb product page and extract Cloudinary image URL
const { chromium } = require('playwright');

(async () => {
  console.log('Starting browser...');
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1920, height: 1080 },
  });
  await context.addInitScript(() => {
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
  });
  const page = await context.newPage();

  // Test product: CGN Omega 800
  const url = 'https://www.iherb.com/pr/california-gold-nutrition-omega-800-high-potency-fish-oil-1-140-mg-per-softgel-90-fish-gelatin-softgels/85180?rcode=RZK388';
  console.log(`Navigating to: ${url}`);
  
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForTimeout(3000);

    // Method 1: og:image
    const ogImage = await page.locator('meta[property="og:image"]').getAttribute('content').catch(() => null);
    console.log('\n[og:image]:', ogImage);

    // Method 2: JSON-LD
    const ldTexts = await page.locator('script[type="application/ld+json"]').allTextContents().catch(() => []);
    for (const ld of ldTexts) {
      const match = ld.match(/https:\/\/cloudinary\.images-iherb\.com\/image\/upload\/[^"'\\]+/);
      if (match) {
        console.log('[JSON-LD cloudinary]:', match[0]);
        break;
      }
    }

    // Method 3: any cloudinary img
    const allImgs = await page.locator('img[src*="cloudinary"]').all();
    console.log(`\nFound ${allImgs.length} cloudinary img elements`);
    for (let i = 0; i < Math.min(5, allImgs.length); i++) {
      const src = await allImgs[i].getAttribute('src');
      console.log(`  [${i}]`, src);
    }
  } catch (e) {
    console.error('Error:', e.message);
  }

  await browser.close();
  console.log('\nDone.');
})();
