// Debug: save screenshot + HTML to see what iHerb shows us
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  console.log('Starting browser...');
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1920, height: 1080 },
  });
  await context.addInitScript(() => {
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
  });
  const page = await context.newPage();

  const url = 'https://www.iherb.com/pr/california-gold-nutrition-omega-800-high-potency-fish-oil-1-140-mg-per-softgel-90-fish-gelatin-softgels/85180?rcode=RZK388';
  console.log(`Navigating to: ${url}`);
  
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForTimeout(5000);

    // Save screenshot
    await page.screenshot({ path: 'e:/ibetterlife/scripts/debug-screenshot.png', fullPage: false });
    console.log('Screenshot saved to debug-screenshot.png');

    // Save HTML
    const html = await page.content();
    fs.writeFileSync('e:/ibetterlife/scripts/debug-page.html', html);
    console.log(`HTML saved (${html.length} bytes)`);

    // Check title
    const title = await page.title();
    console.log(`Page title: ${title}`);

    // Show first 500 chars of visible text
    const text = await page.locator('body').innerText();
    console.log(`\nVisible text (first 500 chars):`);
    console.log(text.substring(0, 500));
  } catch (e) {
    console.error('Error:', e.message);
  }

  // Keep browser open for 5s then close
  await page.waitForTimeout(3000);
  await browser.close();
})();
