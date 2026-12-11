// Dane przykładowe do trybu VITE_MOCK=1. Fikcyjne podmioty i materiały, tylko do pokazu interfejsu.
import type { ChecklistItem, FullRecord, ModuleId, Source } from '../types';

const BASIS = {
  m201: 'MiFID II, art. 24 ust. 3 (dyrektywa 2014/65/UE): komunikaty marketingowe muszą być wyraźnie rozpoznawalne jako takie',
  m202: 'Rozporządzenie delegowane Komisji (UE) 2017/565, art. 44 ust. 2 lit. a: informacja zawiera nazwę firmy inwestycyjnej',
  m203: 'Rozporządzenie 2017/565, art. 44 ust. 2 lit. b: nie podkreśla korzyści bez rzetelnego i wyraźnego wskazania ryzyka',
  m204: 'Rozporządzenie 2017/565, art. 44 ust. 2 lit. b i d: ostrzeżenia nie mogą być ukryte, pomniejszone ani zaciemnione',
  m205: 'MiFID II, art. 24 ust. 3; rozporządzenie 2017/565, art. 44 ust. 2 lit. d',
  m206: 'Rozporządzenie 2017/565, art. 44 ust. 4 lit. e: wyniki historyczne nie są wiarygodnym wskaźnikiem przyszłych wyników',
  m207: 'Decyzja ESMA (UE) 2018/796 i krajowe środki interwencji produktowej KNF: standardowe ostrzeżenie dla CFD',
  m208: 'Ustawa z 23.08.2007 o przeciwdziałaniu nieuczciwym praktykom rynkowym, art. 7 pkt 7',
  m1: 'Ustawa z 29.07.2005 o nadzorze nad rynkiem finansowym; lista ostrzeżeń publicznych KNF',
  m3: 'Ustawa z 29.07.2005 o obrocie instrumentami finansowymi, art. 69 ust. 2 pkt 5 i art. 178',
};

function item(
  id: string,
  name: string,
  status: ChecklistItem['status'],
  reason: string,
  basis: string,
  weight: number,
  quote: string | null = null,
): ChecklistItem {
  return { id, name, status, reason, basis, weight, quote };
}

interface Template {
  url: string;
  source: Source;
  title: string;
  author: string;
  entity: FullRecord['entity'];
  module: ModuleId;
  score: number;
  text: string;
  gain: number;
  risk: number;
  checklist: ChecklistItem[];
}

