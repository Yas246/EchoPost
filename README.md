# **EchoPost**

### **Publiez sur Twitter/X et LinkedIn, avec ou sans l'aide de l'IA.**

EchoPost est un outil de publication sociale qui vous permet de gérer et de diffuser rapidement votre contenu sur Twitter/X et LinkedIn. Il offre la flexibilité de rédiger vos publications manuellement ou de les générer automatiquement grâce à l'intelligence artificielle (IA) basée sur Gemini.

-----

## **Fonctionnalités**

  * **Modes de publication :** Choisissez entre le mode **Manuel** (vous rédigez le contenu) et le mode **IA** (Gemini génère le texte pour vous).
  * **Génération de contenu :** L'IA peut créer des posts à partir d'une simple idée ou d'un lien que vous fournissez.
  * **Publication multi-plateforme :** Publiez simultanément sur Twitter/X et LinkedIn.
  * **Gestion des médias :**
      * **Twitter/X :** Supporte jusqu'à 4 images ou 1 vidéo (MP4). Le texte est limité à 280 caractères, avec l'URL ajoutée automatiquement.
      * **LinkedIn :** Supporte jusqu'à 9 images ou 1 vidéo (MP4). Le texte peut atteindre environ 3000 caractères.
  * **Interface utilisateur (UI) :** Une interface propre et réactive vous permet de rédiger, d'ajouter des fichiers et de publier facilement. Un panneau de logs repliable est disponible pour suivre l'état de chaque publication.

-----

## **Technologie**

  * **Backend :** FastAPI
  * **Frontend :** Astro (Tailwind)
  * **Base de données :** SQLite pour les journaux de publication
  * **Génération de contenu :** Gemini API

-----

## **Prérequis**

  * Python 3.10+
  * Node 18+

-----

## **Démarrage rapide (Windows)**

Pour lancer l'application, suivez ces étapes depuis votre ligne de commande :

```sh
# 1. Configuration de l'environnement Python
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. Configuration des variables d'environnement
copy .env.example .env
Modifiez le fichier .env avec vos clés API.

# 3. Lancement du backend
uvicorn app:app --reload --port 8000

# 4. Dans un nouveau terminal, lancez le frontend
cd web
npm install
npm run dev
```

L'interface utilisateur sera accessible sur votre navigateur à l'adresse suivante : `http://localhost:4321`.

-----

## **Configuration (.env)**

Modifiez le fichier `.env` pour y inclure vos clés d'accès aux services.

```env
# Clé Gemini (optionnelle pour la génération IA)
GEMINI_API_KEY=

# Clés Twitter/X
TWITTER_API_KEY=
TWITTER_API_SECRET=
TWITTER_ACCESS_TOKEN=
TWITTER_ACCESS_TOKEN_SECRET=

# Clé LinkedIn
LINKEDIN_ACCESS_TOKEN=
# URN de page LinkedIn (optionnel, pour publier au nom d'une page)
LINKEDIN_ORG_URN=urn:li:organization:123456
```

-----

## **Utilisation de l'API (exemples)**

Vous pouvez également interagir avec le backend directement via son API.

#### **Générer un post avec l'IA**

```bash
curl -X POST http://127.0.0.1:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"idea":"Lancement produit","url":"https://exemple.com"}'
```

#### **Publier un post sur LinkedIn (texte simple)**

```bash
curl -X POST http://127.0.0.1:8000/publish \
  -F "platforms=linkedin" \
  -F "linkedin_content=Hello LinkedIn!"
```

-----

## **Notes**

  * Les fichiers que vous uploadez sont stockés temporairement et sont **automatiquement supprimés** après une publication réussie pour des raisons de sécurité et de performance.
  * Les limites réelles de publication (taille des médias, durée des vidéos) peuvent varier en fonction de l'état de votre compte sur chaque plateforme.
