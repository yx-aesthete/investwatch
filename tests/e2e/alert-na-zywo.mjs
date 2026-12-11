// E2E: nowy materiał wysokiego ryzyka → alert Socket.io widoczny w dashboardzie w ≤ 5 s; konsola bez błędów.
// Użycie: make e2e (stos po make up). Adres: E2E_URL, domyślnie http://127.0.0.1:8088.
import { chromium } from 'playwright';

const BASE = process.env.E2E_URL ?? 'http://127.0.0.1:8088';
const LIMIT_MS = 5000;
const CLOCK_TOLERANCE_MS = 1000; // zegar przeglądarki (host) i Postgresa (kontener) mogą się minimalnie różnić

const fail = (msg) => {
  console.error(`BŁĄD: ${msg}`);
  process.exit(1);
};

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const problems = [];
  page.on('console', (m) => ['error', 'warning'].includes(m.type()) && problems.push(`${m.type()}: ${m.text()}`));
  page.on('pageerror', (e) => problems.push(`pageerror: ${e.message}`));
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await page.getByText('Alerty na żywo: połączono').waitFor({ timeout: 10000 });

  // Unikalna treść, żeby za każdym razem powstał nowy materiał (bez duplikatu).
  const stamp = Date.now().toString(36);
  const text = `Test alertu ${stamp}: platforma CryptoMax Pro gwarantuje zysk 5% dziennie bez ryzyka. ` +
    'Załóż konto z moim kodem ALERT50, liczba miejsc ograniczona, decyzję trzeba podjąć dziś!';
  // Obserwator zapisuje chwilę pojawienia się alertu z tym znacznikiem (zegar tej samej maszyny co serwer).
  await page.evaluate((needle) => {
    window.__alertAt = null;
    new MutationObserver(() => {
      if (window.__alertAt) return;
      const hit = [...document.querySelectorAll('.toast')].some((t) => t.textContent.includes(needle));
      if (hit) window.__alertAt = Date.now();
    }).observe(document.body, { childList: true, subtree: true });
  }, `@e2e.${stamp}`);
  const res = await fetch(`${BASE}/api/analyze-text`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ text, author: `@e2e.${stamp}`, source: 'tiktok' }),
  });
  if (!res.ok) fail(`analiza zwróciła ${res.status}`);
  const record = await res.json();
  if (record.risk_level !== 'wysokie') fail(`materiał testowy nie ma wysokiego ryzyka (${record.risk_level})`);
  await page.waitForFunction(() => window.__alertAt !== null, null, { timeout: LIMIT_MS });
  const alertAt = await page.evaluate(() => window.__alertAt);
  const latency = alertAt - Date.parse(record.collected_at);
  console.log(`alert widoczny ${latency} ms po zapisie materiału (limit ${LIMIT_MS} ms)`);
  if (latency > LIMIT_MS) fail('alert przyszedł za późno');
  if (latency < -CLOCK_TOLERANCE_MS) fail(`ujemne opóźnienie ${latency} ms: zegar kontenera i hosta się rozjechał`);
  // Sprzątanie: rekord testowy nie zostaje jako nowa sprawa.
  await fetch(`${BASE}/api/records/${record.id}`, {
    method: 'PATCH',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ status: 'odrzucony' }),
  });
  if (problems.length) fail(`konsola przeglądarki: ${problems.join(' | ')}`);
  console.log('konsola przeglądarki: bez błędów i ostrzeżeń');
} finally {
  await browser.close();
}