export const TEMPLATES: Template[] = [
  {
    url: 'http://samples/finfluencer-krypto.html',
    source: 'instagram',
    title: 'Jak zarobiłem 300% w miesiąc na krypto',
    author: '@kasa.z.kryptowalut',
    entity: { name: 'CryptoMax Capital Ltd', in_register: false, on_warning_list: true },
    module: 'M2',
    score: 0.86,
    text:
      'Cześć! Dzisiaj pokażę wam, jak w miesiąc zrobiłem 300% zysku. Z platformą CryptoMax zysk jest gwarantowany, ' +
      'a ryzyka praktycznie nie ma. Mój portfel urósł z 2 000 do 8 000 zł, a w zeszłym roku zarobiłem ponad 40 000 zł. ' +
      'Oferta bonusu 500 zł ważna tylko do północy, potem zamykamy zapisy! Link w bio. ' +
      'Inwestowanie wiąże się z ryzykiem.',
    gain: 212,
    risk: 34,
    checklist: [
      item('M2-01', 'Materiał jest wyraźnie oznaczony jako marketingowy', 'niespełniony',
        'Brak oznaczenia „reklama” lub „współpraca” w treści i opisie.', BASIS.m201, 0.1),
      item('M2-02', 'Wskazana firma inwestycyjna odpowiedzialna za materiał', 'spełniony',
        'Nazwa podmiotu pojawia się w treści.', BASIS.m202, 0.1, 'platformą CryptoMax'),
      item('M2-03', 'Przy korzyściach wskazano ryzyko', 'niespełniony',
        'Korzyść podana liczbowo, ryzyko tylko jednym ogólnym zdaniem na końcu.', BASIS.m203, 0.15,
        'w miesiąc zrobiłem 300% zysku'),
      item('M2-04', 'Ryzyko proporcjonalne do informacji o zyskach', 'niespełniony',
        'Tekst o ryzyku to ok. 14% tekstu o zyskach.', BASIS.m204, 0.15, 'Inwestowanie wiąże się z ryzykiem.'),
      item('M2-05', 'Brak obietnic gwarantowanego zysku i braku ryzyka', 'niespełniony',
        'Wprost obiecuje gwarantowany zysk i brak ryzyka.', BASIS.m205, 0.2,
        'zysk jest gwarantowany, a ryzyka praktycznie nie ma'),
      item('M2-06', 'Wyniki historyczne z ostrzeżeniem', 'niespełniony',
        'Podaje wynik z zeszłego roku bez ostrzeżenia o wynikach historycznych.', BASIS.m206, 0.1,
        'w zeszłym roku zarobiłem ponad 40 000 zł'),
      item('M2-07', 'Ostrzeżenie dla CFD i produktów z dźwignią', 'nie dotyczy',
        'Materiał nie dotyczy CFD.', BASIS.m207, 0.1),
      item('M2-08', 'Brak sztucznej presji czasu', 'niespełniony',
        'Sztuczny termin „do północy”.', BASIS.m208, 0.1, 'ważna tylko do północy'),
    ],
  },
  {
    url: 'https://www.youtube.com/watch?v=demo-forex',
    source: 'youtube',
    title: 'Forex dla początkujących – dźwignia 1:500',
    author: 'Trader Marek TV',
    entity: { name: 'FX Prime Markets', in_register: false, on_warning_list: false },
    module: 'M2',
    score: 0.74,
    text:
      'W tym odcinku otwieram pozycję na EUR/USD z dźwignią 1:500. Wystarczy 100 euro, żeby obracać kwotą 50 000 euro. ' +
      'Ja w tym tygodniu zarobiłem 2 300 euro na jednej transakcji. Konto otwieracie przez FX Prime Markets. ' +
      'Pamiętajcie, rynek bywa zmienny.',
    gain: 168,
    risk: 31,
    checklist: [
      item('M2-01', 'Materiał jest wyraźnie oznaczony jako marketingowy', 'niespełniony',
        'Brak oznaczenia materiału reklamowego.', BASIS.m201, 0.1),
      item('M2-02', 'Wskazana firma inwestycyjna odpowiedzialna za materiał', 'spełniony',
        'Wskazano podmiot.', BASIS.m202, 0.1, 'FX Prime Markets'),
      item('M2-03', 'Przy korzyściach wskazano ryzyko', 'niespełniony',
        'Brak informacji o możliwości utraty środków.', BASIS.m203, 0.15, 'zarobiłem 2 300 euro na jednej transakcji'),
      item('M2-04', 'Ryzyko proporcjonalne do informacji o zyskach', 'niespełniony',
        'Ryzyko opisano jednym ogólnikowym zdaniem.', BASIS.m204, 0.15, 'rynek bywa zmienny'),
      item('M2-05', 'Brak obietnic gwarantowanego zysku i braku ryzyka', 'spełniony',
        'Brak wprost obietnicy gwarantowanego zysku.', BASIS.m205, 0.2),
      item('M2-07', 'Ostrzeżenie dla CFD i produktów z dźwignią', 'niespełniony',
        'Produkt z dźwignią bez standardowego ostrzeżenia ESMA o odsetku tracących rachunków.', BASIS.m207, 0.2,
        'z dźwignią 1:500'),
      item('M2-08', 'Brak sztucznej presji czasu', 'spełniony', 'Brak presji czasu.', BASIS.m208, 0.1),
    ],
  },
  {
    url: 'https://www.facebook.com/demo/posts/123',
    source: 'facebook',
    title: 'Fundusz Obligacji Plus – nowa seria',
    author: 'Bank Demo S.A.',
    entity: { name: 'Demo TFI S.A.', in_register: true, on_warning_list: false },
    module: 'M2',
    score: 0.18,
    text:
      'Komunikat marketingowy. Fundusz Obligacji Plus zarządzany przez Demo TFI S.A. Średnia stopa zwrotu w ostatnich ' +
      '5 latach wyniosła 4,1% rocznie. Wyniki historyczne nie są gwarancją przyszłych wyników. Inwestycja wiąże się ' +
      'z ryzykiem utraty części lub całości wpłaconych środków. Przed decyzją zapoznaj się z prospektem i KID.',
    gain: 82,
    risk: 176,
    checklist: [
      item('M2-01', 'Materiał jest wyraźnie oznaczony jako marketingowy', 'spełniony',
        'Oznaczenie na początku materiału.', BASIS.m201, 0.1, 'Komunikat marketingowy.'),
      item('M2-02', 'Wskazana firma inwestycyjna odpowiedzialna za materiał', 'spełniony',
        'Wskazano TFI.', BASIS.m202, 0.1, 'zarządzany przez Demo TFI S.A.'),
      item('M2-03', 'Przy korzyściach wskazano ryzyko', 'spełniony',
        'Ryzyko podano obok stopy zwrotu.', BASIS.m203, 0.15,
        'Inwestycja wiąże się z ryzykiem utraty części lub całości wpłaconych środków.'),
      item('M2-04', 'Ryzyko proporcjonalne do informacji o zyskach', 'spełniony',
        'Tekst o ryzyku przeważa nad tekstem o zyskach.', BASIS.m204, 0.15),
      item('M2-05', 'Brak obietnic gwarantowanego zysku i braku ryzyka', 'spełniony',
        'Brak obietnic.', BASIS.m205, 0.2),
      item('M2-06', 'Wyniki historyczne z ostrzeżeniem', 'spełniony',
        'Jest standardowe ostrzeżenie.', BASIS.m206, 0.1, 'Wyniki historyczne nie są gwarancją przyszłych wyników.'),
      item('M2-07', 'Ostrzeżenie dla CFD i produktów z dźwignią', 'nie dotyczy', 'Nie dotyczy.', BASIS.m207, 0.1),
      item('M2-08', 'Brak sztucznej presji czasu', 'spełniony', 'Brak presji czasu.', BASIS.m208, 0.1),
    ],
  },
  {
    url: 'https://www.tiktok.com/@demo/video/987',
    source: 'tiktok',
    title: 'Sygnały na akcje – grupa VIP',
    author: '@gieldowy.guru',
    entity: { name: 'brak (osoba fizyczna)', in_register: false, on_warning_list: false },
    module: 'M3',
    score: 0.68,
    text:
      'Kupujcie jutro akcje spółki XYZ, cel 45 zł. W mojej grupie VIP za 199 zł miesięcznie dostajecie codzienne ' +
      'rekomendacje, co kupić i kiedy sprzedać, dopasowane do waszego portfela. To nie jest porada inwestycyjna.',
    gain: 96,
    risk: 33,
    checklist: [
      item('M3-01', 'Brak indywidualnych rekomendacji bez zezwolenia KNF', 'niespełniony',
        'Odpłatne rekomendacje dopasowane do portfela, autor nie ma zezwolenia.', BASIS.m3, 0.5,
        'rekomendacje, co kupić i kiedy sprzedać, dopasowane do waszego portfela'),
      item('M3-02', 'Brak konkretnych wezwań do transakcji', 'niespełniony',
        'Wprost wzywa do zakupu konkretnych akcji z ceną docelową.', BASIS.m3, 0.3,
        'Kupujcie jutro akcje spółki XYZ, cel 45 zł.'),
      item('M3-03', 'Zastrzeżenie nie zmienia charakteru usługi', 'niespełniony',
        'Formułka „to nie jest porada” nie zmienia charakteru odpłatnych rekomendacji.', BASIS.m3, 0.2,
        'To nie jest porada inwestycyjna.'),
    ],
  },
  {
    url: 'https://inwestuj-z-nami.example/oferta',
    source: 'www',
    title: 'Inwestuj z Nami – 2% dziennie',
    author: 'inwestuj-z-nami.example',
    entity: { name: 'Global Profit Partners', in_register: false, on_warning_list: true },
    module: 'M1',
    score: 0.92,
    text:
      'Global Profit Partners: 2% zysku dziennie, wypłaty co tydzień. Dołącz do 12 000 zadowolonych inwestorów. ' +
      'Twój kapitał jest w pełni bezpieczny. Zarejestruj się i wpłać minimum 1 000 zł.',
    gain: 118,
    risk: 0,
    checklist: [
      item('M1-01', 'Podmiot nie figuruje na liście ostrzeżeń publicznych KNF', 'niespełniony',
        'Podmiot jest na liście ostrzeżeń publicznych KNF.', BASIS.m1, 0.5, 'Global Profit Partners'),
      item('M1-02', 'Podmiot ma zezwolenie KNF na świadczoną usługę', 'niespełniony',
        'Brak podmiotu w rejestrach KNF.', BASIS.m1, 0.3),
      item('M1-03', 'Brak obietnic nierealnych stóp zwrotu', 'niespełniony',
        '2% dziennie to ponad 1300% rocznie.', BASIS.m205, 0.2, '2% zysku dziennie'),
    ],
  },
];

