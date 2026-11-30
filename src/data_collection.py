import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import requests


COMMODITY_CONFIG = {
    "Sugar": {"base_quintal": 3950, "volatility": 35, "unit_pack": "50 kg Bori", "pack_kg": 50},
    "Toor Dal": {"base_quintal": 13200, "volatility": 140, "unit_pack": "50 kg Bori", "pack_kg": 50},
    "Chana Dal": {"base_quintal": 7600, "volatility": 85, "unit_pack": "50 kg Bori", "pack_kg": 50},
    "Mustard Oil": {"base_quintal": 13800, "volatility": 120, "unit_pack": "15 L Tin", "pack_kg": 15},
    "Refined Oil": {"base_quintal": 11600, "volatility": 95, "unit_pack": "15 L Tin", "pack_kg": 15},
    "Wheat Atta": {"base_quintal": 3150, "volatility": 30, "unit_pack": "50 kg Bori", "pack_kg": 50},
    "Basmati Rice": {"base_quintal": 7800, "volatility": 90, "unit_pack": "25 kg Bag", "pack_kg": 25},
}

CITY_MULTIPLIERS = {
    "Bengaluru": 1.03,
    "Lucknow": 0.97,
    "Delhi": 1.00,
}

LIVE_NAME_MAP = {
    "sugar": "Sugar",
    "arhar (tur/red gram)(whole)": "Toor Dal",
    "arhar dal(tur dal)": "Toor Dal",
    "bengal gram dal (chana dal)": "Chana Dal",
    "mustard oil": "Mustard Oil",
    "groundnut oil": "Refined Oil",
    "wheat": "Wheat Atta",
    "rice": "Basmati Rice",
}


def fetch_live_mandi_data(api_key, state="Karnataka", limit=500):
    url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
    params = {
        "api-key": api_key,
        "format": "json",
        "limit": limit,
        "filters[state]": state,
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    records = response.json().get("records", [])
    if not records:
        return pd.DataFrame()

    raw_df = pd.DataFrame(records)
    cleaned_rows = []

    for _, row in raw_df.iterrows():
        raw_name = str(row.get("commodity", "")).strip().lower()
        mapped_name = LIVE_NAME_MAP.get(raw_name)
        if not mapped_name:
            continue

        cfg = COMMODITY_CONFIG[mapped_name]
        try:
            arrival_date = pd.to_datetime(row.get("arrival_date"), dayfirst=True).strftime("%Y-%m-%d")
            min_p = float(row.get("min_price", 0))
            max_p = float(row.get("max_price", 0))
            modal_p = float(row.get("modal_price", 0))
        except (ValueError, TypeError):
            continue

        if modal_p <= 0:
            continue

        cleaned_rows.append({
            "date": arrival_date,
            "city": str(row.get("district", state)).strip(),
            "commodity": mapped_name,
            "unit_pack": cfg["unit_pack"],
            "pack_kg": cfg["pack_kg"],
            "min_price_quintal": round(min_p, 2),
            "max_price_quintal": round(max_p, 2),
            "modal_price_quintal": round(modal_p, 2),
        })

    if not cleaned_rows:
        return pd.DataFrame()

    live_df = pd.DataFrame(cleaned_rows)
    live_df = (
        live_df.groupby(["date", "city", "commodity", "unit_pack", "pack_kg"], as_index=False)
        .agg({
            "min_price_quintal": "mean",
            "max_price_quintal": "mean",
            "modal_price_quintal": "mean",
        })
    )
    return live_df


def generate_historical_mandi_data(days=365, cities=None):
    if cities is None:
        cities = list(CITY_MULTIPLIERS.keys())

    np.random.seed(42)
    end_date = datetime.today().date()
    start_date = end_date - timedelta(days=days - 1)
    rows = []

    for city in cities:
        city_factor = CITY_MULTIPLIERS.get(city, 1.0)
        for name, item in COMMODITY_CONFIG.items():
            base_city_price = item["base_quintal"] * city_factor
            current_price = float(base_city_price)
            for day_offset in range(days):
                current_date = start_date + timedelta(days=day_offset)
                month = current_date.month

                seasonal_multiplier = 1.0
                if month in (10, 11):
                    seasonal_multiplier = 1.06
                elif month in (3, 4):
                    seasonal_multiplier = 1.03
                elif month in (7, 8):
                    seasonal_multiplier = 1.02

                drift = np.random.normal(0, item["volatility"])
                mean_reversion = (base_city_price * seasonal_multiplier - current_price) * 0.08
                current_price = max(base_city_price * 0.8, current_price + drift + mean_reversion)

                modal_price = round(current_price, 2)
                min_price = round(modal_price * np.random.uniform(0.95, 0.98), 2)
                max_price = round(modal_price * np.random.uniform(1.02, 1.06), 2)

                rows.append({
                    "date": current_date.strftime("%Y-%m-%d"),
                    "city": city,
                    "commodity": name,
                    "unit_pack": item["unit_pack"],
                    "pack_kg": item["pack_kg"],
                    "min_price_quintal": min_price,
                    "max_price_quintal": max_price,
                    "modal_price_quintal": modal_price,
                })

    return pd.DataFrame(rows)


def save_raw_data():
    os.makedirs("data/raw", exist_ok=True)
    output_path = os.path.join("data/raw", "mandi_prices.csv")
    base_df = generate_historical_mandi_data(days=365, cities=["Bengaluru", "Lucknow", "Delhi"])

    api_key = os.getenv("DATA_GOV_API_KEY", "").strip()
    if api_key:
        try:
            live_df = fetch_live_mandi_data(api_key=api_key, state="Karnataka")
            if not live_df.empty:
                combined = pd.concat([base_df, live_df], ignore_index=True)
                combined = combined.drop_duplicates(subset=["date", "city", "commodity"], keep="last")
                combined.to_csv(output_path, index=False)
                print(f"Merged {len(live_df)} live mandi records into {output_path}")
                return
        except Exception as exc:
            print(f"Live API fetch failed ({exc}). Using generated multi-city data.")

    base_df.to_csv(output_path, index=False)
    print(f"Saved {len(base_df)} rows across {base_df['city'].nunique()} cities to {output_path}")


if __name__ == "__main__":
    save_raw_data()
