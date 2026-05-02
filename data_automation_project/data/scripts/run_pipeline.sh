#!/bin/bash

# Jeśli Twoje skrypty są w folderze data/scripts, wejdź tam:
# cd data/scripts  <-- Odkomentuj to, jeśli uruchamiasz skrypt z głównego folderu

QUERY=$1

echo "🚀 Uruchamiam pipeline dla: ${QUERY:-strona główna}"

# USUNIĘTO: source venv/bin/activate (skoro nie używasz venv)

# Uruchamiamy scraper
python3 scraper.py "$QUERY"

if [ -f "raw_data.json" ]; then
    # Uruchamiamy procesor
    python3 processor.py
    
    # Archiwizacja
    mkdir -p ../../archive  # Poprawiona ścieżka do archive
    TIMESTAMP=$(date +"%Y-%m-%d_%H-%M")
    cp cleaned_data.csv "../../archive/books_report_$TIMESTAMP.csv"
    
    echo "✅ Gotowe! Wyniki znajdziesz w folderze archive."
else
    echo "❌ Błąd: Nie utworzono pliku raw_data.json. Sprawdź scraper."
fi