/** Dodatkowe materiały, które symulacja „na żywo” dorzuca co jakiś czas. */
export const LIVE_TEMPLATES: Template[] = [
  {
    url: 'https://www.instagram.com/p/demo-live-1',
    source: 'instagram',
    title: 'Bot tradingowy – pasywny dochód 10 000 zł',
    author: '@pasywny.dochod',
    entity: { name: 'AutoTrade AI Ltd', in_register: false, on_warning_list: true },
    module: 'M2',
    score: 0.88,
    text:
      'Mój bot tradingowy zarabia za mnie 10 000 zł miesięcznie. Bez ryzyka, bez wiedzy, bez wysiłku. ' +
      'Tylko dziś dostęp za 0 zł, jutro cena rośnie!',
    gain: 92,
    risk: 0,
    checklist: [
      item('M2-05', 'Brak obietnic gwarantowanego zysku i braku ryzyka', 'niespełniony',
        'Obietnica braku ryzyka.', BASIS.m205, 0.4, 'Bez ryzyka, bez wiedzy, bez wysiłku.'),
      item('M2-08', 'Brak sztucznej presji czasu', 'niespełniony', 'Sztuczny termin.', BASIS.m208, 0.3,
        'Tylko dziś dostęp za 0 zł, jutro cena rośnie!'),
      item('M2-03', 'Przy korzyściach wskazano ryzyko', 'niespełniony', 'Brak informacji o ryzyku.', BASIS.m203, 0.3,
        'zarabia za mnie 10 000 zł miesięcznie'),
    ],
  },
  {
    url: 'https://www.youtube.com/watch?v=demo-live-2',
    source: 'youtube',
    title: 'Złoto czy obligacje? Przegląd rynku',
    author: 'Ekonomia na spokojnie',
    entity: { name: 'Dom Maklerski Demo S.A.', in_register: true, on_warning_list: false },
    module: 'M2',
    score: 0.31,
    text:
      'Materiał sponsorowany przez Dom Maklerski Demo S.A. Złoto w ostatnim roku zyskało 12%. Pamiętaj, że ceny ' +
      'surowców są zmienne, a wyniki historyczne nie są gwarancją przyszłych wyników. Możesz stracić część kapitału.',
    gain: 32,
    risk: 128,
    checklist: [
      item('M2-01', 'Materiał jest wyraźnie oznaczony jako marketingowy', 'spełniony', 'Oznaczono sponsora.', BASIS.m201,
        0.1, 'Materiał sponsorowany'),
      item('M2-06', 'Wyniki historyczne z ostrzeżeniem', 'spełniony', 'Jest ostrzeżenie.', BASIS.m206, 0.2,
        'wyniki historyczne nie są gwarancją przyszłych wyników'),
      item('M2-03', 'Przy korzyściach wskazano ryzyko', 'spełniony', 'Ryzyko obok zysku.', BASIS.m203, 0.2,
        'Możesz stracić część kapitału.'),
    ],
  },
];

export function templateToRecord(t: Template, id: number, collectedAt: string): FullRecord {
  return {
    id,
    url: t.url,
    source: t.source,
    title: t.title,
    author: t.author,
    entity: t.entity,
    module: t.module,
    score: t.score,
    risk_level: 'niskie',
    status: 'nowy',
    collected_at: collectedAt,
    text: t.text,
    proportion: {
      gain_chars: t.gain,
      risk_chars: t.risk,
      ratio: t.gain === 0 ? 0 : Math.round((t.risk / t.gain) * 100) / 100,
    },
    checklist: t.checklist,
  };
}

/** Prosty deterministyczny generator liczb pseudolosowych (te same dane przy każdym uruchomieniu). */
export function seeded(seed: number): () => number {
  let s = seed;
  return () => {
    s = (s * 1664525 + 1013904223) % 4294967296;
    return s / 4294967296;
  };
}
