// Eksport prezentacji HTML (slajdy 1280×720) do PDF.
// Użycie: node pdf.mjs <prezentacja.html> <wyjście.pdf>
import { resolve } from 'node:path';
import { chromium } from 'playwright';

const [src, out] = process.argv.slice(2);
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await page.goto(`file://${resolve(src)}`, { waitUntil: 'networkidle' });
  await page.pdf({ path: out, width: '1280px', height: '720px', printBackground: true });
  console.log(`slajdów: ${await page.locator('.slide').count()}, zapisano ${out}`);
} finally {
  await browser.close();
}
