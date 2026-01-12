import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time


BASE_URL = "https://home.ss.ge/ka/udzravi-qoneba/l/bina/qiravdeba"
PARAMS = {
    "cityIdList": "95",
    "subdistrictIds": "3",
    "currencyId": "1",
    "advancedSearch": '{"realEstateStates":[16,15],"furniture":true}'
}

# უნიკალური მონაცემების შეგროვება 

all_links = set()

for page in range(1, 9):  
    print(f"ლინკების შეგროვება {page}...")

    params_with_page = PARAMS.copy()
    params_with_page["page"] = page

    response = requests.get(BASE_URL, params=params_with_page)
    soup = BeautifulSoup(response.text, "html.parser")

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/udzravi-qoneba/" in href: 
            all_links.add("https://home.ss.ge" + href)  #ფილტრავს ყველაფერს რაც არ არის ბინის ლისტინგი

    time.sleep(1) 

print(f"\nმოძებნილი ბინების რაოდენობა: {len(all_links)}")

#ბინების ინფორმაციის წამოღება

data = []

for idx, link in enumerate(list(all_links)):
    print(f"Scraping {idx + 1}/{len(all_links)}")

    r = requests.get(link)
    s = BeautifulSoup(r.text, "html.parser")

    price_raw = None
    area = None
    rooms = None

    # ეძებს ფასებს span-ში და აშორებს არასაჭირო ტექსტს ან ადგილს
    for span in s.find_all("span"):
        text = span.get_text(strip=True)
        if re.search(r"\d", text):
            next_span = span.find_next("span")
            if next_span and ("₾" in next_span.text or "$" in next_span.text):
                price_raw = text + " " + next_span.text
                break

    # ფართის და ოთახების რაოდენობის შეგროვება
    for text in s.stripped_strings:

        # ფართი
        if area is None:
            area_match = re.search(r"(\d+)\s*მ²", text)
            if area_match:
                value = int(area_match.group(1)) 
                if value >= 20:
                    area = value

        # ოთახები
        if rooms is None:
            room_match = re.search(r"(\d+)\s*ოთახი", text)
            if room_match:
                rooms = int(room_match.group(1))
     #ინახავს მონაცემებს სვეტებად
    data.append({
        "price_raw": price_raw,
        "area_m2": area,
        "rooms": rooms
    })

    time.sleep(1)

    #ექსელის ფაილად გადაქცევა

df_raw = pd.DataFrame(data)
df_raw.to_excel("saburtalo_apartments.xlsx", index=False)
print("\nRaw Excel saved: saburtalo_apartments.xlsx")

#ინფრომაციის გასუთავება

def extract_price(text):
    if pd.isna(text):
        return None

    text = str(text)
    matches = re.findall(r"(\d[\d,]*)\s*[₾$]", text)

    if not matches:
        return None

    return int(matches[-1].replace(",", ""))

df_raw["price"] = df_raw["price_raw"].apply(extract_price)

# მხოლოდ რეალისტური ფასების დატოვება
df_clean = df_raw[
    (df_raw["price"] >= 300) &
    (df_raw["price"] <= 5000)
]

df_clean = df_clean.dropna(subset=["area_m2", "rooms"])

df_clean.to_excel("saburtalo_apartments_clean.xlsx", index=False)

print("\nსუფთა ინფორმაცია შენახულია")
print("სუფთა სვეტები:", len(df_clean))
