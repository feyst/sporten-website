// @ts-check
import { defineConfig } from 'astro/config';

// Statische site voor sporten.app; de output (dist/) gaat via FTPS naar productie.
// PR-previews bouwen met PREVIEW_BASE (subpad op GitHub Pages); productie draait op /.
export default defineConfig({
  site: 'https://sporten.app',
  base: process.env.PREVIEW_BASE ?? '/',
  // Productie (Apache) stuurt /prijzen door naar /prijzen/; canonical en sitemap
  // gebruiken de slash, dus de interne links ook — anders is elke klik een 301.
  trailingSlash: 'always',
  // Astro 7 zet dit standaard op 'jsx', en dat haalt de spatie weg tussen tekst
  // en een inline element op een nieuwe regel: "Wie in je<a>ledenadministratie</a>".
  // true is het gedrag van Astro 5 en 6.
  compressHTML: true,
  build: {
    // De volledige CSS is ~10 KB: inline scheelt een render-blokkerende request
    // en de site heeft geen tweede pagina-bezoek dat van caching zou profiteren.
    inlineStylesheets: 'always',
  },
});
