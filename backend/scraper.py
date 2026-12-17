import os
import json
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

API_URL = "http://127.0.0.1:8000/offers"

def fetch_page_text(url: str) -> str:
    print(f"Pobieram zawartość strony: {url}...")
    # Udajemy zwykłą przeglądarkę (User-Agent), żeby sklepy nie blokowały prostego zapytania
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    
    # BeautifulSoup wycina znaczniki HTML (<div...>, <script...>) i zostawia sam tekst
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
        
    clean_text = " ".join(soup.get_text(separator=" ").split())
    # Ograniczamy długość tekstu do 8000 znaków, żeby nie marnować tokenów AI
    return clean_text[:8000]

def parse_and_send_product(raw_product_text: str, product_url: str):
    print("AI analizuje i normalizuje dane ze strony...")
    
    prompt = f"""
    Przeanalizuj poniższy tekst ze strony sklepu obuwniczego.
    Wyciągnij dane o produkcie i zwróć WYŁĄCZNIE czysty obiekt JSON (bez znaczników markdown) o kluczach:
    - "brand" (string)
    - "model" (string)
    - "eu_size" (integer, np. 43 - wybierz największy dostępny rozmiar 41+ ze strony)
    - "insole_cm" (float, np. 28.0 - jeśli brak w tekście, oszacuj dla tego rozmiaru EU)
    - "width_type" (string: "Standard" lub "Szeroka (H)")
    - "price_pln" (float)
    - "affiliate_url" (string: "{product_url}")

    Tekst ze strony:
    {raw_product_text}
    """
    
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    
    clean_json = response.text.strip().removeprefix("```json").removesuffix("```").strip() # type: ignore
    shoe_data = json.loads(clean_json)
    
    api_response = requests.post(API_URL, json=shoe_data)
    print("Zapisano w bazie Orbisys:", api_response.json())

# Test na żywo: wklej link do dowolnego buta (rozmiar 41+) z polskiego sklepu internetowego
target_url = input("Wklej link URL do karty produktu w sklepie obuwniczym: ")
page_text = fetch_page_text(target_url)
parse_and_send_product(page_text, target_url)
