import pandas as pd
import re

df = pd.read_csv("partner_urls_raw.csv")

def parse_entry(raw_text):
    lines = [l.strip() for l in raw_text.split("\n") if l.strip()]
    
    name = lines[0] if len(lines) > 0 else None
    
    location = None
    for line in lines:
        match = re.match(r"^([A-Za-z\s.\-]+),\s*United States$", line)
        if match:
            location = line
            break
    
    return pd.Series({"name": name, "location": location})

parsed = df["raw_text"].apply(parse_entry)
result = pd.concat([parsed, df["profile_url"]], axis=1)
result.to_csv("partners_parsed.csv", index=False)
print(f"Parsed {len(result)} entries.")
print(result.head(10))