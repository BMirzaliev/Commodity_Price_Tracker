# Commodity Price Tracker

Tracks daily prices of **Aluminium** and **PVC**, stores them in SQL Server and shows them in a Tableau dashboard with an Excel download.

**Dashboard:** [Tableau Public](https://public.tableau.com/app/profile/mba.017/viz/akfa_dashboard/CommodityPriceTracker) (sample data; real prices are collected by the script into SQL Server)

## How it works

```
OilPriceAPI -> Python -> SQL Server -> Excel -> Tableau
```

| File | What it does |
|---|---|
| `akfa_taskk.sql` | Creates the database, the `Prices` table and the `vw_Prices` view |
| `tarix.py` | Loads the last 30 days of prices (run once) |
| `akfap.py` | Gets today's prices, saves them to SQL Server and exports `narxlar.xlsx` |
| `requirements.txt` | Python packages |

- `akfap.py` runs every day at 18:00 (Tashkent time) through macOS `launchd`.
- Each material has one row per day. If the script runs again on the same day, the row is updated, not duplicated.
- `vw_Prices` calculates the daily change (`LAG`) and marks the latest price (`ROW_NUMBER`).

## Why not Investing.com

The task links to Investing.com. I used an API instead for two reasons:

1. The linked PVC page (DPVc1) has no quotes after **7 March 2025**, so it cannot be used for daily tracking.
2. Investing.com's terms do not allow automated data extraction.

## Data notes

- All prices are in **USD per tonne**.
- Aluminium comes in USD per pound and is converted (1 tonne = 2204.62 lb). The API rounds it to $0.01 per pound, so the price per tonne can differ by about $11.
- PVC is a spot price in USD, not the DCE futures price in CNY shown on Investing.com.
- Loaded history is a daily average. Prices collected by the daily script are the price at the time of the run.
- There is no aluminium price for some days, such as weekends.
- `TradeDate` is the date of the price itself. `FetchTime` is when it was collected.

## Setup

1. Start SQL Server (Docker) and run `akfa_taskk.sql`.
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file (it is not in this repository):
   ```
   DB_PASSWORD=your_sql_password
   OIL_API_KEY=your_api_key
   ```
4. Load the history once, then run the daily script:
   ```
   python tarix.py
   python akfap.py
   ```

The price data (`narxlar.xlsx`) and the Tableau workbook are not in this repository. The script creates the Excel file on each run.

## Limitations

- The daily run needs the computer, Docker and the internet to be on at 18:00.
- A dashboard published to Tableau Public is a snapshot and does not update from the local Excel file by itself.
