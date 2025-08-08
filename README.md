# EchoPost

Publiez rapidement sur Twitter/X et LinkedIn, avec ou sans IA.

## Aperçu

- Backend FastAPI, UI Astro (Tailwind)
- Génération de contenu (Gemini) avec lien optionnel pris en compte pour Twitter (≤ 280)
- Publication multi-plateforme avec médias
- Journaux en SQLite et panneau de logs repliable dans l’UI

## Fonctionnalités

- Modes: Manuel ou IA (segmented control)
- Twitter/X:
  - Texte ≤ 280 (l’URL optionnelle est ajoutée à la fin et prise en compte)
  - Médias: images ≤ 4 ou 1 vidéo MP4 (limites usuelles ~120s pour comptes non‑premium)
- LinkedIn:
  - Texte (jusqu’à ~3000 caractères)
  - Médias: images ≤ 9 ou 1 vidéo MP4 (upload natif via Assets + UGC Posts)
- Sélection de fichiers: avertissements par plateforme (non bloquants)

## Prérequis

- Python 3.10+
- Node 18+

## Démarrage rapide (Windows PowerShell)

```powershell
cd "C:\Users\Administrator\Desktop\Nouveau dossier (4)\echopost"

python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
# Éditez .env (voir Config)

uvicorn app:app --reload --port 8000

cd web
npm install
npm run dev
```

- UI: http://localhost:4321 (proxy → API 8000)

## Configuration (.env)

```env
# Optionnel
GEMINI_API_KEY=

# Twitter/X (user context)
TWITTER_API_KEY=
TWITTER_API_SECRET=
TWITTER_ACCESS_TOKEN=
TWITTER_ACCESS_TOKEN_SECRET=

# LinkedIn
LINKEDIN_ACCESS_TOKEN=
# Optionnel (publier au nom d’une page)
LINKEDIN_ORG_URN=urn:li:organization:123456
```

### Obtenir un access token LinkedIn (résumé)

1. Dans LinkedIn Developers → Products: ajoute "Share on LinkedIn" (w_member_social) et "Sign In with LinkedIn using OpenID Connect" (openid).
2. Authorized redirect URLs: `http://localhost:4321/callback`
3. Ouvre:  
   `https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=CLIENT_ID&redirect_uri=http%3A%2F%2Flocalhost%3A4321%2Fcallback&scope=w_member_social%20openid`
4. Échange le code via `accessToken` et place `LINKEDIN_ACCESS_TOKEN` dans `.env`.

## Utilisation

- Depuis l’UI: rédige les deux posts, ajoute un lien (optionnel pour Twitter), sélectionne les plateformes et les fichiers, clique Publier.
- Panneau "Détails de la publication (logs)": replié par défaut, ouvre‑le si besoin.

API minimale

```bash
# Générer (IA)
curl -X POST http://127.0.0.1:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"idea":"Lancement produit","url":"https://exemple.com"}'

# Publier (LinkedIn texte)
curl -X POST http://127.0.0.1:8000/publish \
  -F "platforms=linkedin" \
  -F "linkedin_content=Hello LinkedIn!"
```

## Notes

- Les fichiers uploadés sont stockés brièvement sous `static/uploads/` puis supprimés automatiquement après une publication réussie.
- Les limites réelles côté plateformes peuvent varier selon le niveau d’accès des comptes.
