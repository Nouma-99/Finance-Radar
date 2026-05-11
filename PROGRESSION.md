# PROGRESSION — Finance Radar

Suivi des modifications, bugs corriges et idees du projet.

---

## Modifications appliquees

### [2026-05-02] Setup initial
- Creation de `scripts/fetch_data.py` : collecte Yahoo Finance (actions, ETF, crypto, macro)
- Creation de `server.py` : serveur HTTP port 8080 + lancement auto du script
- Creation de `index.html` : dashboard avec sparklines et graphiques Chart.js
- Watchlist : AAPL, MSFT, NVDA, TSLA, AMZN / SPY, QQQ, IWDA.AS, CW8.PA / BTC-USD, ETH-USD
- Indicateurs macro : VIX, Taux 5 ans, Taux 10 ans, EUR/USD, Or, Petrole WTI, Brent, Dollar Index

### [2026-05-02] BUG #1 corrige — Hauteur infinie du grand graphique
- Symptome : canvas `#main-chart` calculait ~115 000px de hauteur au lieu de 280px
- Cause : Chart.js `responsive + maintainAspectRatio: false` se basait sur le parent sans hauteur fixe
- Fix : wrapper le canvas dans `<div class="chart-wrapper">` avec `position: relative; height: 280px`

---

## Bugs connus (a corriger)

### ~~BUG #2 — Sparklines floues / pixelisees~~ [P1] CORRIGE [2026-05-02]
- Canvas interne 57x54px alors que le container CSS fait 153x48px
- devicePixelRatio anormal (0.375) — canvas initialise avant que la carte soit visible
- Fix : `devicePixelRatio: window.devicePixelRatio || 2` dans les options Chart.js
- Fix : `requestAnimationFrame(() => drawSparkline(...))` pour attendre le layout

### ~~BUG #3 — 58 instances Chart.js pour 19 assets~~ [P0] CORRIGE [2026-05-02]
- Graphiques recreees sans `destroy()` des precedents → fuites memoire + conflits
- Fix : `Chart.getChart(canvas)` avant chaque `new Chart()` dans `drawSparkline`

---

## Idees et ameliorations

### ~~UX #4 — Graphique comparatif macro + actif~~ [P2] CORRIGE [2026-05-02]
- Dropdown "Comparer avec" dans le panneau graphique
- Double axe Y : actif (gauche, couleur originale) vs macro (droite, orange pointille)
- Le select se met a jour sans re-cliquer la carte
- Selection preservee au rechargement automatique des donnees (60s)

### ~~UX #5 — Vraies dates sur l'axe X~~ [P2] CORRIGE [2026-05-02]
- Labels J-21... remplaces par des dates reelles (02/05, 01/05...)
- Fonction `historyDates(count)` calcule en remontant N jours depuis `generated_at`
- Applique aux deux modes : simple et comparatif

### ~~UX #6 — Score macro synthetique Risk-ON / Risk-OFF~~ [P3] CORRIGE [2026-05-02]
- Barre collante sous le header : badge RISK-ON / NEUTRE / RISK-OFF + pills VIX / 10 ans / DXY / Or
- Score calcule : VIX (+/-2), DXY change (+/-1), TNX change (+/-1)
  - score >= 2 = RISK-ON (vert), score <= -1 = RISK-OFF (rouge), sinon NEUTRE (jaune)

### ~~UX #7 — Cartes trop etroites sur grand ecran~~ [P3] CORRIGE [2026-05-02]
- `minmax(190px, 1fr)` → `minmax(220px, 1fr)`

### IDEA — Section correlations macro → marches [P3]
- Ajouter une zone "Correlations du jour" avec des badges : ex. "Taux 10 ans ▲ → Tech ▼"
- Sur chaque carte action, afficher l'indicateur macro le plus correle

### ~~FEATURE — Indices boursiers (CAC 40, DOW, NASDAQ, DAX)~~ AJOUTE [2026-05-02]
- Nouvelle categorie `indices` dans WATCHLIST de `fetch_data.py`
- Tickers : ^FCHI (CAC 40), ^DJI (Dow Jones), ^IXIC (NASDAQ), ^GDAXI (DAX)
- Noms lisibles via `INDICES_NAMES` injectes dans le JSON
- Section "Indices" ajoutee dans le dashboard entre Macro et Actions

### ~~FEATURE — Palmares top hausses / baisses~~ AJOUTE [2026-05-02]
- Section en haut de page : top 3 hausses et top 3 baisses du jour
- Calcule sur toutes les categories : indices + actions + ETF + crypto
- Fonction `buildPalmares(data)` dans index.html

### FEATURE — Fil d'actualites financieres [en attente MCP]
- Necessite la configuration du MCP `brave-search`
- Commande : `claude mcp add brave-search -- <commande>`
- Affichera les dernieres news financieres sur le dashboard

### ~~FEATURE — Explications accessibles sur chaque carte~~ AJOUTE [2026-05-02]
- Dictionnaire `DESCRIPTIONS` : definition + contexte dynamique pour chaque indicateur macro
- Exemples : VIX 16 → "Marches stables", Taux 4.37% → "Taux eleves, cout d emprunt important"
- Phrase d explication dans la barre signal : "Les marches sont sereins — conditions favorables"
- Objectif : dashboard lisible par tous, pas seulement les experts

### ~~FEATURE — Actualites financieres (RSS sans API key)~~ AJOUTE [2026-05-02]
- Script `scripts/fetch_news.py` : Google News Finance RSS
- 15 articles sauvegardes dans `data/news.json`
- Section Actualites dans le dashboard, rafraichissement toutes les 5 min
- Aucune cle API requise

### ~~FEATURE — Redesign header style Boursier.com~~ AJOUTE [2026-05-02]
- Ticker bar dans le header : CAC 40, DOW, NASDAQ, DAX + EUR/USD, Or, BTC toujours visibles
- Cliquables : clic sur un indice ouvre son graphique
- Fil actualites avec heure (15h04, 14h59...) style Boursier.com

### ~~FEATURE — Renommage Finance Dashboard → Finance Radar~~ [2026-05-02]
- Titre, sous-titre, PROGRESSION.md mis a jour
- Flux RSS actualites : Le Monde International (politique) + Le Monde Economie (finance)
- Photos dans les cartes actualites extraites depuis les RSS Le Monde

### IDEA — Rafraichissement automatique des donnees [future]
- Lancer `fetch_data.py` en tache de fond toutes les X minutes
- Mettre a jour `quotes.json` sans redemarrer le serveur

### IDEA — Alertes prix [future]
- Definir des seuils (ex. VIX > 30, BTC < 70 000)
- Notification visuelle sur le dashboard ou email

### IDEA — Export rapport PDF / CSV [future]
- Bouton "Exporter" qui genere un resume journalier des marches
