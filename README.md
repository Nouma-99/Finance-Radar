# Finance Radar

> 🚧 **Work in Progress** — Dashboard en développement actif

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?logo=chartdotjs&logoColor=white)
![Yahoo Finance](https://img.shields.io/badge/Data-Yahoo%20Finance-6001D2)
![Data Analytics](https://img.shields.io/badge/Data%20Analytics-Finance%20%26%20Markets-0A66C2)

Dashboard web de suivi des marchés financiers en temps réel — actions, ETF, crypto, indices et indicateurs macro.

---

## Aperçu

![Vue d'ensemble du dashboard](screenshots/dashboard-overview.png)

![Graphique comparatif Bitcoin vs Pétrole](screenshots/chart-comparison.png)

![Indicateurs macro et indices](screenshots/macro-indicators.png)

---

## Fonctionnalités

- **Sparklines** par actif avec historique 21 jours
- **Palmarès** top hausses / baisses du jour (indices + actions + ETF + crypto)
- **Score Risk-ON / NEUTRE / RISK-OFF** calculé à partir du VIX, DXY et taux 10 ans
- **Graphique comparatif** actif vs indicateur macro (double axe Y)
- **Corrélations macro** : impact VIX, taux, DXY, or, pétrole sur les marchés
- **Actualités RSS** : Google News Finance + Le Monde (sans clé API)
- **Ticker bar** style Boursier.com : indices + macro toujours visibles en haut

---

## Watchlist

| Catégorie | Tickers |
|-----------|---------|
| Actions | AAPL, MSFT, NVDA, TSLA, AMZN |
| ETF | SPY, QQQ, IWDA.AS, CW8.PA |
| Crypto | BTC-USD, ETH-USD |
| Indices | ^FCHI (CAC 40), ^DJI, ^IXIC (NASDAQ), ^GDAXI (DAX) |
| Macro | VIX, TNX, FVX, EUR/USD, Or, Pétrole WTI, Brent, DXY |

---

## Stack technique

| Composant | Technologie |
|-----------|-------------|
| Collecte données | Python + [yfinance](https://github.com/ranaroussi/yfinance) |
| Actualités | RSS feeds (Google News, Le Monde) |
| Traitement données | Python + pandas + numpy |
| Frontend | HTML / CSS / JavaScript vanilla |
| Graphiques | [Chart.js](https://www.chartjs.org/) |
| Serveur | Python `http.server` (port 8080) |
| Stockage | Fichiers JSON locaux |

---

## Architecture

```
Finance-mcp/
├── scripts/
│   ├── fetch_data.py     # Collecte Yahoo Finance (actions, ETF, crypto, indices, macro)
│   └── fetch_news.py     # Actualités RSS : Google News + Le Monde
├── data/                 # Fichiers JSON générés (gitignorés)
│   ├── quotes.json
│   └── news.json
├── index.html            # Dashboard principal
├── server.py             # Lance les scripts puis démarre le serveur HTTP
└── requirements.txt
```

---

## Installation

### Prérequis

- Python 3.10+
- pip

### Étapes

```bash
# 1. Cloner le repo
git clone https://github.com/Nouma-99/Finance-mcp.git
cd Finance-mcp

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer le serveur
python server.py
```

Le dashboard est accessible à l'adresse : **http://localhost:8080**

---

## Roadmap

- [ ] 🔮 Prédictions ML (à venir)
- [ ] Rafraîchissement automatique des données en arrière-plan
- [ ] Alertes prix (VIX > 30, BTC < seuil...)
- [ ] Export rapport PDF / CSV journalier
- [ ] Section corrélations macro → marchés enrichie

---

## Auteur

Projet développé par **Nouma** — étudiant en Data Analytics & Finance, explorant l'intersection entre les données de marché et l'IA.
