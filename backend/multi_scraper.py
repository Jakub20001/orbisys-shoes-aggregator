import os
import json
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

API_URL = "https://onrender.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# Lista źródeł do przeskanowania (możesz dopisywać kolejne sklepy i kategorie!)
SOURCES = [
    {
        "shop_name": "ButyXL.pl",
        "category": "Sneakersy",
        "url": "https://butyxl.pl",
        "base_url": "https://butyxl.pl",
        "link_keyword": "/duze-rozmiary-"
    },
    {
        "shop_name": "ButyXL.pl",
        "category": "Botki",
        "url": "https://butyxl.pl",
        "base_url": "https://butyxl.pl",
        "link_keyword": "/duze-rozmiary-"
    },
    {
        "shop_name": "ButyXL.pl",
        "category": "Czółenka",
        "url": "https://butyxl.pl",
        "base_url": "https://butyxl.pl",
        "link_keyword": "/duze-rozmiary-"
    },
    {
        "shop_name": "Rieker-Sklep.pl",
        "category": "Botki",
        "url": "https://rieker-sklep.pl",
        "base_url": "https://rieker-sklep.pl",
        "link_keyword": "/product-"
    }
]

def get_product_links(source: dict, limit: int = 10) -> list: # type: ignore
    print(f"\n=== Skanuję: {source['shop_name']} | Kategoria: {source['category']} ===")
    try:
        response = requests.get(source["url"], headers=HEADERS, timeout=15) # type: ignore
        soup = BeautifulSoup(response.text, "html.parser")
        
        links = set() # type: ignore
        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            if href.startswith("/"): # type: ignore
                href = source["base_url"] + href # type: ignore
            if source["link_keyword"] in href and source["base_url"] in href:
                links.add(href) # type: ignore
                
        product_list = list(links)[:limit] # type: ignore
        print(f"Znaleziono {len(links)} ofert. Pobieram próbkę {len(product_list)} modeli.") # type: ignore
        return product_list # type: ignore
    except Exception as e:
        print(f"[BŁĄD KATEGORII] {e}")
        return [] # type: ignore

def scrape_and_save_single(url: str, shop_name: str, category: str):
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, "html.parser")
        
        og_image = soup.find("meta", property="og:image")
        image_url = og_image["content"] if og_image and og_image.get("content") else ""

        if not image_url or "logo" in image_url.lower(): # type: ignore
            print(f"[POMINIĘTO] Brak zdjęcia produktu (lub logo): {url}")
            return

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        clean_text = " ".join(soup.get_text(separator=" ").split())[:8000]

        prompt = f"""
        Wyciągnij dane o obuwiu ze strony sklepu i zwróć WYŁĄCZNIE czysty obiekt JSON (bez markdown).
        Jeśli produkt to obuwie męskie lub nie ma dostępnych rozmiarów 41+, zwróć wyłącznie: {{"is_valid": false}}.
        Dla dostępnego obuwia damskiego 41+ zwróć obiekt o kluczach:
        - "is_valid" (true)
        - "shop_name" ("{shop_name}")
        - "category" ("{category}")
        - "brand" (string)
        - "model" (string)
        - "eu_size" (integer, np. 43 - wybierz największy dostępny rozmiar 41+)
        - "insole_cm" (float, np. 28.0 - jeśli brak, oszacuj dla tego rozmiaru EU)
        - "width_type" (string: "Standard" lub "Szeroka (H)")
        - "price_pln" (float - główna cena produktu, nie koszt dostawy ani 0.0)
        - "affiliate_url" (string: "{url}")
        - "image_url" (string: "{image_url}")

        Tekst strony:
        {clean_text}
        """
        
        ai_res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        clean_json = ai_res.text.strip().removeprefix("```json").removesuffix("```").strip() # type: ignore
        shoe_data = json.loads(clean_json)
        
        if shoe_data.get("is_valid") is False:
            print(f"[POMINIĘTO] Męskie lub brak rozmiaru 41+: {url}")
            return
            
        if shoe_data.get("price_pln", 0) > 0:
            requests.post(API_URL, json=shoe_data)
            print(f"[OK] [{shop_name} | {category}] {shoe_data['brand']} {shoe_data['model']} ({shoe_data['price_pln']} zł)")
            
    except Exception as e:
        print(f"[BŁĄD] {url}: {e}")

if __name__ == "__main__":
    for source in SOURCES:
        urls = get_product_links(source, limit=10) # type: ignore
        for link in urls: # type: ignore
            scrape_and_save_single(link, source["shop_name"], source["category"]) # type: ignore
            time.sleep(2)
