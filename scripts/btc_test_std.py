import json, sys
sys.path.insert(0, 'C:/projets/Finance-mcp/scripts')
import predict

with open('C:/projets/Finance-mcp/data/quotes.json', encoding='utf-8') as f:
    quotes = json.load(f)

btc = next(item for item in quotes['data']['crypto'] if item['ticker'] == 'BTC-USD')
prices = btc['history']

macro = {}
for item in quotes['data'].get('macro', []):
    t = item.get('ticker', '')
    if t in predict.MACRO_TICKERS and item.get('history'):
        macro[predict.MACRO_TICKERS[t]] = item['history']

n = min(len(prices), min(len(v) for v in macro.values()))
p = prices[-n:]
m = {k: v[-n:] for k, v in macro.items()}

X, y = predict.build_dataset(p, 1, m)
best_name, best_model, metrics = predict.train_and_evaluate(X, y)
print('Meilleur modele :', best_name)
for name, vals in metrics.items():
    print(f"  {name}: r2={vals['r2']}  mae={vals['mae']}  std={vals['std']}")
