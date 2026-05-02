import asyncio
import json
import sys
from playwright.async_api import async_playwright

# Konfiguracja stron
SITES = {
    "TaniaKsiazka": {
        "search_url": "https://www.taniaksiazka.pl/Szukaj/q-{query}/page-{page}",
        "item_selector": "li.prod-list",
        "title": "a.ecommerce-datalayer", # atrybut data-name
        "price": "a.ecommerce-datalayer", # atrybut data-price
    },
    "SwiatKsiazki": {
        "search_url": "https://www.swiatksiazki.pl/catalogsearch/result/index/?p={page}&q={query}",
        "item_selector": "li.ProductCard",
        "title": "p.ProductCard-Name", # tekst
        "price": "span.ProductPrice-PriceValue", # tekst
    }
}

async def scrape_site(browser, site_name, query, max_pages=2):
    context = await browser.new_context(user_agent="Mozilla/5.0")
    page = await context.new_page()
    all_results = []
    
    config = SITES[site_name]
    formatted_query = query.replace(" ", "+")

    for p_num in range(1, max_pages + 1):
        url = config["search_url"].format(query=formatted_query, page=p_num)
        print(f"[{site_name}] Pobieranie strony {p_num}...")
        
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            await page.wait_for_timeout(2000) # Czekaj na JS
            
            items = await page.query_selector_all(config["item_selector"])
            if not items: break

            for item in items:
                if site_name == "TaniaKsiazka":
                    meta = await item.query_selector("a.ecommerce-datalayer")
                    if meta:
                        title = await meta.get_attribute("data-name")
                        price = await meta.get_attribute("data-price")
                else: # SwiatKsiazki
                    title_el = await item.query_selector(config["title"])
                    price_el = await item.query_selector(config["price"])
                    if title_el and price_el:
                        title = await title_el.inner_text()
                        # Czyścimy cenę "34,50 zł" -> "34.50"
                        price = (await price_el.inner_text()).replace("zł", "").replace(",", ".").strip()

                if title and price:
                    all_results.append({
                        "source": site_name,
                        "title": title.strip(),
                        "price": price.strip()
                    })
        except Exception as e:
            print(f"Błąd na stronie {p_num}: {e}")
            break
            
    await context.close()
    return all_results

async def main():
    query = sys.argv[1] if len(sys.argv) > 1 else input("Czego szukasz?: ")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        tasks = [scrape_site(browser, name, query) for name in SITES.keys()]
        results = await asyncio.gather(*tasks)
        
        # Łączymy listy wyników w jedną
        flat_results = [item for sublist in results for item in sublist]
        
        with open("raw_data.json", "w", encoding="utf-8") as f:
            json.dump(flat_results, f, ensure_ascii=False, indent=4)
            
        print(f"✅ Scrapowanie zakończone. Pobrano {len(flat_results)} ofert.")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
