"""
btc_test.py — Comparaison ML sur BTC-USD avec features macro.
Modeles : Ridge, ElasticNet, SVR, ExtraTrees, RF, GBM, XGBoost, LightGBM + LightGBM optimise.
Features : RSI, MACD, rendements multi-lag, volatilite, SMA, Bollinger, momentum + VIX/TNX/DXY/Or/Petrole/EURUSD.
"""

import json, os, warnings
import numpy as np
from sklearn.linear_model import Ridge, ElasticNet
from sklearn.svm import SVR
from sklearn.ensemble import (RandomForestRegressor, GradientBoostingRegressor,
                              ExtraTreesRegressor)
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor

warnings.filterwarnings("ignore")

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
HORIZONS = {"1 jour": 1, "1 semaine": 4, "1 mois": 16}

MACRO_TICKERS = {
    "^VIX":     "VIX",
    "^TNX":     "TNX",
    "DX-Y.NYB": "DXY",
    "GC=F":     "Or",
    "CL=F":     "Petrole",
    "EURUSD=X": "EURUSD",
}


# ── Chargement donnees ────────────────────────────────────────────────────────

def charger_donnees():
    with open(os.path.join(DATA_DIR, "quotes.json"), encoding="utf-8") as f:
        quotes = json.load(f)
    data = quotes["data"]

    btc = next(item for item in data["crypto"] if item["ticker"] == "BTC-USD")
    btc_prices = btc["history"]

    macro_hist = {}
    for item in data.get("macro", []):
        t = item["ticker"]
        if t in MACRO_TICKERS:
            macro_hist[MACRO_TICKERS[t]] = item["history"]

    return btc_prices, macro_hist, btc["price"]


def aligner_series(btc_prices, macro_hist):
    """Aligne toutes les series sur la longueur minimale commune."""
    longueurs = [len(btc_prices)] + [len(v) for v in macro_hist.values()]
    n = min(longueurs)
    btc_aligned = btc_prices[-n:]
    macro_aligned = {k: v[-n:] for k, v in macro_hist.items()}
    return btc_aligned, macro_aligned, n


# ── Indicateurs ──────────────────────────────────────────────────────────────

def calculer_rsi(prix, periode=14):
    if len(prix) < periode + 1:
        return 50.0
    variations = [prix[i] - prix[i-1] for i in range(1, len(prix))]
    gains  = [max(0.0, v) for v in variations]
    pertes = [max(0.0, -v) for v in variations]
    mg = sum(gains[:periode])  / periode
    mp = sum(pertes[:periode]) / periode
    for i in range(periode, len(variations)):
        mg = (mg * (periode-1) + gains[i])  / periode
        mp = (mp * (periode-1) + pertes[i]) / periode
    return 100.0 if mp == 0 else round(100 - (100 / (1 + mg / mp)), 2)


def calculer_ema(prix, periode):
    if not prix:
        return []
    k = 2 / (periode + 1)
    ema = [prix[0]]
    for p in prix[1:]:
        ema.append(p * k + ema[-1] * (1 - k))
    return ema


def calculer_macd(prix):
    if len(prix) < 26:
        return 0.0
    ema_r = calculer_ema(prix, 12)
    ema_l = calculer_ema(prix, 26)
    offset = len(ema_r) - len(ema_l)
    ligne = [r - l for r, l in zip(ema_r[offset:], ema_l)]
    return ligne[-1] if ligne else 0.0


# ── Feature engineering ───────────────────────────────────────────────────────

