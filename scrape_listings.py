from playwright.sync_api import sync_playwright
import pandas as pd
import time

BASE_URL = "https://www.shopify.com/partners/directory/locations/united-states"

def safe_query(page, selector, retries=3):
    for attempt in range(retries):
        try:
            return page.query_selector_all(selector)
        except Exception as e:
            print(f"  Retry {attempt+1} after navigation issue: {e}")
            page.wait_for_timeout(2000)
    return []

def scrape_listing_pages(max_pages=78):
    all_partners = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(BASE_URL, wait_until="domcontentloaded")
        page.wait_for_timeout(3000)  # let JS render/redirect settle

        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            print("Networkidle timeout — continuing anyway")

        # Dismiss cookie banner if present
        try:
            cookie_btn = page.query_selector("button:has-text('Accept')")
            if cookie_btn:
                cookie_btn.click()  
                page.wait_for_timeout(1000)
        except Exception:
            pass

        for page_num in range(1, max_pages + 1):
            page.wait_for_timeout(1500)
            links = safe_query(page, "a[href*='/partners/directory/partner/']")
            print(f"Page {page_num}: found {len(links)} profile links")

            for link in links:
                try:
                    href = link.get_attribute("href")
                    card_text = link.inner_text().strip()
                    all_partners.append({"raw_text": card_text, "profile_url": href})
                except Exception:
                    continue

            next_btn = safe_query(page, "button[aria-label='Next page'], a[aria-label='Next page'], button:has-text('Next')")
            next_btn = next_btn[0] if next_btn else None
            if not next_btn or not next_btn.is_enabled():
                print("No more pages — stopping.")
                break
            try:
                next_btn.click()
            except Exception as e:
                print(f"Click failed: {e}")
                break
            page.wait_for_timeout(2500)

        browser.close()
    return all_partners

if __name__ == "__main__":
    partners = scrape_listing_pages()
    df = pd.DataFrame(partners).drop_duplicates(subset="profile_url")
    df.to_csv("partner_urls_raw.csv", index=False)
    print(f"Done. Saved {len(df)} unique partners to partner_urls_raw.csv")