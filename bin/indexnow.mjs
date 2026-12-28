// Meldt gewijzigde pagina's bij IndexNow, zodat Bing (en wie verder meedoet) niet weken wacht
// tot het zelf langskomt. Google doet niet mee en leest de sitemap.
//
//     node bin/indexnow.mjs [vorige-commit] [--droog]
//
// Leest dist/sitemap.xml, dus eerst bouwen. Met een vorige commit gaan alleen de pagina's mee
// waarvan het bestand sindsdien is gewijzigd (volledige hash; `git rev-parse HEAD~1`). Is er iets gewijzigd dat op elke pagina staat
// (layout, component, data, stijl), of is de vorige commit onbekend, dan gaan ze allemaal.
// De lijst met artikelen raakt alleen de kennisbank. Verwijderde pagina's gaan niet mee.
//
// De sleutel is niet geheim: hij staat als public/<sleutel>.txt op de site en bewijst alleen
// dat wie de melding doet ook bestanden op sporten.app kan zetten.
import { execFileSync } from 'node:child_process';
import { readdirSync, readFileSync } from 'node:fs';

const site = 'https://sporten.app';
const args = process.argv.slice(2);
const droog = args.includes('--droog');
const vorige = args.find((a) => !a.startsWith('--')) ?? '';

const sleutelbestand = readdirSync('public').find((n) => /^[0-9a-f]{32}\.txt$/.test(n));
if (!sleutelbestand) throw new Error('Geen sleutelbestand public/<32 hextekens>.txt gevonden');
const key = sleutelbestand.replace('.txt', '');

const alle = [...readFileSync('dist/sitemap.xml', 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);

// null: niet te bepalen. Een nieuwe branch of een geforceerde push geeft een commit die er niet is.
function gewijzigdeBestanden() {
  if (!/^[0-9a-f]{40}$/.test(vorige) || /^0+$/.test(vorige)) return null;
  try {
    return execFileSync('git', ['diff', '--name-only', vorige, 'HEAD', '--', 'src'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })
      .split('\n')
      .filter(Boolean);
  } catch {
    return null;
  }
}

const bestanden = gewijzigdeBestanden();
const artikellijst = 'src/data/kennisbank.ts';
const opElkePagina = bestanden === null || bestanden.some((b) => !b.startsWith('src/pages/') && b !== artikellijst);
const heleKennisbank = bestanden?.includes(artikellijst) ?? false;
const paden = (bestanden ?? []).map((b) => {
  const zonder = b.replace(/^src\/pages\//, '').replace(/\.(astro|md)$/, '').replace(/(^|\/)index$/, '');
  return zonder === '' ? `${site}/` : `${site}/${zonder}/`;
});
const urlList = opElkePagina ? alle : alle.filter((u) => paden.includes(u) || (heleKennisbank && u.startsWith(`${site}/kennisbank/`)));

if (urlList.length === 0) {
  console.log('Geen gewijzigde pagina\'s, niets te melden.');
  process.exit(0);
}
console.log(`${urlList.length} pagina('s):\n${urlList.join('\n')}`);
if (droog) process.exit(0);

const antwoord = await fetch('https://api.indexnow.org/indexnow', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify({ host: new URL(site).host, key, keyLocation: `${site}/${key}.txt`, urlList }),
  signal: AbortSignal.timeout(30_000),
});
// 200: aangenomen; 202: aangenomen, sleutel wordt nog gecontroleerd.
console.log(`IndexNow antwoordt ${antwoord.status}`);
if (!antwoord.ok) {
  console.error(await antwoord.text());
  process.exit(1);
}