def extract_features(btc_prices, macro_aligned, idx):
    sub = btc_prices[:idx + 1]
    n = len(sub)

    rsi      = calculer_rsi(sub)
    macd_val = calculer_macd(sub)

    ret_1  = (sub[-1] - sub[-2])  / sub[-2]  if n >= 2  else 0.0
    ret_2  = (sub[-1] - sub[-3])  / sub[-3]  if n >= 3  else 0.0
    ret_5  = (sub[-1] - sub[-6])  / sub[-6]  if n >= 6  else 0.0
    ret_10 = (sub[-1] - sub[-11]) / sub[-11] if n >= 11 else 0.0
    ret_20 = (sub[-1] - sub[-21]) / sub[-21] if n >= 21 else 0.0

    vol = float(np.std([(sub[j]-sub[j-1])/sub[j-1]
                        for j in range(max(1, n-10), n)])) if n >= 3 else 0.0

    sma20 = float(np.mean(sub[-20:])) if n >= 20 else float(sub[-1])
    sma50 = float(np.mean(sub[-50:])) if n >= 50 else float(np.mean(sub))
    sma20_trend = (float(sub[-1]) - sma20) / sma20
    sma50_trend = (float(sub[-1]) - sma50) / sma50

    if n >= 20:
        window = sub[-20:]
        bb_mid = float(np.mean(window))
        bb_std = float(np.std(window))
        band_width = 4 * bb_std
        bollinger_pct = (float(sub[-1]) - (bb_mid - 2*bb_std)) / band_width if band_width > 0 else 0.5
    else:
        bollinger_pct = 0.5

    feats = [float(rsi), float(macd_val),
             ret_1, ret_2, ret_5, ret_10, ret_20,
             vol, sma20_trend, sma50_trend, bollinger_pct]

    # Features macro : niveau normalise + variation recente
    for name, hist in macro_aligned.items():
        macro_sub = hist[:idx + 1]
        m = len(macro_sub)
        val = float(macro_sub[-1]) if m >= 1 else 0.0
        mean_val = float(np.mean(macro_sub[-20:])) if m >= 20 else (float(np.mean(macro_sub)) if m > 0 else 1.0)
        niveau_norme = (val - mean_val) / mean_val if mean_val != 0 else 0.0
        variation_5  = (macro_sub[-1] - macro_sub[-6]) / abs(macro_sub[-6]) if m >= 6 and macro_sub[-6] != 0 else 0.0
        feats.extend([niveau_norme, variation_5])

    return feats


def build_dataset(btc_prices, macro_aligned, horizon, min_history=50):
    X, y = [], []
    n = len(btc_prices)
    for i in range(min_history, n - horizon):
        X.append(extract_features(btc_prices, macro_aligned, i))
        y.append((btc_prices[i + horizon] - btc_prices[i]) / btc_prices[i])
    return np.array(X), np.array(y)


# ── Modeles ───────────────────────────────────────────────────────────────────

def get_candidates():
    return {
        "Ridge":      Pipeline([("sc", StandardScaler()), ("m", Ridge(alpha=1.0))]),
        "ElasticNet": Pipeline([("sc", StandardScaler()), ("m", ElasticNet(alpha=0.01, l1_ratio=0.5, max_iter=5000))]),
        "SVR":        Pipeline([("sc", StandardScaler()), ("m", SVR(C=1.0, epsilon=0.01, kernel="rbf"))]),
        "ExtraTrees": Pipeline([("sc", StandardScaler()), ("m", ExtraTreesRegressor(n_estimators=100, max_depth=4, random_state=42))]),
        "RF":         Pipeline([("sc", StandardScaler()), ("m", RandomForestRegressor(n_estimators=100, max_depth=4, random_state=42))]),
        "GBM":        Pipeline([("sc", StandardScaler()), ("m", GradientBoostingRegressor(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=42))]),
        "XGBoost":    Pipeline([("sc", StandardScaler()), ("m", XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=42, verbosity=0))]),
        "LightGBM":   Pipeline([("sc", StandardScaler()), ("m", LGBMRegressor(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=42, verbose=-1))]),
    }


def comparer_modeles(X, y):
    tscv = TimeSeriesSplit(n_splits=5)
    results = {}
    for name, model in get_candidates().items():
        r2s, maes, rmses = [], [], []
        for train_idx, test_idx in tscv.split(X):
            model.fit(X[train_idx], y[train_idx])
            y_pred = model.predict(X[test_idx])
            r2s.append(r2_score(y[test_idx], y_pred))
            maes.append(mean_absolute_error(y[test_idx], y_pred))
            rmses.append(float(np.sqrt(mean_squared_error(y[test_idx], y_pred))))
        results[name] = {
            "R2":   round(float(np.mean(r2s)),   4),
            "MAE":  round(float(np.mean(maes)),  4),
            "RMSE": round(float(np.mean(rmses)), 4),
        }
    return results


