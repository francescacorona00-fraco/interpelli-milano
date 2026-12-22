#!/bin/zsh
# Rimette online l'indirizzo https://interpelli-milano.pages.dev (Cloudflare Pages).
# Serve solo se si cambia cloudflare/_worker.js: la bacheca si aggiorna da sola ogni mattina.
set -e
export WRANGLER_SEND_METRICS=false WRANGLER_HIDE_BANNER=true
[ -d "$HOME/.local/node/bin" ] && export PATH="$HOME/.local/node/bin:$PATH"
cd "${0:A:h}"
WRANGLER="$HOME/.local/wrangler/node_modules/.bin/wrangler"
[ -x "$WRANGLER" ] || WRANGLER="npx --yes wrangler"
${=WRANGLER} pages deploy cloudflare --project-name interpelli-milano --branch main --commit-dirty=true
