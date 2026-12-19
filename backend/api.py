import os
import psycopg2
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="Orbisys Shoes Aggregator API",
    description="Backend wielosklepowego agregatora obuwia damskiego 41–45+",
    version="2.1.0"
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
    shop_name: str = "Sklep Partnerski"
    category: str = "Inne"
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
    if not DATABASE_URL:
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS offers_v4 (
        id SERIAL PRIMARY KEY,
        shop_name TEXT DEFAULT 'Sklep Partnerski',
        category TEXT DEFAULT 'Inne',
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        eu_size INTEGER NOT NULL,
        insole_cm REAL NOT NULL,
        width_type TEXT DEFAULT 'Standard',
        price_pln REAL NOT NULL,
        affiliate_url TEXT UNIQUE NOT NULL,
        image_url TEXT DEFAULT ''
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id SERIAL PRIMARY KEY,
        user_email TEXT NOT NULL,
        target_insole_cm REAL NOT NULL,
        max_price_pln REAL NOT NULL
    )
    """)
    conn.commit()
    cursor.close()
    conn.close()

init_db()

@app.get("/")
def health_check():
    return {"system": "Orbisys Aggregator", "status": "online", "version": "2.1.0", "db": "PostgreSQL"}

@app.post("/offers")
def add_offer(offer: ShoeOffer): # type: ignore
    if offer.price_pln <= 0:
        return {"message": "Odrzucono ofertę z ceną 0 zł"}
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM offers_v4 WHERE affiliate_url = %s", (offer.affiliate_url,))
    existing = cursor.fetchone()
    
    if existing:
        cursor.execute(
            "UPDATE offers_v4 SET price_pln = %s, eu_size = %s, insole_cm = %s, category = %s WHERE id = %s",
            (offer.price_pln, offer.eu_size, offer.insole_cm, offer.category, existing[0])
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Zaktualizowano ofertę", "offer": offer} # type: ignore

    cursor.execute(
        """INSERT INTO offers_v4 (shop_name, category, brand, model, eu_size, insole_cm, width_type, price_pln, affiliate_url, image_url) 
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (offer.shop_name, offer.category, offer.brand, offer.model, offer.eu_size, offer.insole_cm, offer.width_type, offer.price_pln, offer.affiliate_url, offer.image_url)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Oferta dodana pomyślnie", "offer": offer} # type: ignore

@app.get("/offers")
def get_offers( # type: ignore
    min_insole: float = 26.5,
    max_price: float = 1000.0,
    eu_size: Optional[int] = None,
    width_type: Optional[str] = None,
    category: Optional[str] = None
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """SELECT shop_name, category, brand, model, eu_size, insole_cm, width_type, price_pln, affiliate_url, image_url 
               FROM offers_v4 WHERE insole_cm >= %s AND price_pln <= %s"""
    params = [min_insole, max_price]
    
    if eu_size is not None:
        query += " AND eu_size = %s"
        params.append(eu_size)
    if width_type is not None:
        query += " AND width_type = %s"
        params.append(width_type) # type: ignore
    if category is not None:
        query += " AND category = %s"
        params.append(category) # type: ignore
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    
    offers = [
        {
            "shop_name": r[0], "category": r[1], "brand": r[2], "model": r[3],
            "eu_size": r[4], "insole_cm": r[5], "width_type": r[6],
            "price_pln": r[7], "affiliate_url": r[8], "image_url": r[9]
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
    cursor.close()
    conn.close()
    return {"message": f"Alert zapisany dla {alert.user_email}!"}
