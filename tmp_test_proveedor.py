import urllib.request
import urllib.error
import json

url = 'http://localhost:5000/api/proveedores'
data = json.dumps({
    'name': 'Test Proveedor',
    'category': 'Bebidas',
    'rating': 4.5,
    'gasto': 10
}).encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
try:
    with urllib.request.urlopen(req) as resp:
        print('STATUS', resp.status)
        print(resp.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print('HTTPERROR', e.code, e.reason)
    print(e.read().decode('utf-8', errors='ignore'))
except Exception as e:
    print('ERROR', type(e).__name__, e)
