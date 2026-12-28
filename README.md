### Sporten website repo
[<img alt="Deployed with FTP Deploy Action" src="https://img.shields.io/badge/Deployed With-FTP DEPLOY ACTION-%3CCOLOR%3E?style=for-the-badge&color=0077b6">](https://github.com/SamKirkland/FTP-Deploy-Action)

Marketingsite van [sporten.app](https://sporten.app), gebouwd met [Astro](https://astro.build).

```bash
npm install     # eenmalig
npm run dev     # ontwikkelserver op http://localhost:4321
npm run build   # statische output naar dist/
npm run preview # de gebouwde site lokaal bekijken
```

- Pagina's staan in `src/pages/`, de gedeelde schil (head, nav, footer) in
  `src/layouts/Basis.astro`, herbruikbare blokken in `src/components/`.
- Geen client-side JavaScript: menu, login-keuze en FAQ werken met CSS en
  `<details>`. Dark mode volgt de systeemvoorkeur.
- Ontwerp en definitieve teksten: `design/CONTENT.md` (variant "01 Baan" uit
  `design/mockups/`).
- Deploy: elke push op `main` bouwt de site en synct `dist/` via FTPS naar
  productie (`.github/workflows/main.yml`). Feature-branches deployen niet.

#### Kennisbank

Een artikel is een regel in `src/data/kennisbank.ts` (titel, beschrijving, datums) plus een
bestand `src/pages/kennisbank/<slug>.astro` met de tekst in `src/layouts/Artikel.astro`. Het
overzicht, het kruimelpad en de gestructureerde gegevens volgen daaruit. Een deelafbeelding
krijgt het via `design/og/paginas.json`. Wijzig je de tekst, zet dan `gewijzigd` op vandaag.
De bedragen in `vrijwilligersvergoeding` en `triathlonvereniging-en-ntb` veranderen elk jaar:
controleer ze in december bij de Belastingdienst en de NTB. De twee Word-bestanden bij de
kascommissie komen uit `design/kascommissie/maak-word.py`.

#### Zoekmachines

Na elke deploy meldt `bin/indexnow.mjs` de gewijzigde pagina's bij IndexNow (Bing en andere;
Google doet niet mee en leest de sitemap). De sleutel is `public/<32 tekens>.txt` en is niet
geheim. Bekijken wat er gemeld zou worden: `node bin/indexnow.mjs <vorige-commit> --droog`.

#### Juridische pagina's

De vier juridische pagina's — `verwerkersovereenkomst.md`, `subverwerkers.md`,
`voorwaarden.md` en `privacy.md` in `src/pages/` — zijn Markdown in plaats van Astro,
omdat diezelfde tekst twee kanten op moet: naar de website (via
`src/layouts/Juridisch.astro`) én naar de pdf die een vereniging krijgt toegestuurd.
Eén bron, dus de gepubliceerde en de verstuurde versie kunnen niet uit elkaar lopen —
pas de tekst dus in de Markdown aan en nergens anders. Elk van de vier draagt een
`versie` en een `datum` in de frontmatter en een tabel "Overzicht van wijzigingen"
onderaan.

Let op één ding in die frontmatter: **quote `titel` en `beschrijving`**. Een dubbele punt
gevolgd door een spatie breekt YAML, en een waarde die met `|` begint wordt een
block scalar — de build faalt dan op `bad indentation of a mapping entry`.

De pdf's in `public/documenten/` worden met chromium van de gebouwde pagina's gedrukt,
door `bin/maak-pdf.mjs`:

```bash
npm run build
npx astro preview --port 4399     # in een tweede terminal
npm run pdf
```

Dat script bestaat omdat `npx playwright pdf` geen marges en geen paginanummers kent.
Marges zouden nog met `@page` in de CSS kunnen, maar Chromium ondersteunt geen
CSS-paginanummers (de margin-boxen uit Paged Media) — en zonder paginanummer kun je in
een overeenkomst niet naar een bladzijde verwijzen. Vandaar `playwright` als
devDependency; beide workflows zetten `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`, want CI
drukt geen pdf's. Op een verse machine haal je de browser op met
`npx playwright install chromium`.

Papierformaat, marges en de voettekst (`Sporten.app — <naam>, versie <n>` links,
`Pagina x van y` rechts) staan in dat script. De rest van de opmaak staat in het
`@media print`-blok in `global.css`, dat **onderaan het bestand moet blijven staan**:
het overschrijft basisregels met dezelfde specificiteit, dus hogerop verliest het — dat
kostte twee rondes waarin de tabeltekst grijs bleef en de kolommen scheef stonden.

Wat dat blok doet: de navigatie, de voettekst en de downloadknop vallen weg; er komt een
merkregel (`.merk`) bovenaan die op het scherm juist verborgen is, want daar doet de nav
dat al; de versieregel blijft staan; tabelkoppen lopen mee over een paginagrens
(`thead{display:table-header-group}`); en de subverwerkerslijst krijgt vaste
kolombreedtes, want anders geeft Chromium de laatste kolom twee keer zoveel ruimte als
de eerste. Die tabel is met `:has(th:nth-child(4))` gekozen: hij is de enige met vier
kolommen. Lange woorden breken daar met een koppelteken af (`hyphens: auto`, de pagina
staat op `lang="nl"`) en niet met `overflow-wrap`, dat midden in een woord knipt.

De verwerkersovereenkomst en de voorwaarden (de twee documenten waar een vereniging bij de
registratie mee akkoord gaat) krijgen naast `<naam>.pdf` (altijd de actuele versie; die links
bestaan al) ook `<naam>-v<versie>.pdf`: een vaste link per versie, waarvan de API de sha256
bij elk akkoord vastlegt. **Zo'n `-v<n>.pdf` wordt nooit overschreven en nooit verwijderd**:
wie een eerdere versie heeft aanvaard, moet precies die kunnen terugvinden
(verwerkersovereenkomst art. 12 lid 5). Bestaat hij al met dezelfde inhoud (het tijdstip van
drukken telt niet mee), dan slaat het script hem stil over; wijkt de inhoud af, dan blijft hij
staan, meldt het script "hoog de versie op" en eindigt het met exitcode 1. Zonder versieregel
in zo'n document stopt het script. Hoog je de versie op, dan ontstaat bij de volgende
`npm run pdf` vanzelf een nieuw bestand naast de oude.

**Wijzig je de tekst, druk de pdf dan opnieuw** — hij staat in git en volgt niet
vanzelf. De versie staat in beide, dus een verschil is zichtbaar.

De subverwerkerslijst staat bewust apart van de overeenkomst: die verandert vaker, en
artikel 7 verwijst ernaar zodat een nieuwe subverwerker geen nieuw akkoord vraagt.
Wijzig je de lijst, hoog dan de versie in de frontmatter op en zet een regel in de
tabel "Overzicht van wijzigingen". Hele getallen, geen minor-versies: dit is een
document en geen bibliotheek. De namen van subverwerkers staan alleen op die pagina —
de privacyverklaring verwijst ernaar en herhaalt ze niet.

Alles staat in één tabel zonder statuskolom: er is geen onderscheid tussen "in gebruik" en
"aangekondigd". Staat een partij op de lijst, dan mag zij worden ingeschakeld — ook als dat
pas bij een storing gebeurt. Wat zo'n partij doet, hoort dus in de kolom **Waarvoor**
("uitwijk wanneer onze eigen apparatuur uitvalt"), niet in een extra kolom. Zet een
uitwijkpartij vóóraf op de lijst: tijdens de storing is de meldingstermijn van 30 dagen niet
meer te halen.
