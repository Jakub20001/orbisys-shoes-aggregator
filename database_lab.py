import sqlite3

# 1. Połączenie z bazą (tworzy plik orbisys_shoes.db, jeśli nie istnieje)
conn = sqlite3.connect("orbisys_shoes.db")
cursor = conn.cursor()

# 2. Tworzenie tabeli (język SQL)
cursor.execute("""
CREATE TABLE IF NOT EXISTS shoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    eu_size INTEGER NOT NULL,
    insole_cm REAL NOT NULL,
    price_pln REAL NOT NULL
)
""")

# 3. Dodawanie przykładowych danych do bazy (INSERT)
sample_shoes = [
    ("Gabor", "Classic Pumps Black", 43, 28.0, 429.00),
    ("Remonte", "Leather Boots Brown", 44, 28.7, 389.00),
    ("Rieker", "Summer Sneakers White", 42, 27.3, 299.00),
    ("Caprice", "Elegant Heels Nude", 43, 28.1, 349.00)
]

# Wstawiamy dane tylko jeśli tabela jest pusta
cursor.execute("SELECT COUNT(*) FROM shoes")
if cursor.fetchone()[0] == 0:
    cursor.executemany(
        "INSERT INTO shoes (brand, model, eu_size, insole_cm, price_pln) VALUES (?, ?, ?, ?, ?)",
        sample_shoes
    )
    conn.commit()
    print("Zasilono bazę początkowymi danymi!\n")

# 4. Interaktywne wyszukiwanie w bazie za pomocą SQL
max_price = float(input("Podaj maksymalną cenę w zł (np. 400): "))
min_insole = float(input("Podaj minimalną długość wkładki w cm (np. 27.5): "))

print(f"\n=== WYNIKI: Wkładka min. {min_insole} cm, cena do {max_price} zł ===")

# Znaki zapytania (?) zostaną bezpiecznie zastąpione przez (min_insole, max_price)
cursor.execute(
    "SELECT brand, model, eu_size, insole_cm, price_pln FROM shoes WHERE insole_cm >= ? AND price_pln <= ?",
    (min_insole, max_price)
)

results = cursor.fetchall()

# Sprawdzamy, czy baza znalazła jakiekolwiek pasujące buty
if len(results) == 0:
    print("Brak modeli spełniających podane kryteria.")
else:
    for row in results:
        print(f"Marka: {row[0]} | Model: {row[1]} | Rozmiar: {row[2]} | Wkładka: {row[3]} cm | Cena: {row[4]} zł")

conn.close()

