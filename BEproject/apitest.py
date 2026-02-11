import requests

def test_datagov():

    print("=== data.gov.in Price Checker ===\n")

    crop = input("Enter crop (e.g. Onion, Tomato, Soybean): ").strip()

    API_KEY = "579b464db66ec23bdd0000013316a383fc494f37542011b5b940a423"   # put regenerated key here

    url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

    params = {
        "api-key": API_KEY,
        "format": "json",
        "filters[state]": "Maharashtra",
        "filters[commodity]": crop,
        "limit": 20
    }

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    r = requests.get(url, params=params, headers=headers)

    print("Status:", r.status_code)

    if r.status_code != 200:
        print("❌ Failed request")
        print(r.text)
        return

    try:
        data = r.json()
    except:
        print("❌ Not JSON response")
        print(r.text)
        return

    records = data.get("records", [])

    if not records:
        print("❌ No data found")
        return

    print("\n✅ Data Found!\n")

    for rec in records[:10]:
        print(
            "Date:", rec["arrival_date"],
            "| Market:", rec["market"],
            "| Price:", rec["modal_price"]
        )

    print("\n✔ data.gov.in API is working.")


if __name__ == "__main__":
    test_datagov()
