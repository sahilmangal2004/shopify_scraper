import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"}

def extract_email(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return None
        text = BeautifulSoup(resp.text, "html.parser").get_text(" ", strip=True)
        match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        return match.group(0) if match else None
    except Exception as e:
        print(f"Error on {url}: {e}")
        return None

df = pd.read_csv("partners_parsed.csv")
emails = []

for i, row in df.iterrows():
    url = row["profile_url"]
    if pd.isna(url):
        emails.append(None)
        continue
    if not url.startswith("http"):
        url = "https://www.shopify.com" + url
    email = extract_email(url)
    emails.append(email)
    print(f"{i+1}/{len(df)}: {row['name']} -> {email}")
    time.sleep(2)

df["email"] = emails

# Final output: only the 3 columns you want
final = df[["name", "email", "location"]]
final.to_csv("shopify_companies_final.csv", index=False)
print(f"Done. Saved {len(final)} companies to shopify_companies_final.csv")