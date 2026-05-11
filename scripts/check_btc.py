import json
with open('C:/projets/Finance-mcp/data/predictions.json', encoding='utf-8') as f:
    data = json.load(f)
btc = next(a for a in data['assets'] if a['ticker'] == 'BTC-USD')
for key in ('short', 'medium', 'long'):
    p = btc['predictions'][key]
    print(f"--- {key} ---")
    print(f"  best_model   : {p.get('best_model', 'ABSENT')}")
    print(f"  r2           : {p.get('r2', 'ABSENT')}")
    print(f"  std          : {p.get('std', 'ABSENT')} %")
    print(f"  justification: {str(p.get('justification', 'ABSENT'))[:90]}...")
    print()
