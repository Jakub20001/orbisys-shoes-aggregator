"use client";
import { useState, useEffect } from "react";

interface ShoeOffer {
  shop_name: string;
  category: string;
  brand: string;
  model: string;
  eu_size: number;
  insole_cm: number;
  width_type: string;
  price_pln: number;
  affiliate_url: string;
  image_url: string;
}

export default function Home() {
  const [offers, setOffers] = useState<ShoeOffer[]>([]);
  const [minInsole, setMinInsole] = useState<number>(26.5);
  const [maxPrice, setMaxPrice] = useState<number>(1000);
  const [widthFilter, setWidthFilter] = useState<string>("ALL");
  const [categoryFilter, setCategoryFilter] = useState<string>("ALL");
  const [loading, setLoading] = useState<boolean>(true);

  const [alertEmail, setAlertEmail] = useState<string>("");
  const [alertInsole, setAlertInsole] = useState<number>(28.5);
  const [alertMaxPrice, setAlertMaxPrice] = useState<number>(400);
  const [alertStatus, setAlertStatus] = useState<string>("");

  const fetchOffers = async () => {
    setLoading(true);
    try {
      let url = `https://onrender.com{minInsole}&max_price=${maxPrice}`;
      if (widthFilter !== "ALL") {
        url += `&width_type=${encodeURIComponent(widthFilter)}`;
      }
      if (categoryFilter !== "ALL") {
        url += `&category=${encodeURIComponent(categoryFilter)}`;
      }
      const res = await fetch(url);
      const data = await res.json();
      setOffers(data.results.filter((item: ShoeOffer) => item.price_pln > 0));
    } catch (error) {
      console.error("Błąd połączenia z API:", error);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchOffers();
  }, [minInsole, maxPrice, widthFilter, categoryFilter]);

  const handleAlertSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAlertStatus("Zapisywanie alertu...");
    try {
      const res = await fetch("https://onrender.com", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_email: alertEmail,
          target_insole_cm: alertInsole,
          max_price_pln: alertMaxPrice,
        }),
      });
      const data = await res.json();
      setAlertStatus(data.message);
      setAlertEmail("");
    } catch (error) {
      setAlertStatus("Błąd zapisu alertu. Sprawdź połączenie z serwerem.");
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900"> 
      <header className="bg-slate-900 text-white py-8 px-6 shadow-md">
        <div className="max-w-5xl mx-auto">
          <span className="text-xs uppercase tracking-widest text-indigo-400 font-semibold">
            Orbisys Commerce Platform
          </span>
          <h1 className="text-3xl md:text-4xl font-bold mt-1">
            Obuwie Damskie 41–45+ | Wyszukiwarka Wkładek
          </h1>
          <p className="text-slate-300 mt-2">
            Porównuj oferty dużych rozmiarów z wielu sklepów po dokładnej długości wkładki, kategorii i tęgości.
          </p>
        </div>
      </header>

      <section className="max-w-5xl mx-auto px-6 py-8">
        {/* Panel 4 filtrów */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Min. wkładka: <span className="text-indigo-600">{minInsole} cm</span>
            </label>
            <input
              type="range"
              min="26.0"
              max="31.0"
              step="0.1"
              value={minInsole}
              onChange={(e) => setMinInsole(parseFloat(e.target.value))}
              className="w-full accent-indigo-600"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Maksymalna cena: <span className="text-indigo-600">{maxPrice} zł</span>
            </label>
            <input
              type="range"
              min="100"
              max="1000"
              step="10"
              value={maxPrice}
              onChange={(e) => setMaxPrice(parseFloat(e.target.value))}
              className="w-full accent-indigo-600"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Kategoria
            </label>
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="ALL">Wszystkie kategorie</option>
              <option value="Sneakersy">Sneakersy</option>
              <option value="Botki">Botki</option>
              <option value="Czółenka">Czółenka</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">
              Tęgość stopy
            </label>
            <select
              value={widthFilter}
              onChange={(e) => setWidthFilter(e.target.value)}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="ALL">Wszystkie tęgości</option>
              <option value="Standard">Standardowa</option>
              <option value="Szeroka (H)">Szeroka (H) / Poszerzana</option>
            </select>
          </div>
        </div>

        <h2 className="text-xl font-bold mb-4">
          Dostępne oferty ({offers.length})
        </h2>

        {loading ? (
          <p className="text-slate-500">Ładowanie ofert z Orbisys API...</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
            {offers.map((shoe, idx) => (
              <div
                key={idx}
                className="bg-white rounded-xl overflow-hidden shadow-sm border border-slate-200 flex flex-col justify-between hover:shadow-md transition"
              >
                <div>
                  <div className="h-52 w-full bg-white flex items-center justify-center p-4 border-b border-slate-100 relative">
                    <span className="absolute top-3 left-3 bg-indigo-50 text-indigo-700 text-xs font-semibold px-2.5 py-0.5 rounded">
                      {shoe.category}
                    </span>
                    {shoe.image_url ? (
                      <img
                        src={shoe.image_url}
                        alt={`${shoe.brand} ${shoe.model}`}
                        className="max-h-full max-w-full object-contain"
                      />
                    ) : (
                      <span className="text-slate-400 text-sm">Brak zdjęcia</span>
                    )}
                  </div>

                  <div className="p-5">
                    <div className="flex justify-between items-start">
                      <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                        {shoe.brand}
                      </span>
                      <span className="bg-slate-100 text-slate-700 text-xs px-2.5 py-1 rounded-full font-medium">
                        Rozm. {shoe.eu_size} EU
                      </span>
                    </div>
                    <h3 className="text-lg font-bold mt-1">{shoe.model}</h3>
                    <div className="mt-3 space-y-1 text-sm text-slate-600">
                      <p>📏 Wkładka: <strong>{shoe.insole_cm} cm</strong></p>
                      <p>👟 Tęgość: <strong>{shoe.width_type}</strong></p>
                      <p className="text-xs text-slate-400 pt-1">Sklep: {shoe.shop_name}</p>
                    </div>
                  </div>
                </div>

                <div className="px-5 pb-5 pt-4 border-t border-slate-100 flex items-center justify-between">
                  <span className="text-xl font-extrabold text-slate-900">
                    {shoe.price_pln.toFixed(2)} zł
                  </span>
                  <a
                    href={shoe.affiliate_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold px-4 py-2 rounded-lg transition"
                  >
                    Idź do sklepu →
                  </a>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Sekcja Alertów Cenowych */}
        <div className="bg-indigo-950 text-white rounded-2xl p-8 shadow-lg">
          <h2 className="text-2xl font-bold">Nie znalazłaś jeszcze idealnego modelu?</h2>
          <p className="text-indigo-200 mt-1 text-sm">
            Ustaw darmowy alert — powiadomimy Cię na e-mail, gdy nasz robot znajdzie buty na Twoją wkładkę w założonym budżecie.
          </p>

          <form onSubmit={handleAlertSubmit} className="mt-6 grid grid-cols-1 md:grid-cols-4 gap-4">
            <input
              type="email"
              required
              placeholder="Twój adres e-mail"
              value={alertEmail}
              onChange={(e) => setAlertEmail(e.target.value)}
              className="px-4 py-2.5 rounded-lg bg-white text-slate-900 text-sm focus:outline-none"
            />
            <input
              type="number"
              step="0.1"
              required
              placeholder="Wkładka (np. 28.5 cm)"
              value={alertInsole}
              onChange={(e) => setAlertInsole(parseFloat(e.target.value))}
              className="px-4 py-2.5 rounded-lg bg-white text-slate-900 text-sm focus:outline-none"
            />
            <input
              type="number"
              required
              placeholder="Max cena (zł)"
              value={alertMaxPrice}
              onChange={(e) => setAlertMaxPrice(parseFloat(e.target.value))}
              className="px-4 py-2.5 rounded-lg bg-white text-slate-900 text-sm focus:outline-none"
            />

            <button
              type="submit"
              className="bg-indigo-500 hover:bg-indigo-400 text-white font-semibold px-4 py-2.5 rounded-lg transition"
            >
              Ustaw alert cenowy
            </button>
          </form>

          {alertStatus && <p className="mt-4 text-sm text-indigo-200">{alertStatus}</p>}
        </div>
      </section>
    </main>
  );
}
