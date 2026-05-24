import requests
import json

response = requests.get('http://localhost:8000/api/analysis/overview')
data = response.json()

print('=== 完整数据结构 ===')
print(json.dumps(data, indent=2, ensure_ascii=False))
print('\n=== sentiment 字段 ===')
print(json.dumps(data.get('data', {}).get('sentiment', {}), indent=2, ensure_ascii=False))
print('\n=== pe_top10 字段 ===')
print(json.dumps(data.get('data', {}).get('pe_top10', {}), indent=2, ensure_ascii=False))
print('\n=== price_ranking 字段 ===')
print(json.dumps(data.get('data', {}).get('price_ranking', [])[:3], indent=2, ensure_ascii=False))
