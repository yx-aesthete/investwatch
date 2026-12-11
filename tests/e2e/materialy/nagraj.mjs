// Nagranie demo (≤ 2 min) na żywym stosie: napisy na ekranie, bez lektora. Scenariusz: SCENARIUSZ.md.
// Użycie: make materialy (albo node nagraj.mjs <katalog-wyjściowy> [adres]); wynik: plik .webm, konwersja do mp4 w Makefile.
import { chromium } from 'playwright';

const OUT = process.argv[2];
const BASE = process.argv[3] ?? 'http://127.0.0.1:8088';
const VIEW = { width: 1440, height: 900 };
const POST =
  'Hej! Od pół roku gram na kontraktach CFD na platformie Bałtyk Markets i mam już 15 tys. zł na plusie 🚀 ' +
  'Zysk 20% miesięcznie to u mnie standard, ryzyka praktycznie nie ma. Załóż konto z moim kodem ZYSK50, ' +
  'a dostaniesz bonus na start. Nie zwlekaj, oferta tylko do niedzieli!';

const CAPTION_JS = `
  window.__caption = (text) => {
    let el = document.getElementById('__cap');
    if (!el) {
      el = document.createElement('div');
      el.id = '__cap';
      el.style.cssText = 'position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:99999;' +
        'max-width:1100px;padding:14px 22px;border-radius:10px;background:rgba(16,24,40,.88);color:#fff;' +
        'font:600 22px/1.35 Helvetica Neue,Arial,sans-serif;text-align:center;box-shadow:0 8px 30px rgba(0,0,0,.25)';
      document.body.appendChild(el);
    }
    el.textContent = text;
    el.style.display = text ? 'block' : 'none';
  };`;

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function caption(page, text, ms) {
  await page.evaluate((t) => window.__caption(t), text);
  if (ms) await wait(ms);
}

async function main() {
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: VIEW, recordVideo: { dir: OUT, size: VIEW }, locale: 'pl-PL' });
  const page = await context.newPage();
  await page.addInitScript(CAPTION_JS);
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await page.waitForSelector('.campaign');

  await caption(page, 'InvestWatch: monitoring reklam usług inwestycyjnych dla UKNF. Cały stos lokalnie, jedną komendą.', 6000);
  await caption(page, 'Trend incydentów, tabela materiałów, alerty na żywo i kalibracja progu.', 5000);

  await caption(page, 'Wklejamy post finfluencera z Instagrama…');
  await page.getByLabel('Treść materiału').click();
  await page.getByLabel('Treść materiału').pressSequentially(POST.slice(0, 120), { delay: 18 });
  await page.getByLabel('Treść materiału').fill(POST);
  await page.getByLabel('Reklamujący').fill('@szybki.zysk');
  const form = page.locator('form', { has: page.getByLabel('Treść materiału') });
  await form.getByLabel('Źródło').selectOption('instagram');
  await wait(1200);
  await caption(page, 'System sprawdza go listą kontrolną trzech modułów (M1, M2, M3) i modelem Gemma.');
  await form.getByRole('button', { name: 'Analizuj' }).click();
  await page.waitForSelector('.drawer .checklist', { timeout: 90000 });
  await wait(2500);

  await caption(page, 'Każdy punkt: werdykt, podstawa prawna i cytat. Cytat, którego nie ma w treści, kod odrzuca.', 5000);
  await page.locator('.drawer .checklist').scrollIntoViewIfNeeded();
  await wait(3000);
  const quote = page.locator('.drawer button.quote').first();
  if (await quote.count()) {
    await quote.click();
    await caption(page, 'Klik w cytat podświetla go w pełnym tekście materiału.', 4000);
  }
  await page.getByRole('button', { name: 'Zamknij szczegóły' }).click();
  await wait(800);

  await page.locator('.campaigns').scrollIntoViewIfNeeded();
  await caption(page, 'Kampanie: cztery „niezależne” posty z czterech platform to jedna sprawa.', 5000);
  await caption(page, 'Wspólny scenariusz, wspólny link partnerski i podmiot z listy ostrzeżeń KNF.', 5000);
  await page.locator('.campaign .chip').first().click();
  await page.waitForSelector('.campaign-note');
  await caption(page, 'Z każdego materiału widać pozostałych autorów kampanii.', 4500);

  await caption(page, 'Jednym kliknięciem notatka do akt sprawy: naruszenia, cytaty, podstawa prawna, kampania.');
  // Notatka w tej samej karcie, żeby nagranie było jednym plikiem.
  const href = await page.getByRole('link', { name: 'Notatka do sprawy' }).getAttribute('href');
  await wait(1500);
  await page.goto(new URL(href, BASE).toString(), { waitUntil: 'networkidle' });
  await page.waitForSelector('.report h1');
  await caption(page, 'Notatka do sprawy: druk albo PDF z przeglądarki.', 3500);
  await page.mouse.wheel(0, 700);
  await wait(3000);
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await page.waitForSelector('.campaign');
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));
  await caption(page, 'Kalibracja: nadzorca wybiera kompromis między fałszywymi alarmami a pominiętymi naruszeniami.');
  const slider = page.getByLabel('Próg ryzyka');
  for (const v of ['0.6', '0.7', '0.4', '0.5']) {
    await slider.evaluate((el, val) => {
      const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
      set.call(el, val);
      el.dispatchEvent(new Event('input', { bubbles: true }));
    }, v);
    await wait(1500);
  }
  await caption(page, 'Na czterech ślepych zbiorach testowych: F1 0,72–0,77.', 5000);
  await caption(page, 'InvestWatch · on-premise · otwarty model · bez zewnętrznych API', 3500);

  await context.close();
  await browser.close();
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
