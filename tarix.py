import os
import pymssql
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

LB_PER_TONNE = 2204.62
NAMES = {"ALUMINUM_USD": "Aluminium", "PVC_USD": "PVC"}

conn = pymssql.connect(
    server="localhost",
    port=1433,
    user="sa",
    password=os.environ["DB_PASSWORD"],
    database="Akfa_task"
)
cur = conn.cursor()

for code, material in NAMES.items():
    r = requests.get(
        "https://api.oilpriceapi.com/v1/prices/past_month",
        params={"by_code": code, "interval": "1d"},
        headers={"Authorization": f"Token {os.environ['OIL_API_KEY']}"},
        timeout=60
    )
    r.raise_for_status()

    for p in r.json()["data"]["prices"]:
        price = p["price"]
        if p["unit"] == "lb":          # funtdan tonnaga
            price = price * LB_PER_TONNE
        trade_date = p["as_of"][:10]
        # faqat bazada yo'q kunlarni qo'shadi
        cur.execute(
            """INSERT INTO Prices (Material, Price, Currency, TradeDate)
               SELECT %s, %s, %s, %s
               WHERE NOT EXISTS (SELECT 1 FROM Prices WHERE Material=%s AND TradeDate=%s)""",
            (material, round(price, 2), p["currency"], trade_date, material, trade_date)
        )
conn.commit()

# Tekshirish
cur.execute("SELECT Material, COUNT(*), MIN(TradeDate), MAX(TradeDate), MIN(Price), MAX(Price) FROM Prices GROUP BY Material")
for row in cur.fetchall():
    print(row)

conn.close()