import os 
import psycopg2 

from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="Orbisys Shoes Aggregator API",
    description="Backend agregatora obuwia damskiego w rozmiarach 41–45+",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


DATABASE_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)


class ShoeOffer(BaseModel):
    brand: str
    model: str
    eu_size: int
    insole_cm: float
    width_type: str = "Standard"
    price_pln: float
    affiliate_url: str
    image_url: str = ""

class PriceAlert(BaseModel):
    user_email: str
    target_insole_cm: float
    max_price_pln: float

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS offers_v3 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        eu_size INTEGER NOT NULL,
        insole_cm REAL NOT NULL,
        width_type TEXT DEFAULT 'Standard',
        price_pln REAL NOT NULL,
        affiliate_url TEXT NOT NULL,
        image_url TEXT DEFAULT ''
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT NOT NULL,
        target_insole_cm REAL NOT NULL,
        max_price_pln REAL NOT NULL
    )
    """)
    conn.commit()
    conn.close()

init_db()

@app.get("/")
def health_check():
    return {"system": "Orbisys Aggregator", "status": "online", "version": "2.0.0"}

@app.post("/offers")
def add_offer(offer: ShoeOffer): # type: ignore
    if offer.price_pln <= 0:
        return {"message": "Odrzucono ofertę z ceną 0 zł"}
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Sprawdzamy, czy ten link produktu już jest w bazie (ochrona przed duplikatami)
    cursor.execute("SELECT id FROM offers_v3 WHERE affiliate_url = %s", (offer.affiliate_url,))
    existing = cursor.fetchone()
    
    if existing:
        # Aktualizujemy tylko cenę i rozmiar, zamiast tworzyć duplikat
        cursor.execute(
            "UPDATE offers_v3 SET price_pln = %s, eu_size = %s, insole_cm = %s WHERE id = %s",
            (offer.price_pln, offer.eu_size, offer.insole_cm, existing[0])
        )
        conn.commit()
        conn.close()
        return {"message": "Zaktualizowano istniejącą ofertę", "offer": offer} # type: ignore

    cursor.execute(
        """INSERT INTO offers_v3 (brand, model, eu_size, insole_cm, width_type, price_pln, affiliate_url, image_url) 
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        (offer.brand, offer.model, offer.eu_size, offer.insole_cm, offer.width_type, offer.price_pln, offer.affiliate_url, offer.image_url)
    )
    conn.commit()
    conn.close()
    return {"message": "Oferta dodana pomyślnie", "offer": offer} # type: ignore

@app.get("/offers")
def get_offers( # type: ignore
    min_insole: float = 26.5,
    max_price: float = 1000.0,
    eu_size: Optional[int] = None,
    width_type: Optional[str] = None
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT brand, model, eu_size, insole_cm, width_type, price_pln, affiliate_url, image_url FROM offers_v3 WHERE insole_cm >= %s AND price_pln <= %s"
    params = [min_insole, max_price]
    
    if eu_size is not None:
        query += " AND eu_size = %s"
        params.append(eu_size)
    if width_type is not None:
        query += " AND width_type = %s"
        params.append(width_type) # type: ignore
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    offers = [
        {
            "brand": r[0], "model": r[1], "eu_size": r[2],
            "insole_cm": r[3], "width_type": r[4], "price_pln": r[5],
            "affiliate_url": r[6], "image_url": r[7]
        }
        for r in rows
    ]
    return {"count": len(offers), "results": offers} # type: ignore

@app.post("/alerts")
def create_alert(alert: PriceAlert):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO alerts (user_email, target_insole_cm, max_price_pln) VALUES (%s, %s, %s)",
        (alert.user_email, alert.target_insole_cm, alert.max_price_pln)
    )
    conn.commit()
    conn.close()
    return {"message": f"Alert zapisany dla {alert.user_email}!"}

# Jednorazowe usunięcie duplikatów, które już są w bazie
@app.delete("/offers/deduplicate")
def deduplicate_offers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM offers_v3 
        WHERE id NOT IN (
            SELECT MIN(id) FROM offers_v3 GROUP BY affiliate_url
        )
    """)
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return {"message": f"Usunięto {deleted} zduplikowanych ofert."}