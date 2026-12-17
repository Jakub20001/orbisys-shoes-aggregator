import os
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_and_save_spec(project_idea):
    print("Generuję dokumentację techniczną w systemie Orbisys...")
    
    prompt = f"""
    Przygotuj krótką, profesjonalną specyfikację techniczną (MVP) dla pomysłu: {project_idea}.
    Uwzględnij:
    1. Cel produktu
    2. Główne funkcje (max 3)
    3. Proponowany stos technologiczny (Python + inne narzędzia)
    """
    
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    
    # Tworzymy unikalną nazwę pliku z aktualną datą i godziną
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"specyfikacja_{timestamp}.md"
    
    # Zapisujemy wynik do pliku na dysku (kodowanie utf-8 zapewnia polskie znaki)
    with open(filename, "w", encoding="utf-8") as file:
        file.write(response.text)
        
    print(f"Gotowe! Dokument zapisany jako: {filename}")

# Uruchomienie generatora
idea = input("Podaj pomysł na pierwszy moduł lub produkt Orbisys: ")
generate_and_save_spec(idea)
