// Test wersji demonstracyjnej (hosting statyczny): panel, kampanie, materiał, notatka, wklejenie przykładu
// z README i dowolnego tekstu; konsola bez błędów. Użycie: node demo-statyczne.mjs <adres> [katalog-zrzutów]
import { chromium } from 'playwright';

const BASE = process.argv[2] ?? 'http://127.0.0.1:8090';
const SHOTS = process.argv[3];
const EXAMPLE =
  'Zarabiam 3 tys. zł tygodniowo na platformie Orbitrade, bez żadnego ryzyka! Załóż konto z moim kodem ORBI50 z linku w bio i odbierz bonus na start.';

const fail = (msg) => {
  console.error(`BŁĄD: ${msg}`);
  process.exit(1);
};

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const problems = [];
  page.on('console', (m) => ['error', 'warning'].includes(m.type()) && problems.push(`${m.type()}: ${m.text()}`));
  page.on('pageerror', (e) => problems.push(`pageerror: ${e.message}`));
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await page.getByText('Wersja demonstracyjna').waitFor();
  const campaigns = await page.locator('.campaign').count();
  const rows = await page.locator('table tbody tr').count();
  if (campaigns < 1 || rows < 10) fail(`za mało danych: kampanie ${campaigns}, wiersze ${rows}`);
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/demo-panel.png` });

  await page.locator('.campaign .chip').first().click();
  await page.waitForSelector('.drawer .checklist');
  const href = await page.getByRole('link', { name: 'Notatka do sprawy' }).getAttribute('href');
  await page.getByRole('button', { name: 'Zamknij szczegóły' }).click();

  const form = page.locator('form', { has: page.getByLabel('Treść materiału') });
  await form.getByLabel('Treść materiału').fill(EXAMPLE);
  await form.getByRole('button', { name: 'Analizuj' }).click();
  await page.waitForSelector('.drawer .checklist');
  const score = await page.locator('.drawer .score-value').textContent();
  await page.getByRole('button', { name: 'Zamknij szczegóły' }).click();

  await form.getByLabel('Treść materiału').fill('Dowolny nowy tekst o inwestowaniu, którego nie ma w zapisanych materiałach.');
  await form.getByRole('button', { name: 'Analizuj' }).click();
  await page.getByText('analiza nowych treści jest wyłączona').first().waitFor({ timeout: 5000 });

  const report = await browser.newPage({ viewport: { width: 1000, height: 1300 } });
  report.on('pageerror', (e) => problems.push(`pageerror (notatka): ${e.message}`));
  await report.goto(new URL(href, BASE).toString(), { waitUntil: 'networkidle' });
  await report.waitForSelector('.report h1');
  if (SHOTS) await report.screenshot({ path: `${SHOTS}/demo-notatka.png` });

  if (problems.length) fail(problems.join(' | '));
  console.log(`kampanie ${campaigns}, materiały ${rows}, przykład z README: wynik ${score}; komunikat dla nowej treści i notatka działają; konsola czysta`);
} finally {
  await browser.close();
}
