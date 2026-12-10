// Debug: see what page actually loads
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1920, height: 1080 },
  });
  const page = await context.newPage();

  const url = 'https://www.iherb.com/pr/california-gold-nutrition-omega-3-premium-fish-oil-100-fish-gelatin-softgels-1-100-mg-per-softgel/62118?rcode=RZK388';
  console.log('Loading:', url);
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
  await page.waitForTimeout(5000);

  const title = await page.title();
  console.log('Title:', title);
  
  const urlLoaded = page.url();
  console.log('Final URL:', urlLoaded);

  const html = await page.content();
  console.log('HTML length:', html.length);

  // Save
  fs.writeFileSync('e:/ibetterlife/scripts/debug-fail.html', html);
  
  // Show visible text
  const text = await page.locator('body').innerText().catch(() => '');
  console.log('\nVisible text (first 800):');
  console.log(text.substring(0, 800));

  // Check for common block indicators
  if (html.includes('cloudflare') || html.includes('Cloudflare')) console.log('\n🚫 Cloudflare detected!');
  if (html.includes('captcha')) console.log('\n🚫 Captcha detected!');
  if (html.includes('verify you are human')) console.log('\n🚫 Human verification detected!');

  await browser.close();
})();
