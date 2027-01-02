// De artikelen in de kennisbank, op één plek: het overzicht (/kennisbank/), de kop en de
// gestructureerde gegevens van elk artikel (layouts/Artikel.astro) en "Lees ook" lezen hieruit.
// De volgorde hier is de volgorde in het overzicht.

export interface Artikel {
  slug: string;
  // <title> en meta description
  titel: string;
  beschrijving: string;
  // De h1, en de tekst op het kaartje in het overzicht
  kop: string;
  kort: string;
  // Korte naam voor het kruimelpad
  kruimel: string;
  gepubliceerd: string;
  gewijzigd: string;
}

export const artikelen: Artikel[] = [
  {
    slug: 'ledenadministratie-bijhouden',
    titel: 'Ledenadministratie bijhouden: wat, wie en hoe lang | Sporten.app',
    beschrijving:
      'Ledenadministratie van je vereniging bijhouden: welke gegevens je vastlegt, wie ze mag zien, hoe lang je ze bewaart en wat je doet als een lid opzegt.',
    kop: 'Ledenadministratie bijhouden: wat leg je vast en hoe lang bewaar je het?',
    kort: 'Welke gegevens je nodig hebt, wie erbij mag, wat je elk jaar naloopt en wat je weggooit als iemand stopt.',
    kruimel: 'Ledenadministratie bijhouden',
    gepubliceerd: '2027-01-02',
    gewijzigd: '2027-01-02',
  },
  {
    slug: 'ledenadministratie-excel',
    titel: 'Ledenadministratie in Excel: gratis ledenlijst | Sporten.app',
    beschrijving:
      'Ledenadministratie in Excel voor je vereniging: download een gratis ledenlijst en lees welke kolommen je nodig hebt, wat er niet in hoort en wanneer Excel knelt.',
    kop: 'Ledenadministratie in Excel, met gratis ledenlijst',
    kort: 'Een ledenlijst om te downloaden, welke kolommen je nodig hebt en wanneer een spreadsheet niet meer genoeg is.',
    kruimel: 'Ledenadministratie in Excel',
    gepubliceerd: '2027-01-02',
    gewijzigd: '2027-01-02',
  },
  {
    slug: 'vrijwilligersvergoeding',
    titel: 'Vrijwilligersvergoeding 2027: bedragen en regels | Sporten.app',
    beschrijving:
      'De vrijwilligersvergoeding in 2027: maximaal € 5,90 per uur, € 220 per maand en € 2.200 per jaar. Met de regels en rekenvoorbeelden voor je sportvereniging.',
    kop: 'Vrijwilligersvergoeding 2027: bedragen, regels en rekenvoorbeelden',
    kort: 'Wat je een trainer of andere vrijwilliger mag betalen, wat meetelt en wat er gebeurt als je erboven komt.',
    kruimel: 'Vrijwilligersvergoeding',
    gepubliceerd: '2027-01-01',
    gewijzigd: '2027-01-01',
  },
  {
    slug: 'contributie-innen',
    titel: 'Contributie innen: zo pak je het aan | Sporten.app',
    beschrijving:
      'Contributie innen voor je vereniging in zes stappen: het bedrag vaststellen, de ledenlijst nalopen, factureren, herinneren en wat je doet als een lid niet betaalt.',
    kop: 'Contributie innen: zo pak je het aan',
    kort: 'Van het besluit in de ledenvergadering tot het lid dat na twee herinneringen nog niet heeft betaald.',
    kruimel: 'Contributie innen',
    gepubliceerd: '2027-01-01',
    gewijzigd: '2027-01-01',
  },
  {
    slug: 'automatische-incasso',
    titel: 'Automatische incasso voor je vereniging regelen | Sporten.app',
    beschrijving:
      'Automatische incasso voor je vereniging: incassocontract, incassant-ID, wat er in de machtiging staat, de vooraankondiging en wat je doet bij een terugboeking.',
    kop: 'Automatische incasso voor je vereniging regelen',
    kort: 'Het contract met de bank, de machtiging van je leden, de termijnen en de terugboekingen.',
    kruimel: 'Automatische incasso',
    gepubliceerd: '2027-01-01',
    gewijzigd: '2027-01-01',
  },
  {
    slug: 'kascommissie',
    titel: 'Kascommissie vereniging: wat controleer je? | Sporten.app',
    beschrijving:
      'Wat doet een kascommissie en wat controleer je? Met een checklist en een voorbeeldverslag in Word, en de planning vóór de ledenvergadering.',
    kop: 'Kascommissie: zo controleer je de boeken van je vereniging',
    kort: 'Wat je controleert en wat je opschrijft, met een checklist en een voorbeeldverslag in Word.',
    kruimel: 'Kascommissie',
    gepubliceerd: '2026-10-24',
    gewijzigd: '2027-01-01',
  },
  {
    slug: 'triathlonvereniging-en-ntb',
    titel: 'Leden aan- en afmelden bij de NTB: data en kosten | Sporten.app',
    beschrijving:
      'Leden van je triathlonvereniging aan- en afmelden bij de NTB: het NTB ID, proefleden, de tarieven van 2027 en waarom 15 december de belangrijkste datum is.',
    kop: 'Leden van je triathlonvereniging aan- en afmelden bij de NTB',
    kort: 'De data, de tarieven van 2027 en het NTB ID, voor de secretaris van een triathlonclub.',
    kruimel: 'Triathlonvereniging en NTB',
    gepubliceerd: '2027-01-01',
    gewijzigd: '2027-01-01',
  },
  {
    slug: 'overstappen-van-sportlink',
    titel: 'Overstappen van Sportlink: wat kan wel en niet? | Sporten.app',
    beschrijving:
      'Een alternatief voor Sportlink Club zoeken? Vraag eerst wat je sportbond voorschrijft. Wat je kunt vervangen, wat in Sportlink blijft en hoe je overstapt.',
    kop: 'Overstappen van Sportlink: wat kan wel en wat niet?',
    kort: 'Waarom je eerst bij je bond navraagt wat moet, en hoe je daarna je ledenlijst en boekhouding overzet.',
    kruimel: 'Overstappen van Sportlink',
    gepubliceerd: '2027-01-01',
    gewijzigd: '2027-01-01',
  },
];

export const artikel = (slug: string): Artikel => {
  const gevonden = artikelen.find((a) => a.slug === slug);
  if (!gevonden) throw new Error(`Geen artikel "${slug}" in src/data/kennisbank.ts`);
  return gevonden;
};
