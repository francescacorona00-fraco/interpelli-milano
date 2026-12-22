// Indirizzo proprio per la bacheca: https://interpelli-milano.pages.dev
// La bacheca vera continua a essere creata ogni mattina dal giro automatico su GitHub
// (GitHub Pages). Questo piccolo programma su Cloudflare la va a prendere lì e la mostra
// col nuovo indirizzo, così è sempre aggiornata senza chiavi né passaggi in più.
const ORIGINE = "https://francescacorona00-fraco.github.io/interpelli-milano";

export default {
  async fetch(richiesta) {
    const url = new URL(richiesta.url);
    const risposta = await fetch(ORIGINE + url.pathname + url.search, {
      headers: { "User-Agent": "interpelli-milano.pages.dev" },
      cf: { cacheTtl: 300, cacheEverything: true },   // tiene una copia per 5 minuti
    });
    const intestazioni = new Headers(risposta.headers);
    intestazioni.delete("x-github-request-id");
    return new Response(risposta.body, { status: risposta.status, headers: intestazioni });
  },
};
