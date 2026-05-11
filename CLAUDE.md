# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Projet : Finance-MCP

Projet pedagogique pour apprendre a utiliser Claude Code avec les MCP (Model Context Protocol) dans VS Code.

**Objectifs :**
- Configurer et utiliser des MCP dans VS Code
- Recuperer des donnees financieres en temps reel (actions, ETF, actualites)
- Suivre l'actualite politique et economique impactant les marches
- Generer des analyses et resumes financiers

## MCP configures

| MCP | Commande | Usage |
|-----|----------|-------|
| `fetch` | `npx -y @anthropic-ai/mcp-server-fetch` | Lire des pages web (Yahoo Finance, Bloomberg, etc.) |
| `brave-search` | a configurer | Rechercher des actualites en temps reel |
| `filesystem` | a configurer | Sauvegarder les analyses localement |

Pour ajouter un MCP manquant :
```
claude mcp add <nom> -- <commande>
```

Pour lister les MCP actifs :
```
claude mcp list
```

## Stack

- **Langage** : Python + HTML/JS vanilla (Chart.js)
- **Stockage** : fichiers JSON (`data/`)
- **Sources de donnees** : Yahoo Finance (yfinance), RSS Google News + Le Monde
- **Serveur** : HTTP Python built-in, port 8080

## Structure reelle

```
Finance-mcp/
├── data/
│   ├── quotes.json       # Prix et historique des actifs (genere par fetch_data.py)
│   ├── news.json         # Actualites RSS (genere par fetch_news.py)
│   └── predictions.json  # Predictions IA (genere par predict.py)
├── scripts/
│   ├── fetch_data.py     # Collecte Yahoo Finance : actions, ETF, crypto, indices, macro
│   ├── fetch_news.py     # Actualites RSS : Google News Finance + Le Monde
│   └── predict.py        # Predictions IA : RSI, MACD, sentiment, score composite
├── server.py             # Lance les 3 scripts puis demarre le serveur HTTP
├── index.html            # Dashboard principal
└── prediction.html       # Page detail des predictions par actif
```

## Fonctionnalites implementees

- Dashboard avec sparklines, palmares top/flop, score Risk-ON/OFF
- Ticker bar style Boursier.com (indices + macro toujours visibles)
- Graphique comparatif actif vs indicateur macro (double axe Y)
- Section correlations macro → marches (VIX, taux, DXY, or, petrole)
- Actualites financieres et politiques (RSS, sans cle API)
- Predictions IA par actif : RSI, MACD, tendance SMA, sentiment actualites
  - 3 horizons : 1 jour, 1 semaine, 1 mois
  - Signal BUY / SELL / HOLD avec niveau de confiance
  - Page `prediction.html` dediee

## Watchlist actuelle

- **Actions** : AAPL, MSFT, NVDA, TSLA, AMZN
- **ETF** : SPY, QQQ, IWDA.AS, CW8.PA
- **Crypto** : BTC-USD, ETH-USD
- **Indices** : ^FCHI (CAC 40), ^DJI, ^IXIC (NASDAQ), ^GDAXI (DAX)
- **Macro** : VIX, TNX (10 ans), FVX (5 ans), EUR/USD, Or, Petrole WTI, Brent, DXY

## Sources financieres utiles

- Yahoo Finance : `https://finance.yahoo.com/quote/<TICKER>`
- Boursorama : `https://www.boursorama.com/cours/<TICKER>`
- Reuters Finance : `https://www.reuters.com/finance`

## Ressources communautaires Claude Code

Consulter ces repos pour adopter les meilleures pratiques :
- https://github.com/hesreallyhim/awesome-claude-code (liste de reference skills/hooks/plugins)
- https://github.com/VoltAgent/awesome-claude-code-subagents (100+ sous-agents specialises)
- https://github.com/VoltAgent/awesome-agent-skills (1000+ skills communautaires)

## Comportement attendu selon la tache

| Tache | Adopter le comportement de |
|-------|---------------------------|
| Code Python (scripts, predict) | `python-pro` |
| Debug / erreur | `debugger` |
| Finance / predictions | `fintech-engineer` |
| Frontend HTML/JS | `frontend-developer` |
| Review de code | `code-reviewer` |
| Data pipeline | `data-engineer` |

## Regles de travail

- Poser des questions precises AVANT de coder
- Travailler en petites etapes verifiables
- Ne jamais casser ce qui fonctionne (server.py, fetch_data.py)
- Tester chaque modification sur le serveur port 8080
- Documenter toute decision importante dans docs/adr/

## Agent skills

### Issue tracker

Issues vivent en local sous `.scratch/` (markdown). See `docs/agents/issue-tracker.md`.

### Triage labels

Labels canoniques par defaut (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context : `CONTEXT.md` a la racine + `docs/adr/`. See `docs/agents/domain.md`.
