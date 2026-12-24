import os
import pymssql
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

LB_PER_TONNE = 2204.62
NAMES = {"ALUMINUM_USD": "Aluminium", "PVC_USD": "PVC"}

# 1. API'dan narxlarni olish
r = requests.get(
    "https://api.oilpriceapi.com/v1/prices/latest",
    params={"by_code": "ALUMINUM_USD,PVC_USD"},
    headers={"Authorization": f"Token {os.environ['OIL_API_KEY']}"},
    timeout=30
)
r.raise_for_status()
prices = r.json()["data"]["prices"]

# 2. SQL'ga ulanish
conn = pymssql.connect(
    server="localhost",
    port=1433,
    user="sa",
    password=os.environ["DB_PASSWORD"],
    database="Akfa_task"
)
cur = conn.cursor()

def save_price(material, price, currency, trade_date):
    cur.execute(
        "UPDATE Prices SET Price=%s, Currency=%s, FetchTime=GETDATE() WHERE Material=%s AND TradeDate=%s",
        (price, currency, material, trade_date)
    )
    if cur.rowcount == 0:
        cur.execute(
            "INSERT INTO Prices (Material, Price, Currency, TradeDate) VALUES (%s, %s, %s, %s)",
            (material, price, currency, trade_date)
        )
    conn.commit()

# 3. Narxlarni saqlash
for p in prices:
    price = p["price"]
    if p["unit"] == "lb":              # funtdan tonnaga
        price = price * LB_PER_TONNE
    trade_date = p["as_of"][:10]       # narxning o'z sanasi
    save_price(NAMES[p["code"]], round(price, 2), p["currency"], trade_date)

# 4. Excel'ga chiqarish
from pathlib import Path
from openpyxl import Workbook

cur.execute("""SELECT Material, TradeDate, Price, Currency, PrevPrice, ChangePct, IsLatest, FetchTimeTashkent
               FROM dbo.vw_Prices ORDER BY Material, TradeDate""")
rows = cur.fetchall()
conn.close()

fayl = Path(__file__).parent / "narxlar.xlsx"
wb = Workbook()
ws = wb.active
ws.title = "Prices"
ws.append(["Material", "TradeDate", "Price", "Currency", "PrevPrice", "ChangePct", "IsLatest", "FetchTime"])
for row in rows:
    ws.append(row)
for col in "ABCDEFGH":
    ws.column_dimensions[col].width = 18
wb.save(fayl)

print(len(rows), "qator Excel'ga yozildi:", fayl.name)