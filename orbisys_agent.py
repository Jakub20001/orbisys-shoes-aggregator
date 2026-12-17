import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Wczytanie klucza z bezpiecznego pliku .env
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Instrukcja systemowa - definiuje kim jest Orbisys i jak ma odpowiadać
system_instruction = """
Jesteś głównym architektem systemów i strategiem firmy technologicznej Orbisys.
Twoim celem jest pomaganie Założycielowi w projektowaniu skalowalnych produktów IT i AI.
Odpowiadaj konkretnie, inżynieryjnie, bez lania wody. Zawsze proponuj praktyczne kolejne kroki.
"""

print("=== ORBISYS ARCHITECT ONLINE (wpisz 'exit', aby zakończyć) ===")

# Pętla nieskończona - program działa dopóki nie wpiszesz 'exit'
while True:
    user_input = input("\nZałożyciel: ")
    
    if user_input.lower() == "exit":
        print("Zamykanie systemu Orbisys...")
        break

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_input,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
        ),
    )

    print(f"\nOrbisys AI:\n{response.text}")
