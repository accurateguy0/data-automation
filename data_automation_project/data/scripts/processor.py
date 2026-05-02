import pandas as pd
import os

def process():
    if not os.path.exists("raw_data.json"):
        print("Brak pliku raw_data.json!")
        return
    
    # 1. Załaduj nowe dane
    new_df = pd.read_json("raw_data.json")
    
    if new_df.empty:
        print("Pobrano 0 ofert. Nie ma czego przetwarzać.")
        return

    new_df['price'] = pd.to_numeric(new_df['price'], errors='coerce')
    new_df = new_df.dropna(subset=['title', 'price'])
    
    # Usuwamy duplikaty w ramach tego samego skrobania
    new_df = new_df.drop_duplicates(subset=['source', 'title'])

    # 2. Załaduj starą historię (jeśli istnieje)
    history_file = "cleaned_data.csv"
    if os.path.exists(history_file):
        try:
            old_df = pd.read_csv(history_file)
            
            # SPRAWDZENIE: Czy stara wersja ma potrzebne kolumny?
            if 'source' not in old_df.columns:
                print("⚠️ Wykryto stary format bazy danych. Resetuję historię...")
                raise ValueError("Old format")

            # Przygotowanie do porównania
            old_compare = old_df[['source', 'title', 'price']].rename(columns={'price': 'old_price'})
            
            # Łączymy nowe ze starym
            merged = pd.merge(new_df, old_compare, on=['source', 'title'], how='left')
            
            # 3. Logika statusu
            def check_deal(row):
                if pd.isna(row['old_price']): return "Nowa"
                if row['price'] < row['old_price']: return "🔥 OBNIŻKA"
                if row['price'] > row['old_price']: return "Wzrost"
                return "Bez zmian"
            
            merged['status'] = merged.apply(check_deal, axis=1)
            final_df = merged

            # Wypisz okazje
            deals = final_df[final_df['status'] == "🔥 OBNIŻKA"]
            if not deals.empty:
                print("\n🚨 ZNALEZIONO OBNIŻKI CEN:")
                print(deals[['source', 'title', 'old_price', 'price']])

        except:
            # Jeśli plik jest uszkodzony lub ma stary format
            new_df['old_price'] = 0.0
            new_df['status'] = "Nowa (reset)"
            final_df = new_df
    else:
        # Pierwsze uruchomienie
        new_df['old_price'] = 0.0
        new_df['status'] = "Pierwszy odczyt"
        final_df = new_df

    # 4. Zapisz dane
    final_df.to_csv(history_file, index=False, encoding='utf-8-sig')
    print(f"\n✅ Gotowe! Przetworzono {len(final_df)} ofert.")

if __name__ == "__main__":
    process()