def optimiser_lightgbm(X, y):
    """GridSearch sur LightGBM avec TimeSeriesSplit."""
    tscv = TimeSeriesSplit(n_splits=5)
    param_grid = {
        "m__n_estimators":  [50, 100, 200],
        "m__max_depth":     [2, 3, 5],
        "m__learning_rate": [0.01, 0.05, 0.1],
        "m__num_leaves":    [15, 31, 63],
    }
    pipe = Pipeline([("sc", StandardScaler()),
                     ("m", LGBMRegressor(random_state=42, verbose=-1))])
    gs = GridSearchCV(pipe, param_grid, cv=tscv,
                      scoring="neg_mean_absolute_error", n_jobs=-1, refit=True)
    gs.fit(X, y)
    best_mae = -gs.best_score_
    return gs.best_estimator_, gs.best_params_, round(best_mae, 4)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    btc_prices, macro_hist, last_price = charger_donnees()
    btc_aligned, macro_aligned, n_aligned = aligner_series(btc_prices, macro_hist)

    macro_names = list(macro_aligned.keys())
    n_feats_tech = 11
    n_feats_macro = len(macro_names) * 2
    print(f"BTC-USD | {n_aligned} points alignes | dernier prix : ${last_price:,.2f}")
    print(f"Features techniques : {n_feats_tech} | Features macro ({', '.join(macro_names)}) : {n_feats_macro}")
    print(f"Total features : {n_feats_tech + n_feats_macro}\n")

    best_global = {}

    for label, steps in HORIZONS.items():
        X, y = build_dataset(btc_aligned, macro_aligned, steps)
        print(f"=== Horizon : {label} ({len(X)} echantillons) ===")
        print(f"  {'Modele':<18} {'R2':>8} {'MAE':>8} {'RMSE':>8}")
        print(f"  {'-'*46}")

        results = comparer_modeles(X, y)
        best_name = min(results, key=lambda k: results[k]["MAE"])

        for name, m in sorted(results.items(), key=lambda x: x[1]["MAE"]):
            tag = " <-- MEILLEUR" if name == best_name else ""
            print(f"  {name:<18} {m['R2']:>8.4f} {m['MAE']:>8.4f} {m['RMSE']:>8.4f}{tag}")

        # GridSearch LightGBM
        print(f"\n  [GridSearch LightGBM en cours...]")
        best_model, best_params, best_mae = optimiser_lightgbm(X, y)
        lgbm_base_mae = results.get("LightGBM", {}).get("MAE", 9999)
        gain = round((lgbm_base_mae - best_mae) / lgbm_base_mae * 100, 1)
        p = best_params
        print(f"  LightGBM optimise : MAE={best_mae:.4f} (gain: {gain:+.1f}% vs defaut)")
        print(f"  Meilleurs params  : n_est={p.get('m__n_estimators')} depth={p.get('m__max_depth')} lr={p.get('m__learning_rate')} leaves={p.get('m__num_leaves')}")

        best_global[label] = {
            "baseline_best": best_name,
            "baseline_mae":  results[best_name]["MAE"],
            "lgbm_opt_mae":  best_mae,
            "params":        best_params,
        }
        print()

    print("=" * 55)
    print("RESUME FINAL")
    print("=" * 55)
    print(f"  {'Horizon':<12} {'Meilleur base':<14} {'MAE base':>9} {'MAE LightGBM opt':>17}")
    print(f"  {'-'*54}")
    for label, info in best_global.items():
        print(f"  {label:<12} {info['baseline_best']:<14} {info['baseline_mae']:>9.4f} {info['lgbm_opt_mae']:>17.4f}")
    print()
    print("MAE = erreur moyenne absolue sur rendement (ex: 0.10 = +/-10%)")


if __name__ == "__main__":
    main()
