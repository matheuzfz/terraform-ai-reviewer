import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("GOOGLE_API_KEY")

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
response = requests.get(url)

if response.status_code == 200:
    models = response.json().get('models', [])
    print("Modelos disponíveis para a sua chave:")
    for m in models:
        print(f"- {m['name'].replace('models/', '')}")
else:
    print(f"Erro ao acessar API: {response.status_code} - {response.text}")