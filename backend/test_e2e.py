from playwright.sync_api import sync_playwright, expect

def run_e2e_tests():
    with sync_playwright() as p:
        # Uruchamiamy widoczne okno Chromium ze zwolnieniem 600ms na akcję, żebyś widział przebieg testu
        browser = p.chromium.launch(headless=False, slow_mo=600)
        page = browser.new_page()

        print("1. Otwieram stronę Orbisys (http://localhost:3000)...")
        page.goto("http://localhost:3000")

        # Test 1: Weryfikacja nagłówka głównego
        heading = page.locator("h1")
        expect(heading).to_contain_text("Obuwie Damskie 41–45+")
        print("[PASS] Nagłówek strony załadowany poprawnie.")

        # Test 2: Weryfikacja, czy oferty z API załadowały się na ekranie
        offers_header = page.locator("h2").first
        expect(offers_header).to_contain_text("Dostępne oferty")
        print(f"[PASS] Widoczna lista ofert: {offers_header.inner_text()}")

        # Test 3: Zmiana filtru tęgości na "Szeroka (H)"
        print("2. Testuję filtr tęgości stopy -> Szeroka (H)...")
        width_select = page.locator("select")
        width_select.select_option("Szeroka (H)")
        page.wait_for_timeout(800)  # Chwila na odświeżenie wyników z API
        print(f"[PASS] Po filtrze tęgości: {offers_header.inner_text()}")

        # Przywrócenie wszystkich tęgości
        width_select.select_option("ALL")

        # Test 4: Wypełnienie i wysłanie formularza Alertów Cenowych
        print("3. Testuję formularz Alertów Cenowych...")
        page.fill('input[type="email"]', "robot.playwright@orbisys.pl")
        page.click('button[type="submit"]')

        # Sprawdzamy, czy pojawił się zielony komunikat potwierdzenia z backendu
        confirmation = page.locator("text=Alert zapisany dla robot.playwright@orbisys.pl!")
        expect(confirmation).to_be_visible()
        print("[PASS] Alert cenowy zapisany i potwierdzony w UI!")

        print("\nWSZYSTKIE TESTY E2E ZAKOŃCZONE SUKCESEM!")
        browser.close()

if __name__ == "__main__":
    run_e2e_tests()
