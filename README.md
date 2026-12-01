# Pronosticuri Fotbal

## Structură
- `app/` – aplicația (PWA instalabilă): index.html, manifest.json, sw.js, data.json
- `server/update.py` – aduce meciurile + probabilitățile (API-Football) și generează analize (Claude)
- `.github/workflows/daily.yml` – rulează update.py în fiecare zi la 06:00 UTC

## Pași
1. Cont gratuit pe https://www.api-football.com → copiezi cheia.
2. Cheie API Claude de pe console.anthropic.com (opțional, pentru analize).
3. Încarci folderul pe un repo GitHub. La Settings → Secrets adaugi `APIFOOTBALL_KEY` și `ANTHROPIC_API_KEY`.
4. Settings → Pages → publici folderul `app/` (sau folosești Netlify / Cloudflare Pages). Primești un link https.
5. Actions → „Actualizare zilnică” → Run workflow (prima rulare manuală).
6. Pe telefon: deschizi link-ul în Chrome → ⋮ → „Instalează aplicația”.

## Google Play (opțional)
Împachetezi link-ul PWA cu Bubblewrap sau PWABuilder.com → AAB → încarci în Play Console (25 USD o dată).
Atenție la politica Google pentru conținut legat de pariuri și la reglementările ONJN.

## Test local
`cd app && python3 -m http.server 8000` → http://localhost:8000
