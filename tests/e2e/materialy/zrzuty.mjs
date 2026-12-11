// Zrzuty ekranu do prezentacji z działającego stosu (po make up i make seed).
// Użycie: node zrzuty.mjs <katalog-wyjściowy> [adres, domyślnie http://127.0.0.1:8088]
import { chromium } from 'playwright';

const OUT = process.argv[2];
const BASE = process.argv[3] ?? 'http://127.0.0.1:8088';

const browser = await chromium.launch();
try {
  const res = await fetch(`${BASE}/api/campaigns`);
  const campaigns = await res.json();
  if (!campaigns.length) throw new Error('brak kampanii w bazie: uruchom seed.py ... kampania');
  const caseId = campaigns[0].records[0].id;

  const page = await browser.newPage({ viewport: { width: 1440, height: 2200 }, deviceScaleFactor: 1.5 });
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await page.waitForSelector('.campaign');
  await page.waitForTimeout(800);
  const trend = await page.locator('.main-col > *').nth(2).boundingBox();
  await page.screenshot({ path: `${OUT}/dashboard.png`, clip: { x: 0, y: trend.y - 16, width: 1440, height: 760 } });
  await page.locator('.campaigns').screenshot({ path: `${OUT}/kampania.png` });

  await page.setViewportSize({ width: 1440, height: 900 });
  await page.locator('.campaign .chip').first().click();
  await page.waitForSelector('.drawer .checklist');
  await page.locator('.drawer .checklist').evaluate((el) => el.scrollIntoView({ block: 'start' }));
  await page.waitForTimeout(600);
  await page.locator('.drawer').screenshot({ path: `${OUT}/detal.png` });

  const report = await browser.newPage({ viewport: { width: 1000, height: 1300 }, deviceScaleFactor: 1.5 });
  await report.goto(`${BASE}/?notatka=${caseId}`, { waitUntil: 'networkidle' });
  await report.waitForSelector('.report h1');
  await report.screenshot({ path: `${OUT}/notatka.png` });
  console.log(`zrzuty zapisane w ${OUT}`);
} finally {
  await browser.close();
}
