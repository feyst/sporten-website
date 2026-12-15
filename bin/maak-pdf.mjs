// Drukt de juridische pagina's naar pdf in public/documenten/.
//
// De pdf's staan in git en volgen niet vanzelf: wijzig je een van de Markdown-
// bestanden, draai dit dan opnieuw. Zie de README.
//
//   npm run build
//   npx astro preview --port 4399     # in een tweede terminal
//   npm run pdf
//
// Waarom een script en niet `npx playwright pdf`: die CLI kent geen marges en geen
// paginanummers. Marges zouden nog met `@page` in de CSS kunnen, maar Chromium
// ondersteunt geen CSS-paginanummers (de margin-boxen uit Paged Media), en zonder
// paginanummer kun je in een overeenkomst niet naar een bladzijde verwijzen.

import { copyFile, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { chromium } from 'playwright';

const BASIS = process.env.PDF_BASIS ?? 'http://localhost:4399';

// `perVersie`: de documenten waar een vereniging bij de registratie mee akkoord gaat. De API
// legt per akkoord versie en sha256 vast en linkt naar `<pad>-v<versie>.pdf`; dat bestand mag
// dus na de eerste keer nooit meer veranderen.
const documenten = [
  { pad: 'verwerkersovereenkomst', naam: 'Verwerkersovereenkomst', perVersie: true },
  { pad: 'subverwerkers', naam: 'Subverwerkers' },
  { pad: 'voorwaarden', naam: 'Gebruiksvoorwaarden', perVersie: true },
  { pad: 'privacy', naam: 'Privacyverklaring' },
];

// Chromium rendert deze sjablonen los van de pagina: geen stylesheet, en zonder
// expliciete font-size krijg je 8px. De klassen pageNumber en totalPages vult
// Chromium zelf in.
const voettekst = (links) => `
  <div style="width:100%;margin:0 20mm;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;
              font-size:8pt;color:#777;display:flex;justify-content:space-between;">
    <span>${links}</span>
    <span>Pagina <span class="pageNumber"></span> van <span class="totalPages"></span></span>
  </div>`;

// Chromium zet het tijdstip van drukken in de pdf (CreationDate/ModDate), dus twee drukken van
// dezelfde tekst verschillen altijd in die bytes. Voor "is de inhoud veranderd?" tellen ze niet.
const zonderTijdstip = (bytes) =>
  bytes.toString('latin1').replace(/\/(CreationDate|ModDate) \(D:[^)]*\)/g, '/$1 ()');

const browser = await chromium.launch();
let fouten = 0;
const page = await browser.newPage();

for (const { pad, naam, perVersie = false } of documenten) {
  const url = `${BASIS}/${pad}/`;
  const antwoord = await page.goto(url, { waitUntil: 'networkidle' });
  if (!antwoord?.ok()) {
    throw new Error(`${url} gaf ${antwoord?.status()} — draait de preview-server?`);
  }

  // "Versie 4 — 28 augustus 2026." → "versie 4"
  const versieregel = await page.$eval('.versie', (el) => el.textContent.trim());
  const versie = versieregel.match(/Versie\s+(\S+)/i)?.[1];
  if (perVersie && !versie) {
    throw new Error(`${url}: geen versie gevonden in "${versieregel}" — zonder versie geen ${pad}-v<versie>.pdf`);
  }

  await page.pdf({
    path: `public/documenten/${pad}.pdf`,
    format: 'A4',
    printBackground: true,
    displayHeaderFooter: true,
    headerTemplate: '<div></div>',
    footerTemplate: voettekst(`Sporten.app — ${naam}, versie ${versie ?? '?'}`),
    margin: { top: '18mm', bottom: '20mm', left: '20mm', right: '20mm' },
  });
  if (!perVersie) {
    console.log(`${pad}.pdf — versie ${versie ?? '?'}`);
    continue;
  }

  // Daarnaast een vaste kopie per versie. Die wordt nooit overschreven: een vereniging heeft
  // precies díe bytes aanvaard (de API bewaart de sha256), en wie een eerdere versie heeft
  // aanvaard moet die kunnen terugvinden (verwerkersovereenkomst art. 12 lid 5).
  const actueel = `public/documenten/${pad}.pdf`;
  const vast = `public/documenten/${pad}-v${versie}.pdf`;
  if (!existsSync(vast)) {
    await copyFile(actueel, vast);
    console.log(`${pad}.pdf en ${pad}-v${versie}.pdf — versie ${versie} (nieuw)`);
  } else if (zonderTijdstip(await readFile(vast)) === zonderTijdstip(await readFile(actueel))) {
    // Zelfde inhoud: de vaste kopie bestaat al en blijft stil staan.
    console.log(`${pad}.pdf — versie ${versie}`);
  } else {
    console.error(
      `!! ${pad}: de inhoud wijkt af van ${pad}-v${versie}.pdf, dat blijft zoals het is. ` +
        `Is de tekst veranderd? Hoog dan de versie op (versie/datum in de frontmatter) en draai dit opnieuw. ` +
        `Is alleen de tekst gelijk gebleven, dan komt het verschil van een andere Chromium-versie of andere lettertypes.`,
    );
    fouten++;
  }
}

await browser.close();
if (fouten > 0) process.exitCode = 1;
