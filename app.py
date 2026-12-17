import sqlite3
import streamlit as st

# Konfiguracja strony w przeglądarce
st.set_page_config(page_title="Orbisys | Agregator Obuwia 41+", page_icon="👠")

st.title("👠 Orbisys: Agregator Obuwia Damskiego (41–45+)")
st.write("Wyszukiwarka modeli z filtrowaniem po dokładnej długości wkładki.")

# Pasek boczny z filtrami dla użytkownika (zamiast input() w terminalu!)
st.sidebar.header("Filtry wyszukiwania")
max_price = st.sidebar.slider("Maksymalna cena (zł)", min_value=100, max_value=1000, value=450, step=10)
min_insole = st.sidebar.number_input("Minimalna długość wkładki (cm)", min_value=25.0, max_value=32.0, value=27.0, step=0.1)

# Połączenie z Twoją bazą danych SQLite
conn = sqlite3.connect("orbisys_shoes.db")
cursor = conn.cursor()

cursor.execute(
    "SELECT brand, model, eu_size, insole_cm, price_pln FROM shoes WHERE insole_cm >= ? AND price_pln <= ?",
    (min_insole, max_price)
)
results = cursor.fetchall()
conn.close()

# Wyświetlanie wyników na stronie
st.subheader(f"Znaleziono modeli: {len(results)}")

if len(results) == 0:
    st.warning("Brak modeli spełniających podane kryteria. Zmień filtry po lewej stronie.")
else:
    for row in results:
        # Tworzymy estetyczną kartę dla każdego produktu
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"### {row[0]} — {row[1]}")
                st.write(f"Rozmiar EU: **{row[2]}** | Długość wkładki: **{row[3]} cm**")
            with col2:
                st.metric(label="Cena", value=f"{row[4]} zł")
