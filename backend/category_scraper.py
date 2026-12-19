import os
import json
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

API_URL = "https://orbisys-api.onrender.com/offers"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_product_links(category_url: str, limit: int = 8) -> list: # type: ignore
    print(f"Skanuję kategorię: {category_url}...")
    response = requests.get(category_url, headers=HEADERS, timeout=15)
    soup = BeautifulSoup(response.text, "html.parser")
    
    links = set() # type: ignore
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        if href.startswith("/"): # type: ignore
            href = "https://www.butyxl.pl" + href # type: ignore
        if "/duze-rozmiary-" in href and "butyxl.pl" in href:
            links.add(href) # type: ignore
            
    product_list = list(links)[:limit] # type: ignore
    print(f"Znaleziono {len(links)} ofert. Pobieram próbkę {len(product_list)} produktów.\n") # type: ignore
    return product_list # type: ignore

def scrape_and_save_single(url: str):
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Wyciągamy główne zdjęcie produktu z meta tagu og:image
        og_image = soup.find("meta", property="og:image")
        image_url = og_image["content"] if og_image and og_image.get("content") else ""

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        clean_text = " ".join(soup.get_text(separator=" ").split())[:8000]

        prompt = f"""
        Wyciągnij dane o obuwiu ze strony sklepu i zwróć WYŁĄCZNIE czysty obiekt JSON (bez markdown).
        Jeśli produkt to obuwie męskie (nie damskie), zwróć wyłącznie: {{"is_women": false}}.
        Dla obuwia damskiego zwróć obiekt o kluczach:
        - "is_women" (true)
        - "brand" (string)
        - "model" (string)
        - "eu_size" (integer, np. 43 - wybierz największy dostępny rozmiar 41+)
        - "insole_cm" (float, np. 28.0 - jeśli brak, oszacuj dla tego rozmiaru EU)
        - "width_type" (string: "Standard" lub "Szeroka (H)")
        - "price_pln" (float - główna cena produktu, nie koszt dostawy ani koszyka 0.0)
        - "affiliate_url" (string: "{url}")
        - "image_url" (string: "{image_url}")

        Tekst strony:
        {clean_text}
        """
        
        ai_res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        clean_json = ai_res.text.strip().removeprefix("```json").removesuffix("```").strip() # type: ignore
        shoe_data = json.loads(clean_json)
        
        if shoe_data.get("is_women") is False:
            print(f"[POMINIĘTO] Obuwie męskie: {url}")
            return
        
        
        if shoe_data.get("price_pln", 0) > 0:
            requests.post(API_URL, json=shoe_data)
            print(f"[OK] Dodano ze zdjęciem: {shoe_data['brand']} {shoe_data['model']} ({shoe_data['price_pln']} zł)")
        else:
            print(f"[POMINIĘTO] Brak ceny (wyprzedany): {url}")
            
    except Exception as e:
        print(f"[BŁĄD] Pominięto {url}: {e}")

category_page = "https://www.butyxl.pl/sneakersy-damskie-duze-rozmiary"
urls = get_product_links(category_page, limit=8) # type: ignore

for link in urls: # type: ignore
    scrape_and_save_single(link) # type: ignore
    time.sleep(2)
